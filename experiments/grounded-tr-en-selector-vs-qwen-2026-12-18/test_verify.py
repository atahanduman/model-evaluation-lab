import unittest,shutil,tempfile
from pathlib import Path
import verify
class Evidence(unittest.TestCase):
 def test_full(self): self.assertEqual(sum(x['n'] for x in verify.verify().values()),200)
 def test_tamper(self):
  old=verify.P
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'s';shutil.copytree(old,p)
   with (p/'evidence.jsonl').open('ab') as f:f.write(b'\n')
   try:
    verify.P=p
    with self.assertRaises(AssertionError):verify.verify()
   finally:verify.P=old
