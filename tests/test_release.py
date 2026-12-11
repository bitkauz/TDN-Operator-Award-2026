#!/usr/bin/env python3
"""Exercise the actual generator and release checks with synthetic artwork only."""
import copy
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
def run(*args, expect=True, env=None):
    r=subprocess.run([sys.executable,*map(str,args)],cwd=ROOT,env=env,capture_output=True,text=True)
    if (r.returncode==0)!=expect:
        raise AssertionError(f"Unexpected exit {r.returncode}: {args}\n{r.stdout}\n{r.stderr}")
    return r

def main():
    dataset=json.loads((ROOT/"docs/data/operators.json").read_text(encoding="utf-8"))
    assert dataset["status"] in ("provisional","approved")
    dataset["status"]="provisional"
    dataset.pop("issue_date",None)
    assert len(dataset["operators"])==14
    assert dataset["total"]==11262
    with tempfile.TemporaryDirectory() as td:
        tmp=Path(td)
        # Work with a private copy and simple synthetic images, not the real logos.
        import shutil
        gen=tmp/"generator"
        gen.mkdir()
        shutil.copy2(ROOT/"generator/generate.py",gen/"generate.py")
        assets=gen/"assets";assets.mkdir()
        for name in ("darc.png","h73.png","lion.png","skyline.png"):
            Image.new("RGB",(240,120),"white").save(assets/name)
        records=tmp/"records.json"
        run("tools/prepare_drafts.py",ROOT/"docs/data/operators.json",records)
        approved={**dataset,"status":"approved","issue_date":"2026-12-11"}
        ranking=tmp/"approved.json"
        ranking.write_text(json.dumps(approved),encoding="utf-8")
        final=tmp/"final"
        cmd=(gen/"generate.py",records,final,"--final","--issue-date","2026-12-11")
        run(*cmd,expect=False)
        env=dict(os.environ);env.pop("TDN_ALLURA_FONT",None)
        run(*cmd,"--approved-data","--approved-assets",expect=False,env=env)
        run(*cmd,"--approved-data","--approved-assets")
        stage=tmp/"staging"
        run("tools/stage_release.py",final,ranking,stage)
        manifest=json.loads((stage/"data/downloads.json").read_text())
        assert len(manifest["files"])==14 and manifest["released"] is True
        assert manifest["issue_date"]=="2026-12-11"
        for pair in manifest["files"].values():
            assert all((stage/v).is_file() for v in pair.values())
        assert len((stage/"SHA256SUMS.txt").read_text().splitlines())==28
        # A stale batch with a different date or even a changed statistic must fail.
        bad=copy.deepcopy(approved);bad["issue_date"]="2026-12-12"
        ranking.write_text(json.dumps(bad))
        run("tools/stage_release.py",final,ranking,tmp/"bad-date",expect=False)
        bad=copy.deepcopy(approved);bad["operators"][0]["bands"]+=1
        ranking.write_text(json.dumps(bad))
        run("tools/stage_release.py",final,ranking,tmp/"bad-stat",expect=False)
        ranking.write_text(json.dumps(dataset))
        run("tools/stage_release.py",final,ranking,tmp/"provisional",expect=False)
        ranking.write_text(json.dumps(approved))
        (final/"TDN-Operator-DM5CB.png").unlink()
        run("tools/stage_release.py",final,ranking,tmp/"missing",expect=False)
        assert not (tmp/"bad-date").exists()
        assert not (tmp/"bad-stat").exists()
        assert not (tmp/"provisional").exists()
        assert not (tmp/"missing").exists()
    print("Release smoke test passed: 14 synthetic diploma pairs, font checks, manifest and failure cases. No publication.")

if __name__=="__main__":
    main()
