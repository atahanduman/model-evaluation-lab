import shutil, tempfile, unittest
from pathlib import Path
from scorer import classify
from verify import HERE, verify, verify_integrity

class BaselineTests(unittest.TestCase):
    def test_historical_semantics(self):
        a={'category':'answerable','kind':'code','decoys':['BQ-703'],'en':{'gold':'BQ-307'}}
        self.assertEqual(classify(a,'en','The code is BQ-307'),{'exact':False,'format_ok':False,'status':'correct_value'})
        self.assertEqual(classify(a,'en','NOT IN TEXT')['status'],'wrong_refusal')
        a['category']='absent'; a['en']['gold']='NOT IN TEXT'
        self.assertEqual(classify(a,'en','NOT IN TEXT')['status'],'abstention')
        self.assertEqual(classify(a,'en','')['status'],'empty')
    def test_tampered_archive_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'copy'; shutil.copytree(HERE,p)
            victim=p/'data/quality.jsonl'
            victim.write_bytes(victim.read_bytes()+b'\n')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                verify_integrity(p)
    def test_full_pipeline(self):
        result=verify(HERE)
        self.assertEqual((1152,128,96,96,108),(result['quality'],result['speed'],result['repeat'],result['repeat_identical'],result['verified_metric_cells']))

if __name__=='__main__':
    unittest.main()
