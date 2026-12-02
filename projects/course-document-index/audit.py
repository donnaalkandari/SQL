import csv
import sqlite3
import sys
from pathlib import Path

SCHEMA = """
CREATE TABLE records (
 source TEXT, page INTEGER CHECK(page > 0), course TEXT, kind TEXT,
 code TEXT, text TEXT, normalized TEXT, decision TEXT,
 PRIMARY KEY(source, page, course, kind, code)
);
"""
AUDIT = """
SELECT course, kind, code, COUNT(*) AS occurrences,
       CASE WHEN COUNT(DISTINCT normalized) > 1 THEN 'conflict' ELSE 'duplicate' END AS flag
FROM records GROUP BY course, kind, code HAVING COUNT(*) > 1
ORDER BY course, kind, code;
"""

def run(source, output):
    with sqlite3.connect(":memory:") as db, open(source, encoding="utf-8", newline="") as handle:
        db.executescript(SCHEMA)
        for line, row in enumerate(csv.DictReader(handle), 2):
            try:
                file, page, course, kind, code, text, decision = (
                    row[k].strip() for k in ("source", "page", "course", "kind", "code", "text", "decision")
                )
                if not all((file, course, code, text)) or kind not in {"objective", "rubric"}:
                    raise ValueError("missing field or invalid record type")
                if decision not in {"canonical", "ignore_copy", "needs_review"}:
                    raise ValueError("invalid reviewer decision")
                db.execute("INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                           (file, int(page), course, kind, code, text, " ".join(text.casefold().split()), decision))
            except (AttributeError, KeyError, ValueError, sqlite3.IntegrityError) as exc:
                raise ValueError(f"Input line {line}: {exc}") from exc
        rows = db.execute(AUDIT).fetchall()
    with open(output, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(("course", "kind", "code", "occurrences", "flag"))
        writer.writerows(rows)
    return rows

if __name__ == "__main__":
    base = Path(__file__).parent
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else base / "records.csv",
        Path(sys.argv[2]) if len(sys.argv) > 2 else Path("audit.csv"))
