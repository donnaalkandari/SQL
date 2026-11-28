"""Validate fictional intake data and produce auditable SQLite and CSV reports."""
import argparse
import csv
from datetime import date
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
FIELDS = ("request_id", "received_date", "channel", "status", "response_hours")
CHANNELS = {"web": "Web", "referral": "Referral", "phone": "Phone"}
STATES = {"open": "Open", "closed": "Closed"}


def normalized(row):
    request_id, received, channel, status, hours = (x.strip() for x in row)
    request_id = request_id.upper()
    if not re.fullmatch(r"RQ-[0-9]{3}", request_id):
        raise ValueError("invalid request ID")
    try:
        if date.fromisoformat(received).isoformat() != received:
            raise ValueError()
    except ValueError:
        raise ValueError("invalid received date") from None
    if channel.lower() not in CHANNELS:
        raise ValueError("unknown channel")
    if status.lower() not in STATES:
        raise ValueError("unknown status")
    if not hours and status.lower() == "closed":
        raise ValueError("closed inquiry missing response time")
    if hours and (not re.fullmatch(r"[0-9]{1,3}", hours) or int(hours) > 720):
        raise ValueError("invalid response time")
    return request_id, received, CHANNELS[channel.lower()], STATES[status.lower()], int(hours) if hours else None


def read_intake(source):
    accepted, rejects, seen = [], [], set()
    with Path(source).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        if tuple(next(reader, [])) != FIELDS:
            raise ValueError("expected CSV headers: " + ",".join(FIELDS))
        while True:
            line = reader.line_num + 1
            try:
                row = next(reader)
            except StopIteration:
                break
            supplied_id = (row[0].strip().upper() if row else "")[:80]
            try:
                if len(row) != len(FIELDS):
                    raise ValueError("wrong number of columns")
                clean = normalized(row)
                if clean[0] in seen:
                    raise ValueError("duplicate request ID")
            except ValueError as error:
                rejects.append((line, supplied_id, str(error)))
            else:
                accepted.append(clean)
                seen.add(clean[0])
    return accepted, rejects


def safe_csv(row):
    # Keep quarantine text from being treated as a spreadsheet formula.
    markers = ("=", "+", "-", "@", "\t", "\r", "\n")
    return tuple("'" + v if isinstance(v, str) and v.startswith(markers) else v for v in row)


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        out = csv.writer(handle)
        out.writerow(fields)
        out.writerows(safe_csv(row) for row in rows)


def run(source, output_dir):
    source, output_dir = Path(source).resolve(), Path(output_dir).resolve()
    outputs = ("intake.sqlite3", "rejects.csv", "report.csv")
    if source in {(output_dir / name).resolve() for name in outputs}:
        raise ValueError("output must not replace the input file")
    accepted, rejects = read_intake(source)
    output_dir.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".intake-", dir=output_dir) as temporary:
        temp = Path(temporary)
        db = sqlite3.connect(temp / outputs[0])
        try:
            with db:
                db.execute("""CREATE TABLE intake (
                    request_id TEXT PRIMARY KEY, received_date TEXT NOT NULL,
                    channel TEXT NOT NULL CHECK(channel IN ('Web','Referral','Phone')),
                    status TEXT NOT NULL CHECK(status IN ('Open','Closed')),
                    response_hours INTEGER CHECK(response_hours BETWEEN 0 AND 720),
                    CHECK(status != 'Closed' OR response_hours IS NOT NULL)
                )""")
                db.execute("""CREATE TABLE rejects (
                    line_number INTEGER PRIMARY KEY, supplied_id TEXT NOT NULL, reason TEXT NOT NULL
                )""")
                db.executemany("INSERT INTO intake VALUES (?,?,?,?,?)", accepted)
                db.executemany("INSERT INTO rejects VALUES (?,?,?)", rejects)
                db.executescript((HERE / "views.sql").read_text(encoding="utf-8"))
                result = db.execute((HERE / "report.sql").read_text(encoding="utf-8"))
                write_csv(temp / outputs[2], [item[0] for item in result.description], result)
                write_csv(temp / outputs[1], ("line_number", "supplied_id", "reason"), rejects)
        finally:
            db.close()
        for name in outputs:
            (temp / name).replace(output_dir / name)
    return len(accepted), len(rejects)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--output-dir", type=Path, default=Path("demo-output"))
    args = parser.parse_args()
    try:
        accepted, rejected = run(args.source, args.output_dir)
    except (ValueError, OSError, csv.Error, sqlite3.Error) as error:
        parser.exit(1, f"Error: {error}\n")
    print(f"Read {accepted + rejected} rows: {accepted} accepted, {rejected} rejected.")


if __name__ == "__main__":
    main()

