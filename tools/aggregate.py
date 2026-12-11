#!/usr/bin/env python3
"""Build a provisional operator ranking from the compact QSL-Auswertung JSON."""
import argparse
import json
from pathlib import Path
from collections import Counter

PHONE={"FM","SSB","USB","LSB"}
CW={"CW","A1A"}
DIGITAL={"FT8","FT4","FT2","MFSK","RTTY","PSK"}
KEYS=("n","unique","days","phone","cw","digital","special")

def normalize(v):
    return str(v or "").strip().upper()

def aggregate(records, start="20260401", end="20260630"):
    stats={}
    outside=unassigned=total=0
    for q in records:
        day=normalize(q.get("date") or q.get("qso_date"))
        if not (len(day)==8 and day.isdigit() and start<=day<=end):
            outside+=1
            continue
        total+=1
        op=normalize(q.get("operator_call") or q.get("operator"))
        if not op:
            unassigned+=1
            continue
        d=stats.setdefault(op,{"call":op,"n":0,"worked":set(),"dates":set(),"band_set":set(),"station_set":set(),"modes":Counter(),"phone":0,"cw":0,"digital":0,"other":0,"special":0})
        d["n"]+=1
        d["dates"].add(day)
        for key,value in (("worked",q.get("worked") or q.get("worked_callsign")),("band_set",q.get("band")),("station_set",q.get("station") or q.get("station_callsign"))):
            if normalize(value):
                d[key].add(normalize(value))
        m=normalize(q.get("mode"))
        d["modes"][m or "UNBEKANNT"]+=1
        d["phone" if m in PHONE else "cw" if m in CW else "digital" if m in DIGITAL else "other"]+=1
        if normalize(q.get("station") or q.get("station_callsign"))=="DL26TDN":
            d["special"]+=1
    rows=[]
    for d in stats.values():
        d["unique"]=len(d.pop("worked"))
        d["days"]=len(d.pop("dates"))
        d["bands"]=len(d["band_set"])
        d["band_list"]=sorted(d.pop("band_set"))
        d["stations"]=sorted(d.pop("station_set"))
        rows.append(d)
    for d in rows:
        d["ranks"]={k:1+sum(x[k]>d[k] for x in rows) if d[k]>0 else None for k in KEYS}
    rows.sort(key=lambda d:(-d["n"],d["call"]))
    return rows,{"input":len(records),"in_period":total,"outside":outside,"unassigned":unassigned,"operators":len(rows)}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--start",default="20260401")
    p.add_argument("--end",default="20260630")
    a=p.parse_args()
    rows,summary=aggregate(json.loads(a.input.read_text(encoding="utf-8-sig")),a.start,a.end)
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(summary,ensure_ascii=False))
