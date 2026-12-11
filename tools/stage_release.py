#!/usr/bin/env python3
"""Check a complete batch of final diplomas and create a staging tree, never upload."""
import argparse, hashlib, json, shutil
from pathlib import Path
import fitz
from PIL import Image

def stage(source, dataset, dest):
    if dataset.get("status") != "approved":
        raise ValueError("Ranking must explicitly be marked approved")
    if dest.exists() and any(dest.iterdir()):
        raise ValueError("Staging directory must be empty")
    rows=dataset["operators"]
    calls=[d["call"] for d in rows]
    if len(calls)!=len(set(calls)) or not all(c.isascii() and c.isalnum() and c==c.upper() for c in calls):
        raise ValueError("Invalid callsigns")
    expected={f"TDN-Operator-{c}.{ext}" for c in calls for ext in ("pdf","png")}
    actual={p.name for p in source.iterdir() if p.suffix.lower() in (".pdf",".png")}
    if actual!=expected:
        raise ValueError("Missing or unexpected diploma files: "+str(expected^actual))
    manifest={"version":"1.0.0","released":True,"files":{}}
    checks=[]
    for d in rows:
        call=d["call"]
        pdf=source/f"TDN-Operator-{call}.pdf"
        png=source/f"TDN-Operator-{call}.png"
        with fitz.open(pdf) as doc:
            if len(doc)!=1 or abs(doc[0].rect.width-841.89)>1 or abs(doc[0].rect.height-595.28)>1:
                raise ValueError("Not A4 landscape: "+call)
            page=doc[0]; text=page.get_text()
            if "NICHT FREIGEGEBEN" in text or "Vorläufige Auswertung" in text or call not in text or "Operator Award" not in text:
                raise ValueError("Draft or invalid PDF: "+call)
            if not any("Allura" in str(f) for f in page.get_fonts()):
                raise ValueError("Allura missing: "+call)
            rendered=page.get_pixmap(dpi=300,alpha=False)
            with Image.open(png) as im:
                if im.size!=(rendered.width,rendered.height) or im.convert("RGB").tobytes()!=rendered.samples:
                    raise ValueError("PDF and PNG differ: "+call)
                dpi=im.info.get("dpi",(0,0))
                if any(abs(x-300)>1 for x in dpi):
                    raise ValueError("Incorrect PNG resolution: "+call)
        manifest["files"][call]={"pdf":f"diplomas/print/{pdf.name}","png":f"diplomas/digital/{png.name}"}
        checks.extend((f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {manifest['files'][call][k]}" for f,k in ((pdf,"pdf"),(png,"png"))))
    for call, paths in manifest["files"].items():
        for path in paths.values():
            target=dest/path
            target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(source/target.name,target)
    (dest/"data").mkdir(parents=True,exist_ok=True)
    (dest/"data"/"downloads.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    (dest/"data"/"operators.json").write_text(json.dumps(dataset,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (dest/"SHA256SUMS.txt").write_text("\n".join(checks)+"\n",encoding="utf-8")
    return len(calls)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("source",type=Path)
    p.add_argument("ranking",type=Path)
    p.add_argument("staging",type=Path)
    a=p.parse_args()
    print(f"{stage(a.source,json.loads(a.ranking.read_text(encoding='utf-8')),a.staging)} operator pairs staged locally. Nothing uploaded.")
