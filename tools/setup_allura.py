#!/usr/bin/env python3
"""Download the original Allura font to a local, untracked location."""
import argparse, base64, hashlib, json
from pathlib import Path
from urllib.request import Request, urlopen

BLOBS={"Allura-Regular.ttf":"dd197a26fb5d836bedb73aead3c6fc6f4c9ca864","OFL.txt":"e5f81cefd10af098bb6739e165d30a4a85455629"}

def fetch(sha):
    req=Request("https://api.github.com/repos/google/fonts/git/blobs/"+sha,headers={"User-Agent":"TDN-Operator-Award","Accept":"application/vnd.github+json"})
    with urlopen(req,timeout=30) as resp:
        obj=json.load(resp)
    data=base64.b64decode(obj["content"])
    digest=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
    if digest!=sha:
        raise ValueError("Unexpected Git blob hash")
    return data

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    a=p.parse_args()
    a.directory.mkdir(parents=True,exist_ok=True)
    for name,sha in BLOBS.items():
        data=fetch(sha)
        (a.directory/name).write_bytes(data)
    print("Set TDN_ALLURA_FONT to", (a.directory/"Allura-Regular.ttf").resolve())
