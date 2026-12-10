"""Robust CSV-to-JSON cleaner.

Reads the single /input/<id>.in file and writes the JSON answer to
/output/<id>.out. Standard library only, no network, deterministic.

Rules (from the competition brief):
- Row ends at LF or CRLF outside quotes; the file may mix both; the
  last row may lack a line break.
- Unquoted field: runs to the next comma or line break, spaces/tabs
  trimmed at both ends, interior kept.
- Quoted field: optional spaces/tabs, opening quote, value, closing
  quote, optional spaces/tabs. Inside quotes everything is kept
  exactly (commas, LF/CRLF line breaks, spaces/tabs at the ends);
  "" inside quotes is one double quote.
- Empty field (no characters) is null; a quoted "  " is kept as a
  string of spaces. Missing fields are null; extra fields ignored.
- A fully blank row (every field empty) is skipped wherever it is.
- First non-blank row is the header; header names trimmed.
- Values are never converted: "007", "true", "null" stay strings.
- No data rows -> [].
"""

import json
import os

IN_DIR = "/input"
OUT_DIR = "/output"


def parse_rows(text):
    """Split CSV text into a list of rows; each row is a list of field values.

    A field value is the exact string, or "" when the field is empty.
    """
    rows = []
    n = len(text)
    i = 0
    while i < n:
        fields = []
        while True:
            # Skip spaces/tabs before the field.
            j = i
            while j < n and text[j] in " \t":
                j += 1
            if j < n and text[j] == '"':
                # Quoted field: keep everything inside verbatim.
                j += 1
                buf = []
                while j < n:
                    c = text[j]
                    if c == '"':
                        if j + 1 < n and text[j + 1] == '"':
                            buf.append('"')
                            j += 2
                        else:
                            j += 1
                            break
                    else:
                        buf.append(c)
                        j += 1
                value = "".join(buf)
                while j < n and text[j] in " \t":
                    j += 1
            else:
                # Unquoted field: runs to comma or line break, trimmed.
                k = j
                while k < n and text[k] not in ",\r\n":
                    k += 1
                value = text[j:k].strip(" \t")
                j = k
            fields.append(value)
            if j < n and text[j] == ",":
                i = j + 1
                continue
            # Row end: CRLF, LF, or end of file.
            if j < n and text[j] == "\r":
                j += 2
            elif j < n and text[j] == "\n":
                j += 1
            i = j
            break
        rows.append(fields)
    return rows


def clean(text):
    """Convert CSV text to the list of record dicts for the JSON answer."""
    header = None
    records = []
    for fields in parse_rows(text):
        if all(v == "" for v in fields):
            continue  # fully blank row: skipped wherever it is
        if header is None:
            header = fields
            continue
        record = {}
        for k, name in enumerate(header):
            record[name] = (
                fields[k] if k < len(fields) and fields[k] != "" else None
            )
        records.append(record)
    return records


def main():
    names = sorted(
        name for name in os.listdir(IN_DIR) if name.endswith(".in")
    )
    in_name = names[0]
    stem = in_name[: -len(".in")]
    with open(
        os.path.join(IN_DIR, in_name), encoding="utf-8", newline=""
    ) as f:
        text = f.read()
    answer = json.dumps(clean(text), ensure_ascii=False, separators=(",", ":"))
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(
        os.path.join(OUT_DIR, stem + ".out"),
        "w",
        encoding="utf-8",
        newline="",
    ) as f:
        f.write(answer)


if __name__ == "__main__":
    main()
