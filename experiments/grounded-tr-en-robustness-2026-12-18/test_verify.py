import shutil,tempfile,unittest
from pathlib import Path
from verify import HERE,verify
class Evidence(unittest.TestCase):
    def test_verified(self): self.assertEqual(sum(x['n'] for m in verify().values() for x in m.values()),352)
    def test_tamper(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'x';shutil.copytree(HERE,p)
            with (p/'evidence.jsonl').open('ab') as f: f.write(b'\n')
            with self.assertRaises(AssertionError): verify(p)
