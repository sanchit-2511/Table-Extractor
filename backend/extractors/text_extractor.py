import csv
import io
import re

import pandas as pd


def extract_table_from_text(raw_text: str) -> pd.DataFrame:
    """
    Heuristic table extraction for plain text / CSV-like files.
    Tries to sniff a delimiter (comma, tab, pipe, semicolon); falls back to
    splitting on runs of 2+ spaces, which is common in printed/report-style
    text tables.
    """
    sample = raw_text[:5000]

    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",\t;|")
        delimiter = dialect.delimiter
    except csv.Error:
        delimiter = None

    if delimiter:
        df = pd.read_csv(io.StringIO(raw_text), sep=delimiter, engine="python", on_bad_lines="skip")
        if df.shape[1] > 1:
            return df

    # Fallback: split on 2+ consecutive spaces (typical for monospace/report text)
    lines = [ln for ln in raw_text.splitlines() if ln.strip()]
    if not lines:
        return pd.DataFrame()

    rows = [[c.strip() for c in re.split(r"\s{2,}", ln.strip())] for ln in lines]
    width = max(len(r) for r in rows)
    rows = [(r + [""] * width)[:width] for r in rows]

    if width < 2:
        return pd.DataFrame()

    headers, data_rows = rows[0], rows[1:]
    return pd.DataFrame(data_rows, columns=headers)
