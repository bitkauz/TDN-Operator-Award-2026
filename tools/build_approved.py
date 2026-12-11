#!/usr/bin/env python3
"""Build a verified, user-approved v1.0.0 release in a fresh local workspace."""
from pathlib import Path
import hashlib, json, os, subprocess, sys
from prepare_drafts import prepare
from stage_release import stage

ROOT=Path(__file__).resolve().parents[1]
def main():
    approval=json.loads((ROOT/"release/approval.json").read_text(encoding="utf-8"))
    assert approval["version"]=="1.0.0"
    assert all(approval.get(k) is True for k in ("approved_data","approved_assets","approved_publication"))
    assert approval["issue_date"]=="2026-12-11"
    ranking_path=ROOT/"docs/data/operators.json"
    ranking_bytes=ranking_path.read_bytes()
    blob=hashlib.sha1(b"blob "+str(len(ranking_bytes)).encode()+b"\0"+ranking_bytes).hexdigest()
    if blob!=approval["ranking_source_git_blob"]:
        raise ValueError("Approved ranking snapshot no longer matches")
    dataset=json.loads(ranking_bytes)
    assert dataset["period"]==approval["period"] and len(dataset["operators"])==14
    assert dataset["total"]==11262 and dataset["unassigned"]==14
    for name in ("darc.png","h73.png","lion.png","skyline.png"):
        b=(ROOT/"generator/assets"/name).read_bytes()
        if hashlib.sha256(b).hexdigest()!=approval["asset_sha256"][name]:
            raise ValueError("Approved asset mismatch: "+name)
    rows=prepare(dataset)
    dataset.update(status="approved",issue_date=approval["issue_date"],version="1.0.0")
    workspace=ROOT/".local/production"
    workspace.mkdir(parents=True,exist_ok=False)
    records=workspace/"operators.json"
    records.write_text(json.dumps(rows,ensure_ascii=False),encoding="utf-8")
    final=workspace/"final"
    subprocess.run([sys.executable,str(ROOT/"generator/generate.py"),str(records),str(final),"--final","--issue-date",approval["issue_date"],"--approved-data","--approved-assets"],check=True,cwd=ROOT)
    count=stage(final,dataset,workspace/"staging")
    if count!=14:raise ValueError("Unexpected diploma count")
    print("Approved production build: 14 PDF and 14 PNG files verified, ready for publication.")
if __name__=="__main__":
    main()
