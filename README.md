# CSV-to-JSON cleaner

A small, robust CSV-to-JSON cleaner (Python 3.13, standard library only).

It reads `/input/<id>.in` and writes the JSON answer to `/output/<id>.out`:
the first non-blank row is the header, every later non-blank row becomes
one object with the header names as keys (in header order). Values are kept
exactly as strings — never converted to numbers, booleans or null; empty or
missing fields become `null`; fully blank rows are skipped; quoted fields
keep commas, line breaks and spaces verbatim, with `""` meaning one `"`.

Run: `python3 main.py`
