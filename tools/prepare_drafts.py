#!/usr/bin/env python3
"""Prepare a local draft dataset from the Pages ranking, validating totals and ranks."""
import argparse, json, re
from pathlib import Path

KEYS = ("n", "unique", "days", "phone", "cw", "digital", "special")

def prepare(source):
    rows = source["operators"]
    calls = [d["call"] for d in rows]
    if len(calls) != len(set(calls)) or any(not re.fullmatch(r"[A-Z0-9]+", c) for c in calls):
        raise ValueError("Invalid or duplicate operator callsign")
    if sum(d["n"] for d in rows) + source["unassigned"] != source["total"]:
        raise ValueError("QSO totals do not reconcile")
    for d in rows:
        if any(not isinstance(d[k], int) or d[k] < 0 for k in (*KEYS, "bands")):
            raise ValueError("Invalid statistic: " + d["call"])
        if d["phone"] + d["cw"] + d["digital"] != d["n"]:
            raise ValueError("Mode totals do not reconcile: " + d["call"])
        if d["special"] > d["n"] or d["unique"] > d["n"] or d["days"] > d["n"]:
            raise ValueError("Invalid subset: " + d["call"])
        ranks = {k: 1 + sum(x[k] > d[k] for x in rows) if d[k] else None for k in KEYS}
        if d["ranks"] != ranks:
            raise ValueError("Ranking mismatch: " + d["call"])
    return [{**d, "date": "–"} for d in rows]

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("output", type=Path)
    args = p.parse_args()
    rows = prepare(json.loads(args.source.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(rows, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{len(rows)} draft records prepared. No issue date set; not released.")
