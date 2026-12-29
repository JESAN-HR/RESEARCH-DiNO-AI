"""Publish local HTML and printable guides from the same 16 Markdown chapters."""
import argparse
import html
from pathlib import Path
import shutil
import tempfile

from pypdf import PdfReader
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from research_dino_a import NAME, VERSION
from research_dino_a.model import ROOT
from research_dino_a.report import _fonts
from .branding import render
from .capture import capture

NAVY, TEAL, MINT, LIGHT, INK = "#102f47", "#076f67", "#63e2c6", "#edf6f6", "#253f52"
SELECTION = {1,2,3,7,8,10,11,12,13,14,16}
TECH = {4,5,6,7,8,9,10,11,12,13,14,15}
PICS = {3: ("selection.png","Review selection  /  checked prose and excluded headings"),
        10: ("analysis.png","Review results  /  two measured responses and excluded headings")}


def blocks(source):
    lines = iter(source.splitlines()[1:])
    for line in lines:
        if not line:
            continue
        if line.startswith("|"):
            rows = [line]
            for piece in lines:
                if not piece.startswith("|"):
                    break
                rows.append(piece)
            yield "table", [[s.strip() for s in row.strip("|").split("|")] for i,row in enumerate(rows) if i!=1]
        elif line.startswith("## "):
            yield "h2", line[3:]
        elif line.startswith(chr(96)) and line.endswith(chr(96)):
            yield "pre", line[1:-1]
        else:
            yield "p", line.replace(chr(96), "")


def offline(folder, chapters):
    page = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' data:; style-src 'unsafe-inline'">
<title>RESEARCH-DiNO-A! | Offline help</title>
<style>body{font:17px/1.62 "Segoe UI",sans-serif;color:#17364a;margin:auto;max-width:1160px;display:flex}
nav{background:#102f47;color:white;position:sticky;top:0;height:100vh;overflow:auto;width:310px;flex:none}
nav a{color:#a2f7e5;display:block;padding:6px 20px;text-decoration:none;font-size:15px}
a:focus,a:hover{text-decoration:underline}main{padding:2em;min-width:0}article{margin-bottom:80px}
h1{line-height:1.2;font-size:2em}h2{font-size:1.25em;color:#076f67}h3{margin:20px}
img{max-width:100%}figure{margin:20px 0}pre,td,th{padding:.65em;white-space:pre-wrap;overflow-wrap:anywhere}
th{background:#102f47;color:white;text-align:left}td,pre{background:#edf6f6}
@media(max-width:850px){body{display:block}nav{position:static;height:auto;width:100%}main{padding:1em}}</style>
<nav><h3>RESEARCH-DiNO-A!</h3>''']
    page.append('<h3>Offline guide / '+VERSION+'</h3>')
    for n,(title,_) in chapters.items():
        page.append(f'<a href="#c{n}">{n:02} &nbsp; {html.escape(title)}</a>')
    page.append('</nav><main>')
    for n,(title,body) in chapters.items():
        page.append(f'<article id="c{n}"><h1>{html.escape(title)}</h1>')
        for kind, value in body:
            if kind == "table":
                page.append("<table>")
                for i,row in enumerate(value):
                    tag = "th" if not i else "td"
                    page.append("<tr>"+"".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in row)+"</tr>")
                page.append("</table>")
            else:
                page.append(f"<{kind}>{html.escape(value)}</{kind}>")
        if n in PICS:
            name, caption = PICS[n]
            page.append(f'<figure><img src="{name}" alt="{caption}"><figcaption>{caption}</figcaption></figure>')
        page.append('</article>')
    page.append("</main></html>")
    (folder/"index.html").write_text("\n".join(page), encoding="utf-8")


def para(text, size, face="Dino", color=INK):
    return Paragraph(html.escape(text), ParagraphStyle("text", fontName=face, fontSize=size,
                     leading=size*1.43, textColor=HexColor(color), splitLongWords=True))


def layout(body, size):
    for kind, value in body:
        if kind == "h2":
            yield para(value, size+2, "DinoBold", TEAL), 12, 5
        elif kind == "pre":
            yield para(value, size-1, "Courier-Bold", TEAL), 1, 6
        elif kind == "table":
            rows = [[para(x,size-1, "Dino" if i else "DinoBold", INK if i else "#ffffff")
                     for x in row] for i,row in enumerate(value)]
            widths = [150, 345] if len(rows[0]) == 2 else [94, 205, 196]
            table = Table(rows, colWidths=widths)
            table.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),HexColor(NAVY)),
                                      ("ROWBACKGROUNDS",(0,1),(-1,-1),[HexColor(LIGHT),HexColor("#f7fafb")]),
                                      ("VALIGN",(0,0),(-1,-1),"TOP"),
                                      ("TOPPADDING",(0,0),(-1,-1),5),("BOTTOMPADDING",(0,0),(-1,-1),5)]))
            yield table, 2, 9
        else:
            yield para(value,size), 0, 7


def printable(out, chapters, edition):
    c = Canvas(str(out), pagesize=(595,842), pageCompression=1)
    c.setAuthor(NAME)
    c.setTitle(NAME+" / "+edition)
    assets = out.parent/"help"
    def box(x,y,w,h,color,r=0):
        c.setFillColor(HexColor(color))
        c.roundRect(x,y,w,h,r,stroke=0,fill=1)
    def text(x,y,s,sz=10,colour=NAVY,bold=False):
        c.setFillColor(HexColor(colour))
        c.setFont("DinoBold" if bold else "Dino",sz)
        c.drawString(x,y,s)
    def frame(tag, title):
        box(0,830,595,12,TEAL)
        text(50,786,NAME,11,TEAL,True)
        text(430,786,"WINDOWS   /   "+VERSION,9)
        text(50,741,tag,10,TEAL,True)
        text(50,704,title,22,NAVY,True)
        box(50,52,495,1,"#c3d6da")
        text(50,31,edition+"    /    Private development edition",8)
        text(518,31,str(c.getPageNumber()).zfill(2),9,TEAL,True)
    box(0,0,595,842,NAVY)
    box(0,0,18,842,MINT)
    c.drawImage(str(assets/"brand.png"),48,634,112,112,mask="auto")
    text(60,586,NAME,25,"#ffffff",True)
    text(60,543,"OFFLINE WRITING REVIEW    /    WINDOWS x64",12,MINT,True)
    box(60,388,70,6,"#ffbf58")
    text(60,328,edition,36,"#ffffff",True)
    text(60,278,"English prose   /   Local CPU   /   No account",13,MINT)
    text(60,116,"VERSION  "+VERSION+"    /    PRIVATE DEVELOPMENT EDITION",11,"#ffffff",True)
    text(60,82,"Experimental results cannot establish authorship.",11,"#cde6e7")
    c.showPage()
    frame("NAVIGATION","Contents")
    toc = []
    for n,(title,body) in chapters.items():
        toc.append((f"{n:02}",title))
        if n in PICS:
            toc.append(("   +", "Reader view" if n==3 else "Results view"))
        if n == 9:
            toc.append(("   +", "Local data flow"))
    for i,(label,t) in enumerate(toc):
        y = 662-30*i
        text(50,y,label,10,TEAL,True)
        text(94,y,t,11)
        text(510,y,str(i+3).zfill(2),10,TEAL,True)
        c.linkRect(t,"page"+str(i+3),(48,y-7,545,y+14),relative=0,thickness=0)
    c.showPage()
    def bookmark(title):
        key = "page"+str(c.getPageNumber())
        c.bookmarkPage(key)
        c.addOutlineEntry(title, key, 0)
    for n,(title,body) in chapters.items():
        bookmark(title)
        frame(f"CHAPTER   /   {n:02}",title)
        for size in (11,10.5,10,9.5,9,8.5):
            items = [(obj,obj.wrap(495,850)[1],pre,post) for obj,pre,post in layout(body,size)]
            if sum(h+pre+post for _,h,pre,post in items) < 619:
                break
        else:
            raise ValueError(f"Chapter {n} does not fit on the page")
        y = 683
        for obj,h,pre,post in items:
            y -= pre+h
            obj.drawOn(c,50,y)
            y -= post
        c.showPage()
        if n in PICS:
            img, caption = PICS[n]
            title = "Reader view" if n==3 else "Results view"
            bookmark(title)
            frame("WALKTHROUGH   /   SYNTHETIC DOCUMENT",title)
            c.drawImage(str(assets/img),50,331,495,342,preserveAspectRatio=True,anchor="c")
            text(50,303,caption,10,TEAL,True)
            steps = (["Check reading order on the left. The preview count includes headings.",
                      "Select a row on the right. Uncheck material you want to omit.",
                      "Analyze only after reviewing the checked passages."] if n==3 else
                     ["Use a row to locate its source. Amber shows evaluated text, not a verdict.",
                      "Compare analyzed and omitted counts. The raw response has no percentage meaning.",
                      "Use Summary only to share counts without manuscript excerpts."])
            for i,detail in enumerate(steps):
                text(50,251-55*i,f"0{i+1}",10,TEAL,True)
                obj = para(detail,10)
                h = obj.wrap(450,60)[1]
                obj.drawOn(c,85,262-55*i-h)
            c.showPage()
        if n == 9:
            bookmark("Local data flow")
            frame("ARCHITECTURE   /   PROCESS BOUNDARIES", "Local data flow")
            nodes = [("Input", "Paste, UTF-8 text or local PDF and DOCX parser"),
                     ("Preview", "Reader holds text and selections in memory"),
                     ("Worker", "Local pipe transfers the preview and span choices"),
                     ("CPU model", "Verified weights receive tokens from selected runs"),
                     ("Review", "Disjoint words, locations, omissions and raw values"),
                     ("Optional export", "New local PDF with explicit excerpt controls")]
            for j,(name,detail) in enumerate(nodes):
                y = 611-88*j
                if j:
                    box(86,y+62,3,28,TEAL)
                box(50,y,495,62,LIGHT,9)
                text(70,y+25,str(j+1).zfill(2),11,TEAL,True)
                text(114,y+36,name,12,NAVY,True)
                text(114,y+15,detail,10,INK)
            text(50,105,"No network service or calibration profile sits in this path.",10,TEAL,True)
            c.showPage()
    c.save()
    doc = PdfReader(out)
    assert len(doc.pages) == len(toc)+2
    assert all(t in doc.pages[i+2].extract_text() for i,(_,t) in enumerate(toc))
    print(edition, len(doc.pages), "pages checked", flush=True)


def build(out):
    folder = out/"help"
    folder.mkdir(exist_ok=False,parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        render(Path(tmp))
        shutil.copy2(Path(tmp)/"brand.png",folder)
    capture(folder)
    chapters = {}
    for p in sorted((ROOT/"docs").glob("[0-9][0-9]-*.md")):
        data = p.read_text("utf-8")
        chapters[int(p.name[:2])] = (data.splitlines()[0][2:], list(blocks(data)))
        shutil.copy2(p,folder)
    assert list(chapters) == list(range(1,17))
    offline(folder,chapters)
    _fonts()
    for edition, keys in [("Complete Guide", chapters),("User Manual",SELECTION),("Developer Guide",TECH)]:
        path = out / ("RESEARCH-DiNO-A-"+edition.replace(" ","-")+".pdf")
        printable(path,{n:c for n,c in chapters.items() if n in keys},edition)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,required=True)
    build(parser.parse_args().out)
