#!/usr/bin/env python3
"""TDN operator certificate prototype. Requires reportlab, pymupdf, pillow, fonttools."""
from pathlib import Path
import argparse, hashlib, json, os, re
from datetime import date
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image
import fitz
from fontTools.ttLib import TTFont as FTFont
from fontTools.pens.basePen import BasePen
BASE=Path(__file__).resolve().parent
A=BASE/'assets'
W,H=landscape(A4)
G='#B28A38'; L='#105D91'; WHITE='#123252'; MUTED='#526678'; DARK='#F8FCFF'; RED='#0079B9'
for name,filename in [('Body','Lato-Regular.ttf'),('Bold','Lato-Bold.ttf'),('Heavy','Lato-Heavy.ttf')]:
    pdfmetrics.registerFont(TTFont(name, str(Path(os.getenv('TDN_LATO_DIR','/usr/share/fonts/truetype/lato'))/filename)))

def record_digest(d):
    keys=("call","n","unique","days","bands","phone","cw","digital","special","stations","ranks")
    payload={k:d[k] for k in keys}
    payload["period"]="01.04.2026 – 30.06.2026"
    return hashlib.sha256(json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")).hexdigest()

def create(d, output, *, final=False):
    c=canvas.Canvas(str(output),pagesize=(W,H)); c.setTitle('TDN Operator Award 2026 – '+d['call']+('' if final else ' – Testdiplom'))
    c.setSubject("TDN-OPERATOR:"+record_digest(d)+":"+str(d.get("date","–")))
    def rect(x,y,w,h,fill,stroke=None,r=0,sw=0.8):
        c.setFillColor(HexColor(fill)); c.setStrokeColor(HexColor(stroke or fill)); c.setLineWidth(sw)
        if r:c.roundRect(x,H-y-h,w,h,r,fill=1,stroke=bool(stroke))
        else:c.rect(x,H-y-h,w,h,fill=1,stroke=bool(stroke))
    def line(x,y,x2,y2,col=G,sw=0.7):
        c.setStrokeColor(HexColor(col));c.setLineWidth(sw);c.line(x,H-y,x2,H-y2)
    def txt(s,x,y,size=12,font='Body',color=WHITE,align='center',maxw=None):
        s=str(s)
        if maxw:
            while size>6 and pdfmetrics.stringWidth(s,font,size)>maxw:size-=.3
        c.setFont(font,size);c.setFillColor(HexColor(color)); {'center':c.drawCentredString,'left':c.drawString,'right':c.drawRightString}[align](x,H-y,s)
    def img(f,x,y,w,h):
        c.drawImage(str(A/f),x,H-y-h,w,h,mask='auto',preserveAspectRatio=True,anchor='c')
    def poly(pts,color):
        p=c.beginPath();p.moveTo(pts[0][0],H-pts[0][1]);[p.lineTo(x,H-y) for x,y in pts[1:]];p.close();c.setFillColor(HexColor(color));c.drawPath(p,fill=1,stroke=0)
    def signature(s,x,y,size=24):
        allura=os.getenv('TDN_ALLURA_FONT')
        if allura and Path(allura).exists():
            if 'Allura' not in pdfmetrics.getRegisteredFontNames():pdfmetrics.registerFont(TTFont('Allura',allura))
            txt(s,x,y,size,'Allura',L,maxw=246);return
        fontpath=Path('/usr/share/fonts/opentype/urw-base35/Z003-MediumItalic.otf')
        if not fontpath.exists():txt(s,x,y,size,'Times-Italic',L);return
        ft=FTFont(fontpath); gs=ft.getGlyphSet(); cmap=ft.getBestCmap(); scale=size/ft['head'].unitsPerEm
        names=[cmap.get(ord(a),'space') for a in s]; width=sum(gs[n].width for n in names)*scale; xp=x-width/2
        class Pen(BasePen):
            def __init__(self,gs,p,xx):super().__init__(gs);self.p=p;self.xx=xx
            def cv(self,v):return (self.xx+v[0]*scale,H-y+v[1]*scale)
            def _moveTo(self,p):self.p.moveTo(*self.cv(p))
            def _lineTo(self,p):self.p.lineTo(*self.cv(p))
            def _curveToOne(self,a,b,d):self.p.curveTo(*self.cv(a),*self.cv(b),*self.cv(d))
            def _closePath(self):self.p.close()
            def _endPath(self):pass
        c.setFillColor(HexColor(L))
        for n in names:
            p=c.beginPath();gs[n].draw(Pen(gs,p,xp));c.drawPath(p,fill=1,stroke=0);xp+=gs[n].width*scale
    # White paper, blue/gold ribbons, neutral typography (no official signet).
    rect(0,0,W,H,'#FFFFFF')
    rect(10,10,W-20,H-20,'#FFFFFF',G,0,1.3)
    def ribbon(points,color):
        q=c.beginPath();q.moveTo(*points[0]);q.curveTo(*points[1],*points[2],*points[3]);q.lineTo(*points[4]);q.curveTo(*points[5],*points[6],*points[7]);q.close();c.setFillColor(HexColor(color));c.drawPath(q,fill=1,stroke=0)
    ribbon([(11,H-130),(65,H-89),(123,H-91),(190,H-96),(190,H-100),(123,H-100),(65,H-111),(11,H-153)],'#0079B9')
    ribbon([(11,H-154),(66,H-114),(123,H-102),(190,H-101),(190,H-104),(120,H-107),(65,H-118),(11,H-160)],'#CFAC55')
    ribbon([(W-11,43),(W-36,40),(W-60,23),(W-105,11),(W-70,11),(W-42,21),(W-26,32),(W-11,32)],'#0079B9')
    ribbon([(W-11,29),(W-35,27),(W-47,17),(W-66,11),(W-45,11),(W-29,17),(W-20,20),(W-11,20)],'#B9E3F8')
    rect(33,24,139,65,'#FFFFFF',r=6);img('darc.png',42,30,121,53)
    rect(W-191,16,177,88,'#FFFFFF',r=6);img('h73.png',W-183,18,161,75)
    txt('Tag der Niedersachsen 2026',W/2,44,21,'Heavy',L,maxw=450)
    txt('B R A U N S C H W E I G',W/2,65,11,'Bold',WHITE)
    line(285,76,W-285,76)
    img('lion.png',17,170,213,128);img('skyline.png',W-233,150,216,148)
    txt('Operator Award',W/2,121,37,'Heavy',WHITE,maxw=590)
    txt('Anerkennung für den engagierten Einsatz als Funkoperator',W/2,145,11,'Bold',MUTED,maxw=590)
    rect(W/2-67,161,134,20,RED,r=3);txt('VERLIEHEN AN',W/2,175,10,'Bold','#FFFFFF')
    poly([(W/2-190,185),(W/2+190,185),(W/2+204,214),(W/2+190,243),(W/2-190,243),(W/2-204,214)],G)
    poly([(W/2-187,189),(W/2+187,189),(W/2+199,214),(W/2+187,239),(W/2-187,239),(W/2-199,214)],'#F4F9FF')
    txt(d['call'],W/2,229,42,'Heavy',WHITE,maxw=360)
    txt('Vielen Dank für die aktive Unterstützung, den zuverlässigen Funkbetrieb',W/2,263,10.5,'Body',WHITE,maxw=380)
    txt('und den wertvollen Beitrag zum Gelingen des TDN Award 2026.',W/2,277,10.5,'Body',WHITE,maxw=380)
    # Metrics
    fmt=lambda n:f'{n:,}'.replace(',','.')
    cards=[('QSOs gesamt',fmt(d['n'])),('Gegenstationen',fmt(d['unique'])),('Aktive Funktage',str(d['days'])),('Genutzte Bänder',str(d['bands'])),('Gesamtplatzierung',str(d['ranks']['n'])+'. Platz')]
    margin=31; gap=7; cw=(W-2*margin-4*gap)/5
    for i,(label,val) in enumerate(cards):
        x=margin+i*(cw+gap);rect(x,307,cw,53,'#F0F8FD',G,6);txt(val,x+cw/2,332,22,'Heavy',L,maxw=cw-12);txt(label,x+cw/2,349,9,'Bold',WHITE,maxw=cw-8)
    rect(31,370,381,42,'#F7FBFF','#C5DDEC',4);rect(421,370,W-452,42,'#F7FBFF','#C5DDEC',4)
    txt('QSOs JE BETRIEBSART',42,383,8,'Bold',G,'left')
    txt(f"Sprechfunk: {fmt(d['phone'])}   |   CW: {fmt(d['cw'])}   |   Digital: {fmt(d['digital'])}",42,400,11,'Bold',WHITE,'left',359)
    txt('VERWENDETE STATIONSRUFZEICHEN',432,383,8,'Bold',G,'left')
    txt('  ·  '.join(d['stations']),432,400,11,'Bold',WHITE,'left',W-476)
    # Rankings + dynamic badges
    txt('PLATZIERUNGEN IN EINZELKATEGORIEN',W/2,430,10.5,'Heavy',G)
    cats=[('Sprechfunk','phone'),('CW','cw'),('Digital','digital'),('DL26TDN','special'),('Gegenstationen','unique'),('Funktage','days')]
    w=(W-62)/6
    for i,(label,key) in enumerate(cats):
        xx=31+(i+.5)*w;rank=d['ranks'].get(key);txt(label,xx,447,9,'Body',MUTED,maxw=w-6);txt('–' if rank is None else f'{rank}. Platz',xx,463,13,'Heavy',L if rank==1 else WHITE)
    wins=[]
    if d['ranks']['n']<=3:wins.append((['GOLD','SILBER','BRONZE'][d['ranks']['n']-1]+' · GESAMTWERTUNG'))
    wins.extend(label.upper() for label,key in cats if d['ranks'].get(key)==1)
    if wins:
        msg='KATEGORIESIEG: '+'  ·  '.join(wins) if d['ranks']['n']>3 else 'AUSZEICHNUNGEN: '+'  ·  '.join(wins)
        medal=['#BC943C','#8B9BAA','#A97550'][d['ranks']['n']-1] if d['ranks']['n']<=3 else G
        rect(31,474,W-62,27,'#F9F1DF',medal,4)
        c.setFillColor(HexColor(medal));c.circle(48,H-487.5,9,fill=1,stroke=0)
        txt(str(d['ranks']['n']) if d['ranks']['n']<=3 else '1',48,491,10,'Heavy','#FFFFFF')
        txt(msg,W/2+9,492,11,'Heavy',WHITE,maxw=W-115)
    else:txt('Danke für deinen wertvollen Beitrag zum gemeinsamen Erfolg!',W/2,492,11,'Bold',L)
    line(31,513,W-31,513)
    signature('Chris R. Brose, DM5CB',166,542,26)
    line(40,548,292,548,'#B28A38');txt('Award-Leitung · TDN Award 2026',166,560,8.5,'Bold');txt('DARC e. V. – OV Braunschweig H73',166,573,8.5,'Body',MUTED)
    txt('AUSWERTUNGSZEITRAUM',W/2,534,8,'Bold',G);txt('01.04.2026 – 30.06.2026',W/2,550,13,'Bold');txt('Vorläufige Auswertung' if not final else 'TDN Award 2026',W/2,566,8.5,'Body',MUTED)
    txt('AUSSTELLUNGSDATUM',W-162,534,8,'Bold',G);txt(d.get('date','–'),W-162,550,13,'Bold');txt('TESTDIPLOM · NICHT FREIGEGEBEN' if not final else 'Operator Award 2026',W-162,566,8.2,'Bold',MUTED)
    c.showPage();c.save()
    doc=fitz.open(output);pix=doc[0].get_pixmap(dpi=300,alpha=False);pix.save(str(output.with_suffix('.png')));doc.close()

if __name__=='__main__':
    p=argparse.ArgumentParser(description="Generate draft or explicitly approved operator diplomas.")
    p.add_argument("input",type=Path,nargs="?",default=BASE/"operators.json")
    p.add_argument("output",type=Path,nargs="?",default=BASE/"output")
    p.add_argument("--final",action="store_true")
    p.add_argument("--issue-date",help="ISO date YYYY-MM-DD")
    p.add_argument("--approved-data",action="store_true")
    p.add_argument("--approved-assets",action="store_true")
    a=p.parse_args()
    rows=json.loads(a.input.read_text(encoding="utf-8"))
    if not isinstance(rows,list) or not rows:
        p.error("Expected a nonempty operator array")
    calls=[d["call"] for d in rows]
    if len(calls)!=len(set(calls)) or any(not re.fullmatch(r"[A-Z0-9]+",v) for v in calls):
        p.error("Invalid or duplicate operator callsign")
    if a.final:
        if not (a.approved_data and a.approved_assets and a.issue_date):
            p.error("Final mode requires --approved-data, --approved-assets and --issue-date")
        try:
            issue=date.fromisoformat(a.issue_date).strftime("%d.%m.%Y")
        except ValueError:
            p.error("Invalid issue date (use YYYY-MM-DD)")
        font=Path(os.getenv("TDN_ALLURA_FONT",""))
        if not font.is_file():
            p.error("Final mode requires TDN_ALLURA_FONT pointing to Allura-Regular.ttf")
        with FTFont(font) as ft:
            if not any(n.nameID in (1,16) and n.toUnicode().strip().lower()=="allura" for n in ft["name"].names):
                p.error("Signature font is not Allura")
        if a.output.exists() and any(a.output.iterdir()):
            p.error("Final output directory must be empty")
        rows=[{**d,"date":issue} for d in rows]
    a.output.mkdir(parents=True,exist_ok=True)
    for d in rows:
        create(d,a.output/("TDN-Operator-"+d["call"]+".pdf"),final=a.final)
