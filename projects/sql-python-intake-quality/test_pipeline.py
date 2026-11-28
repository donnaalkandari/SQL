import csv
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

from pipeline import HERE, normalized, run, safe_csv


class PipelineTest(unittest.TestCase):
    def test_fixture_and_report(self):
        with TemporaryDirectory() as folder:
            output = Path(folder)
            self.assertEqual(run(HERE / "sample_intake.csv", output), (7, 5))
            with (output / "report.csv").open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            june_web = next(x for x in rows if (x["intake_month"], x["channel"]) == ("2026-06", "Web"))
            self.assertEqual(
                [june_web[x] for x in ("inquiries", "closed", "within_4h", "within_4h_pct")],
                ["3", "2", "2", "66.7"],
            )
            with (output / "rejects.csv").open(newline="", encoding="utf-8") as handle:
                rejects = list(csv.DictReader(handle))
            self.assertEqual(len(rejects), 5)
            self.assertEqual(rejects[0]["reason"], "duplicate request ID")
            db = sqlite3.connect(output / "intake.sqlite3")
            try:
                self.assertEqual(db.execute("SELECT count(*) FROM open_queue").fetchone(), (3,))
                self.assertEqual(db.execute("SELECT sum(rejected) FROM reject_summary").fetchone(), (5,))
            finally:
                db.close()
            self.assertEqual(run(HERE / "sample_intake.csv", output), (7, 5))

    def test_date_and_response_rules(self):
        self.assertEqual(normalized(["rq-201", "2026-07-01", " WEB ", "OPEN", ""]), ("RQ-201", "2026-07-01", "Web", "Open", None))
        with self.assertRaisesRegex(ValueError, "received date"):
            normalized(["RQ-201", "2026-07-32", "Web", "Open", ""])
        with self.assertRaisesRegex(ValueError, "response time"):
            normalized(["RQ-201", "2026-07-01", "Web", "Open", "-2"])
        self.assertEqual(safe_csv(("=A1", "normal")), ("'=A1", "normal"))

    def test_input_not_overwritten(self):
        with TemporaryDirectory() as folder:
            output = Path(folder)
            source = output / "report.csv"
            source.write_text("unchanged", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must not replace"):
                run(source, output)
            self.assertEqual(source.read_text(encoding="utf-8"), "unchanged")


if __name__ == "__main__":
    unittest.main()

