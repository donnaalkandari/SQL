# Course-document indexing and quality checks

An AI-assisted work sample using a **fictional** course pack. It demonstrates how a records coordinator can turn hand-entered curriculum and rubric rows into a traceable index, then use SQL to flag repeated records without discarding source evidence.

| Review item | Source locations | Reviewer decision |
| --- | --- | --- |
| O1: repeated objective | Syllabus p. 2; guide p. 4 | Keep the syllabus wording; retain the guide as a traceable copy. |
| R1: conflicting rubric criterion | Rubric p. 1; guide p. 5 | Escalate both versions to the course owner; don't merge or publish either yet. |

The [sample records](records.csv) include a source identifier, page, course, type, item code, text, and example reviewer decision. The [Python script](audit.py) validates identifiers and reviewer labels, loads SQLite, and groups by course, type, and code. Capitalization and repeated whitespace are ignored for comparison; differing normalized text is flagged as a conflict. The script does not extract PDFs, verify document versions, or make reviewer decisions.

## Run it

From this folder, run `python3 audit.py records.csv audit.csv`. Compare the result with [expected_audit.csv](expected_audit.csv): six index rows, four unique item keys, one duplicate group, and one conflict group. No dependencies beyond Python 3.
