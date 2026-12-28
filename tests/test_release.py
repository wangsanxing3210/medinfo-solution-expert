import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
from validate_source import validate
from build_workbuddy import build

class ReleaseTests(unittest.TestCase):
    def test_source(self):
        self.assertEqual(validate(),[])

    def test_export(self):
        with tempfile.TemporaryDirectory() as temp:
            p=build(temp)
            version=(ROOT/'VERSION').read_text().strip()
            prefix='skills/medinfo-solution-expert/'
            with ZipFile(p) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual(len(z.namelist()),len(set(z.namelist())))
                m=json.loads(z.read('.codebuddy-plugin/plugin.json'))
                self.assertEqual(m['version'],version)
                self.assertEqual(m['homepage'],'https://github.com/wangsanxing3210/medinfo-solution-expert')
                self.assertEqual(z.read(prefix+'LICENSE'),(ROOT/'LICENSE').read_bytes())
                actual=z.read(prefix+'SKILL.md').decode()
                self.assertEqual(actual.split('---',2)[2],(ROOT/'SKILL.md').read_text().split('---',2)[2])
                self.assertIn('display_name:',actual.split('---',2)[1])
                for dirname in ('assets','references'):
                    for file in (ROOT/dirname).rglob('*'):
                        if file.is_file():
                            self.assertEqual(z.read(prefix+file.relative_to(ROOT).as_posix()),file.read_bytes())
                for name in ('scripts/check_budget.py','scripts/check_trace.py','tests/test_project_checks.py','scripts/check_evidence.py','scripts/check_bid.py','tests/test_evidence_bid.py'):
                    self.assertEqual(z.read(prefix+name),(ROOT/name).read_bytes())
                self.assertNotIn(prefix+'scripts/build_workbuddy.py',z.namelist())
                self.assertNotIn('.github/workflows/ci.yml',z.namelist())
            hash1=hashlib.sha256(p.read_bytes()).hexdigest()
            self.assertTrue(p.with_suffix('.zip.sha256').read_text().startswith(hash1+'  '))
            self.assertEqual(hashlib.sha256(build(temp).read_bytes()).hexdigest(),hash1)

if __name__=='__main__':
    unittest.main()
