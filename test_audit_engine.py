import csv
import tempfile
import unittest
from datetime import date
from pathlib import Path
from audit_engine import assess, run, ROOT

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.control = {"max_age_days":"30"}
        self.as_of = date(2026,12,28)
        self.evidence = {"artifact_id":"EV-1", "date":"2026-12-01","result":True}
    def check(self, **changes):
        return assess(self.control, self.evidence | changes, self.as_of)[0]
    def test_pass(self): self.assertEqual(self.check(),"PASS")
    def test_missing(self): self.assertEqual(assess(self.control,None,self.as_of)[0],"MISSING")
    def test_failed(self): self.assertEqual(self.check(result=False),"FAILED")
    def test_stale(self): self.assertEqual(self.check(date="2026-10-01"),"STALE")
    def test_future(self): self.assertEqual(self.check(date="2027-01-01"),"INVALID")
    def test_nonboolean(self): self.assertEqual(self.check(result="true"),"INVALID")
    def test_report(self):
        with tempfile.TemporaryDirectory() as temp:
            out = Path(temp)
            summary = run(ROOT,out,self.as_of)
            self.assertEqual(summary["tests"],16)
            self.assertEqual(summary["passing"],11)
            self.assertEqual(summary["gap_count"],5)
            with (out/"control_results.csv").open() as f:
                rows=list(csv.DictReader(f))
            self.assertEqual(len(rows),16)
            self.assertEqual(len(rows[0]["record_sha256"]),64)
            self.assertTrue((out/"index.html").exists())

if __name__ == "__main__":
    unittest.main()
