"""Replay archived request schedules on a separately provided local Vulkan binary."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import socket
import struct
import subprocess
from time import perf_counter,sleep
import urllib.error
import urllib.request

from verify import ROOT,csv_rows,digest,evaluate,jsonl,key,quality_wire,read,require,verify


def request(port,endpoint,payload=None,timeout=3):
    data=None if payload is None else json.dumps(payload,ensure_ascii=False).encode()
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    req=urllib.request.Request(f'http://127.0.0.1:{port}{endpoint}',data=data,
                               headers={'Content-Type':'application/json'})
    return opener.open(req,timeout=timeout)


def measure(port,endpoint,payload,timeout):
    start=perf_counter()
    first=None
    parts,timings,usage=[],{},{}
    stop=False
    with request(port,endpoint,payload,timeout) as stream:
        for wire in stream:
            require(perf_counter()-start<=timeout,'Request deadline')
            if not wire.startswith(b'data: '):
                continue
            data=wire[6:].strip()
            if data==b'[DONE]':
                stop=True
                break
            frame=json.loads(data)
            require(not frame.get('error'),'Server SSE error')
            if frame.get('stop'):
                stop=True
                timings=frame.get('timings',{})
                continue
            usage=frame.get('usage') or usage
            fragments=[frame.get('content','')]
            fragments.extend(c.get('delta',{}).get('content') or '' for c in frame.get('choices',[]))
            for part in fragments:
                if part.strip() and first is None:
                    first=perf_counter()
                parts.append(part)
    require(stop,'Missing completion marker')
    return {'response':''.join(parts),'ttft_ms':None if first is None else (first-start)*1000,
            'latency_ms':(perf_counter()-start)*1000,'input_tokens':usage.get('prompt_tokens',timings.get('prompt_n')),
            'output_tokens':usage.get('completion_tokens',timings.get('predicted_n')),
            'cached_tokens':timings.get('cache_n'),'decode_tokens_per_s':timings.get('predicted_per_second')}


def perf_payload(ids,count):
    return {'prompt':ids,'stream':True,'n_predict':count,'temperature':0,'seed':42,
            'ignore_eos':True,'cache_prompt':False,'return_tokens':True}


def schedule(args,m):
    if args.dataset=='performance':
        folder=ROOT/'data/performance'
        targets=(512,) if args.stage=='512' else (1024,2048)
        plan={key(r):r['input_ids'] for r in jsonl(folder/'inputs.jsonl')}
        first=plan[args.model,'narrative','equal_text',targets[0]][:96]
        warm=[('/completion',perf_payload(first,12),None) for _ in range(2)]
        tasks=[]
        for raw in csv_rows(folder/'raw.csv'):
            if raw['model']==args.model and int(raw['target']) in targets:
                ids=plan[key(raw)]
                header={k:raw[k] for k in ('model','document','arm','target','repeat')}
                tasks.append(('/completion',perf_payload(ids,24),header))
        return warm,tasks
    folder=ROOT/'data/quality'
    arm=m['models'][args.model]['arm']
    warm=quality_wire({'messages':[{'role':'user','content':'Yalnız sayı yaz. İki artı iki?'}]},arm)
    tasks=[(r['endpoint'],r['payload'],{'model':r['model'],'id':r['id'],'gold':r['gold']})
           for r in jsonl(folder/'requests.jsonl') if r['model']==args.model]
    return [(*warm,None)],tasks


def derive(args,m):
    eos=m['qwen_eos_adjustment']
    require(args.source.stat().st_size==eos['bytes'] and digest(args.source)==eos['original_sha256'],
            'Unexpected upstream Qwen GGUF')
    with args.source.open('rb') as source,args.destination.open('xb') as dest:
        shutil.copyfileobj(source,dest,8*1024*1024)
    with args.destination.open('r+b') as file:
        file.seek(eos['offset'])
        require(file.read(4)==struct.pack('<I',eos['from_eos']),'Unexpected EOS metadata bytes')
        file.seek(eos['offset'])
        file.write(struct.pack('<I',eos['to_eos']))
    require(digest(args.destination)==eos['derived_sha256'],'Local derivation SHA-256 mismatch')
    print('Qwen Base EOS-adjusted GGUF verified.')


def run(args,m):
    model=m['models'][args.model]
    if args.dataset=='performance':
        require(args.model in ('bilge','qwen') and args.stage is not None,'Performance requires a Base model and --stage')
    require(args.gguf.stat().st_size==model['bytes'] and digest(args.gguf)==model['sha256'],'GGUF integrity mismatch')
    actual=digest(args.server)
    same_binary=actual==m['runtime']['server_sha256']
    require(same_binary or args.allow_rebuilt_server,'Use the exact server binary or explicitly allow a rebuild')
    environment={k:v for k,v in os.environ.items() if not k.startswith('LLAMA_ARG_')}
    environment.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2')
    server=args.server.resolve()
    version=subprocess.run([str(server),'--version'],cwd=server.parent,env=environment,
                           capture_output=True,text=True,timeout=10,check=True)
    require(m['runtime']['commit'][:7] in version.stdout+version.stderr,'Engine revision differs')
    warm,tasks=schedule(args,m)
    require(tasks,'No matching tasks')
    args.out.mkdir(parents=True,exist_ok=False)
    meta={'status':'RUNNING','mode':'SMOKE' if args.smoke else 'REPLAY','model':args.model,'dataset':args.dataset,
          'engine_sha256':actual,'archived_binary_match':same_binary,'completed_requests':0}
    with socket.socket() as reserved:
        reserved.bind(('127.0.0.1',0))
        port=reserved.getsockname()[1]
    command=[str(server),'--model',str(args.gguf.resolve()),'--host','127.0.0.1','--port',str(port),
             *m['runtime']['common_server_flags']]
    proc=None
    phase='readiness'
    try:
        with (args.out/'server.log').open('w',encoding='utf8') as log:
            proc=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,cwd=server.parent,env=environment)
            deadline=perf_counter()+90
            while perf_counter()<deadline:
                require(proc.poll() is None,'Server stopped before readiness')
                try:
                    with request(port,'/health',timeout=2) as response:
                        if json.load(response).get('status')=='ok':
                            break
                except (urllib.error.URLError,TimeoutError):
                    pass
                sleep(.2)
            else:
                raise TimeoutError('Server readiness limit')
            startup=(args.out/'server.log').read_text(encoding='utf8',errors='replace')
            require('AMD Radeon RX 6700 XT' in startup and re.search(r'offloaded (\d+)/\1 layers to GPU',startup),
                    'Archived GPU class or GPU placement not confirmed')
            phases=(('warmup',warm),('measurement',tasks[:1] if args.smoke else tasks))
            for phase,items in phases:
                filename='warmup.jsonl' if phase=='warmup' else 'observations.jsonl'
                for endpoint,payload,metadata in items:
                    require(not (args.out/'stop.request').exists(),'Stop file requested')
                    last=(args.out/'server.log').read_text(encoding='utf8',errors='replace')[-24000:]
                    require(not re.search(r'out of memory|VK_ERROR_DEVICE_LOST|thermal warning|overheat',last,re.I),
                            'GPU warning in the server log')
                    row=measure(port,endpoint,payload,30 if args.dataset=='performance' else 36)
                    if args.dataset=='performance':
                        require(row['cached_tokens']==0 and row['output_tokens']==payload['n_predict'] and
                                row['input_tokens']==len(payload['prompt']) and row['ttft_ms'] is not None,
                                'Performance response violates archived request contract')
                    if metadata and args.dataset=='quality':
                        row['correct'],row['reason']=evaluate(metadata,row['response'].strip())
                    with (args.out/filename).open('a',encoding='utf8') as stream:
                        stream.write(json.dumps({**(metadata or {}),**row},ensure_ascii=False)+'\n')
                    if phase=='measurement':
                        meta['completed_requests']+=1
        meta['status']='MEASURED'
    except (OSError,ValueError,subprocess.SubprocessError,KeyboardInterrupt) as error:
        meta.update(status='FAILED',phase=phase,error=type(error).__name__)
        raise
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        (args.out/'runtime.json').write_text(json.dumps(meta,indent=2)+'\n',encoding='utf8')
    print(json.dumps(meta))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    actions=parser.add_subparsers(dest='action',required=True)
    eos=actions.add_parser('derive-qwen-eos')
    eos.add_argument('source',type=Path)
    eos.add_argument('destination',type=Path)
    live=actions.add_parser('run')
    live.add_argument('--dataset',choices=('performance','quality'),required=True)
    live.add_argument('--model',choices=('bilge','qwen','qwen35-4b','gemma4-e4b'),required=True)
    live.add_argument('--stage',choices=('512','long'))
    for name in ('server','gguf','out'):
        live.add_argument('--'+name,type=Path,required=True)
    live.add_argument('--smoke',action='store_true')
    live.add_argument('--allow-rebuilt-server',action='store_true')
    opts=parser.parse_args()
    verify(ROOT)
    manifest=read(ROOT/'manifest.json')
    (derive if opts.action=='derive-qwen-eos' else run)(opts,manifest)
