"""Verify the standalone Turkish benchmark package without running inference."""
import argparse
from collections import defaultdict
import csv
import hashlib
import json
from pathlib import Path
import statistics
import unicodedata


ROOT=Path(__file__).resolve().parents[1]


def require(condition,message):
    if not condition:
        raise ValueError(message)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding='utf8').splitlines()]


def sha(value):
    return hashlib.sha256(value).hexdigest()


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream,'sha256').hexdigest()


def prompt_hash(ids):
    return sha(json.dumps(ids).encode())


def text_hash(text):
    return sha(text.encode('utf8'))


def csv_rows(path):
    with path.open(encoding='utf-8-sig',newline='') as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row['model'],row['document'],row['arm'],int(row['target'])


def clean(value):
    return ' '.join(unicodedata.normalize('NFC',value).casefold().replace('i\u0307','i')
                    .strip(' \t\n\r.?!:"“”').split())


def evaluate(case,answer):
    reply=clean(answer)
    if reply in {clean(val) for val in case['gold']}:
        return True,'exact'
    if not reply:
        return False,'empty'
    if case['gold']==['BİLGİ YOK']:
        return False,'failed_abstention'
    if reply==clean('BİLGİ YOK'):
        return False,'false_abstention'
    return False,'wrong_short_answer'


def quality_wire(case,arm):
    base={'stream':True,'temperature':0,'seed':42,'cache_prompt':False}
    if arm=='base':
        role={'user':'Soru','assistant':'Yanıt'}
        prompt='\n\n'.join(role[m['role']]+': '+m['content'] for m in case['messages'])+'\nYanıt:'
        return '/completion',{**base,'prompt':prompt,'n_predict':64,'stop':['\nSoru:','\nKayıt:','\n']}
    return '/v1/chat/completions',{**base,'messages':case['messages'],'max_tokens':80,
                                  'stream_options':{'include_usage':True},
                                  'chat_template_kwargs':{'enable_thinking':False}}


def wire_hash(payload):
    return sha(json.dumps(payload,ensure_ascii=False).encode('utf8'))


def percent(values,p):
    values=sorted(values)
    idx=(len(values)-1)*p
    lo=int(idx)
    return values[lo]+(values[min(lo+1,len(values)-1)]-values[lo])*(idx-lo)


def recalculate(root):
    performance=root/'data/performance'
    quality=root/'data/quality'
    corpus=read(performance/'corpus.json')
    for doc in corpus.values():
        require(text_hash(doc['text'])==doc['sha256'] and len(doc['text'].encode())==doc['bytes'],'Corpus changed')
    requests=jsonl(performance/'inputs.jsonl')
    plans={key(row):row for row in requests}
    require(len(plans)==len(requests)==48,'Expected 48 performance inputs')
    for row in plans.values():
        require(prompt_hash(row['input_ids'])==row['prompt_sha256'],'Input token vector hash mismatch')
        require(text_hash(row['decoded_text'])==row['decoded_sha256'],'Decoded text changed')
        require(row['archive_engine_echo_matches'] is True,'Engine echo mismatch')
        source=corpus[row['document']]['text']
        if row['arm']=='equal_text':
            excerpt=row['source_text']
            require(source.startswith(excerpt) and text_hash(excerpt)==row['text_sha256'],'Equal text is not the locked prefix')
        else:
            require(len(row['input_ids'])==row['target'] and source.startswith(row['source_covered_prefix']),
                    'Equal-token cutoff changed')
    perf_csv=csv_rows(performance/'raw.csv')
    perf_json=jsonl(performance/'raw.jsonl')
    require(len(perf_csv)==len(perf_json)==144,'Wrong performance request count')
    grouped=defaultdict(list)
    rows={}
    for row,original in zip(perf_json,perf_csv):
        require(all(original[k]==('' if row[k] is None else str(row[k])) for k in original),'Performance CSV/JSONL mismatch')
        plan=plans[key(row)]
        require(row['prompt_sha256']==plan['prompt_sha256'] and row['request_prompt_tokens']==len(plan['input_ids']),
                'Input differs from the measurement archive')
        require(row['valid'] and not row['error'] and row['cached_tokens']==0 and row['output_tokens']==24,'Expected valid, uncached request')
        if row['arm']=='equal_text':
            require(row['text_sha256']==plan['text_sha256'] and row['bytes']==len(plan['source_text'].encode()),'Text digest mismatch')
        grouped[row['model'],row['arm'],row['target']].append(row['ttft_ms'])
        rows[row['model'],row['arm'],row['target'],row['document'],row['repeat']]=row
    require(len(rows)==144 and all(len(v)==12 for v in grouped.values()),'Wrong case/repeat coverage')
    pair_rows=csv_rows(performance/'paired.csv')
    require(len(pair_rows)==72,'Wrong matched performance count')
    matched=set()
    for p in pair_rows:
        item=p['arm'],int(p['target']),p['document'],int(p['repeat'])
        require(item not in matched,'Duplicate pair')
        matched.add(item)
        a,b=(rows[model,*item] for model in ('bilge','qwen'))
        require(float(p['bilge_ttft_ms'])==a['ttft_ms'] and float(p['qwen_ttft_ms'])==b['ttft_ms']
                and float(p['bilge_minus_qwen_ms'])==a['ttft_ms']-b['ttft_ms'],'Incorrect paired TTFT')
        if item[0]=='equal_text':
            require(a['text_sha256']==b['text_sha256'],'Unequal source text in an equal-text pair')
    perf_metrics=[{'model':m,'arm':a,'target':t,'n':len(vals),'ttft_p50_ms':statistics.median(vals),
                   'ttft_p95_ms':percent(vals,.95)} for (m,a,t),vals in sorted(grouped.items())]

    case_rows=read(quality/'cases.json')
    cases={c['id']:c for c in case_rows}
    require(len(cases)==len(case_rows)==12,'Wrong quality case count')
    wires=jsonl(quality/'requests.jsonl')
    by_request={(r['model'],r['id']):r for r in wires}
    quality_csv=csv_rows(quality/'raw.csv')
    quality_json=jsonl(quality/'raw.jsonl')
    require(len(quality_csv)==len(quality_json)==len(wires)==len(by_request)==48,'Wrong quality request count')
    quality_metrics={}
    tracked=set()
    for r,csv_row in zip(quality_json,quality_csv):
        require(all(csv_row[k]==('' if r[k] is None else str(r[k])) for k in csv_row),'Quality CSV/JSONL mismatch')
        case=cases[r['id']]
        req=by_request[r['model'],r['id']]
        identifier=r['model'],r['id']
        require(identifier not in tracked,'Duplicate quality request')
        tracked.add(identifier)
        require(r['expected']==case['gold'][0] and req['gold']==case['gold'],'Changed golden response')
        endpoint,payload=quality_wire(case,req['arm'])
        require(req['endpoint']==endpoint and req['payload']==payload and req['body_sha256']==wire_hash(payload),
                'Quality request bytes cannot be reconstructed')
        require(req['historical_body_sha256'] is None,'A reconstructed hash cannot be a historical capture')
        check,reason=evaluate(case,r['response'])
        require(check==r['correct'] and reason==r['reason'] and not r['error'],'Quality rescoring mismatch')
        values=quality_metrics.setdefault(r['model'],{'n':0,'correct':0,'answered':0,'abstained':0})
        values['n']+=1
        values['correct']+=check
        values['answered']+=check and case['variant']=='present'
        values['abstained']+=check and case['variant']=='insufficient'
    require(all(m['n']==12 for m in quality_metrics.values()),'Wrong per-model quality totals')
    linkedin={}
    for arm in ('equal_text','equal_tokens'):
        linkedin[arm]={model:round(statistics.median(grouped[model,arm,2048])/1000,2) for model in ('bilge','qwen')}
    require(linkedin=={'equal_text':{'bilge':3.06,'qwen':6.62},'equal_tokens':{'bilge':6.81,'qwen':6.59}},
            '2048-token LinkedIn numbers do not match')
    return {'performance_requests':144,'performance_matched':72,'quality_requests':48,
            'headline_seconds_2048':linkedin,'performance_metrics':perf_metrics,'quality_metrics':quality_metrics}


def rebuild_token_vectors(root,bilge_path,qwen_path):
    from tokenizers import Tokenizer,__version__

    manifest=read(root/'manifest.json')
    require(__version__==manifest['tokenizers_version'],'Wrong tokenizer library version')
    vocab={}
    for model,path in (('bilge',bilge_path),('qwen',qwen_path)):
        require(digest(path)==manifest['tokenizers'][model]['sha256'],f'{model} tokenizer artifact differs')
        vocab[model]=Tokenizer.from_file(str(path))
    corpus=read(root/'data/performance/corpus.json')
    for row in jsonl(root/'data/performance/inputs.jsonl'):
        text=corpus[row['document']]['text']
        local=vocab[row['model']]
        n=row['target']
        if row['arm']=='equal_text':
            anchor=vocab['qwen'].encode(text,add_special_tokens=False)
            text=text[:anchor.offsets[n-1][1]]
            require(text==row['source_text'],'Qwen cutoff differs')
            ids=local.encode(text,add_special_tokens=True).ids
        else:
            enc=local.encode(text,add_special_tokens=True)
            ids=enc.ids[:n]
            require(text[:enc.offsets[n-1][1]]==row['source_covered_prefix'],'Model cutoff differs')
        require(ids==row['input_ids'] and local.decode(ids,skip_special_tokens=False)==row['decoded_text'],
                'Tokenizer rebuild differs')


def verify(root):
    checksums=read(root/'SHA256SUMS.json')
    for relative,want in checksums.items():
        path=(root/relative).resolve()
        require(path.is_relative_to(root.resolve()) and digest(path)==want,f'SHA-256 mismatch: {relative}')
    current=recalculate(root)
    require(read(root/'metrics.json')==current,'Derived metrics differ')
    return current


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bilge-tokenizer',type=Path)
    parser.add_argument('--qwen-tokenizer',type=Path)
    args=parser.parse_args()
    result=verify(ROOT)
    require(bool(args.bilge_tokenizer)==bool(args.qwen_tokenizer),'Provide both or neither tokenizer file')
    if args.bilge_tokenizer:
        rebuild_token_vectors(ROOT,args.bilge_tokenizer,args.qwen_tokenizer)
        print('48 input token vectors rebuilt from both tokenizer files.')
    print(f"OK: {result['performance_requests']} performance / {result['performance_matched']} pairs / "
          f"{result['quality_requests']} quality requests. No GPU run.")
    print(json.dumps(result['headline_seconds_2048'],ensure_ascii=False,sort_keys=True))
