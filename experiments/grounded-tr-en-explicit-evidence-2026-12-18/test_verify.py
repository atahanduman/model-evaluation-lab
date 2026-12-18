import unittest,tempfile,shutil
from pathlib import Path
import verify
class Evidence(unittest.TestCase):
 def test_full(self): self.assertEqual(sum(c['n'] for m in verify.verify().values() for c in m['slices'].values()),192)
 def test_tamper(self):
  source=verify.p
  with tempfile.TemporaryDirectory() as td:
   dst=Path(td)/'copy'; shutil.copytree(source,dst)
   with (dst/'evidence.jsonl').open('ab') as f:f.write(b'\n')
   try:
    verify.p=dst
    with self.assertRaises(AssertionError): verify.verify()
   finally: verify.p=source
