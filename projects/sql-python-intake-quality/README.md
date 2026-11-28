# Intake Data Quality and Reporting

An AI-assisted portfolio demonstration using entirely fictional data. A coordinator receives a spreadsheet export containing inconsistent dates and labels, plus missing values and duplicate IDs. The pipeline separates accepted records from records needing manual review and produces an operational report without changing the source CSV.

## Run

Requires Python 3.10+ with the standard-library SQLite module. From this folder:

```sh
python3 pipeline.py sample_intake.csv --output-dir demo-output
python3 -m unittest -v
```

The output directory receives `intake.sqlite3`, `rejects.csv` and `report.csv`. Generated files replace the matching prior outputs. The command refuses to overwrite a source file that occupies one of those paths.

### Quality rules

- Request IDs must have the form RQ- plus three digits after trimming and uppercasing. First valid row wins; rejected records do not reserve an ID.
- Dates must be valid ISO dates; status and channels are trimmed and matched case-insensitively against controlled labels.
- A response time, where present, must be a whole number between 0 and 720. Missing response is valid for open inquiries but not for closed ones.
- A CSV with misplaced or missing columns is rejected at the file level if its headers do not match. Individual wrong-width data rows are quarantined.

## Interpret the outputs

`rejects.csv` reports source line, identifier and the reason the row did not load. Some values are normalized on acceptance, but the original source remains untouched. `report.sql` groups accepted inquiries by intake month and channel, working from the SQLite table. Four-hour rate uses all accepted requests in the group, so no recorded response does not count as meeting the target. The additional views cover open queue and data quality. Rate percentages are not business-hour SLA measures.

**Sample checkpoints:** 12 rows, 7 accepted, 5 rejected. June/Web contains 3 accepted rows, 2 closed, 2 four-hour responses and a 66.7% four-hour rate. Reconcile accepted plus rejected to source totals before sharing the report.

Use sample data only. A live workflow would need access controls, secure storage, escalation ownership, source retention rules, and metric definitions approved by the organization.

