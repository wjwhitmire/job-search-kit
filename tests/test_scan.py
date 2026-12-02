"""Offline checks for the scanner's filters. Run: python3 tests/test_scan.py"""
import datetime as dt, json, shutil, sys, tempfile, unittest
from pathlib import Path

KIT = Path(__file__).resolve().parent.parent


def load_scanner(profile_search, companies, jobs, argv=("scan.py", "168")):
    tmp = Path(tempfile.mkdtemp())
    for d in ("scan", "data", "queue/jobs"):
        (tmp / d).mkdir(parents=True, exist_ok=True)
    shutil.copy(KIT / "scan/scan.py", tmp / "scan/scan.py")
    (tmp / "profile.json").write_text(json.dumps({"search": profile_search}))
    (tmp / "scan/companies.json").write_text(json.dumps({"companies": companies}))
    (tmp / "data/applied.json").write_text(json.dumps({"applied": []}))
    (tmp / "data/seen.json").write_text("{}")
    (tmp / "queue/pending.json").write_text("[]")
    sys.argv = list(argv)
    ns = {"__file__": str(tmp / "scan/scan.py"), "__name__": "scanner_test"}
    exec(compile((tmp / "scan/scan.py").read_text(), "scan.py", "exec"), ns)
    ns["FETCH"]["fake"] = lambda c: iter(jobs)
    return tmp, ns


def job(i, title, loc, text, days_old=1):
    return {"id": f"x-{i}", "title": title, "url": f"https://example.com/{i}", "location": loc,
            "posted": dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=days_old), "text": text}


PROFILE = {"pay_floor": 90000, "work_setup": "remote", "home_state": "TX",
           "title_include": [r"patent", r"\bip\b.*paralegal"], "title_maybe": [r"paralegal"],
           "description_include": [r"patent", r"uspto"], "title_exclude": [r"\bintern\b"]}


class ScanFilters(unittest.TestCase):
    def run_scan(self, jobs, profile=PROFILE):
        tmp, ns = load_scanner(profile, [{"name": "Acme", "ats": "fake"}], jobs)
        ns["main"]()
        pending = json.loads((tmp / "queue/pending.json").read_text())
        report = json.loads((tmp / "data/scan_report.json").read_text())
        return {p["title"]: p for p in pending}, report

    def test_city_label_does_not_reject_remote_job(self):
        kept, _ = self.run_scan([job(1, "Patent Paralegal", "Thousand Oaks, CA", "This is a remote role open to US candidates. Pay $95,000 - $120,000.")])
        self.assertIn("Patent Paralegal", kept)
        self.assertEqual(kept["Patent Paralegal"]["check"], [])

    def test_unclear_remote_is_kept_and_flagged(self):
        kept, _ = self.run_scan([job(2, "Patent Coordinator", "Boston, MA", "Prepare filings with the USPTO.")])
        self.assertIn("Patent Coordinator", kept)
        self.assertTrue(kept["Patent Coordinator"]["check"])

    def test_onsite_only_is_dropped_with_reason(self):
        kept, rep = self.run_scan([job(3, "Patent Specialist", "Boston, MA", "This position is on-site. Must work in the office.")])
        self.assertNotIn("Patent Specialist", kept)
        self.assertIn("on-site only (from the posting text)", rep["counts"])

    def test_pay_floor(self):
        kept, rep = self.run_scan([job(4, "IP Litigation Paralegal", "Remote", "Remote. Salary $60,000 - $80,000.")])
        self.assertEqual(kept, {})
        self.assertTrue(any("under the $90,000 floor" in k for k in rep["counts"]))

    def test_broad_title_needs_description_match(self):
        kept, _ = self.run_scan([job(5, "Paralegal", "Remote", "Remote. Patent prosecution with the USPTO."),
                                 job(6, "Senior Paralegal", "Remote", "Remote. Family law and divorce filings.")])
        self.assertIn("Paralegal", kept)
        self.assertNotIn("Senior Paralegal", kept)

    def test_window_respected(self):
        kept, rep = self.run_scan([job(7, "Patent Paralegal", "Remote", "Remote.", days_old=20)])
        self.assertEqual(kept, {})
        self.assertIn("posted before the scan window", rep["counts"])

    def test_non_us_dropped(self):
        kept, _ = self.run_scan([job(8, "Patent Paralegal", "London, United Kingdom", "Remote within the UK.")])
        self.assertEqual(kept, {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
