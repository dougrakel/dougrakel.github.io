"""Builds the four lesson pages from the unpacked lesson folders.
Usage: python3 build_lessons.py <unpacked lessons dir> <site dir>"""
import os, re, shutil, subprocess, sys, html
from urllib.parse import quote
try:
    import pypdf
except ImportError:
    pypdf = None

SRC, SITE = sys.argv[1], sys.argv[2]
SMALL = {"a","an","and","as","at","but","by","for","in","nor","of","on","or","the","to","up","with","vs"}

def _cap(w):
    if w.startswith("(") and len(w)>1: return "("+_cap(w[1:])
    return w[0].upper()+w[1:] if w and w[0].isalpha() and not any(c.isupper() for c in w[1:]) else w
def tc(s):
    out=[]
    for i,w in enumerate(s.split(" ")):
        if not w: continue
        after_colon = bool(out) and out[-1].endswith(":")
        out.append(w.lower() if i>0 and not after_colon and w.lower() in SMALL else "-".join(_cap(x) for x in w.split("-")))
    return " ".join(out)
def e(s): return html.escape(s, quote=True)
def nice(fn): return re.sub(r"^\d+\s+","",os.path.splitext(fn)[0])
def kind(fn): return ("Slides","Download") if fn.lower().endswith(".pptx") else ("PDF","Open")
def thumb(pdf, out, width=480, page=1):
    subprocess.run(["pdftoppm","-f",str(page),"-l",str(page),"-png","-scale-to-x",str(width),"-scale-to-y","-1","-singlefile",pdf,out[:-4]],check=True)
def copy_pdf(src, dst, title):
    if pypdf and src.lower().endswith(".pdf"):
        try:
            r=pypdf.PdfReader(src); w=pypdf.PdfWriter(clone_from=r); w.add_metadata({"/Title":title,"/Author":"Doug Rakel"})
            with open(dst,"wb") as f: w.write(f)
            return
        except Exception: pass
    shutil.copy2(src,dst)

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Doug Rakel</title>
  <meta name="description" content="{desc}">
  <meta property="og:type" content="website">
  <meta property="og:title" content="{title} | Doug Rakel">
  <meta property="og:description" content="{desc}">
  <meta property="og:image" content="https://dougrakel.github.io/assets/img/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:url" content="https://dougrakel.github.io/lessons/{slug}/">
  <link rel="canonical" href="https://dougrakel.github.io/lessons/{slug}/">
  <link rel="icon" href="../../assets/img/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../assets/css/style.css">
</head>
<body>
  <a class="skip-link" href="#main">Skip to Main Content</a>
  <header class="site-header">
    <nav class="nav container" aria-label="Site">
      <a class="brand" href="../../"><img src="../../assets/img/logo-dr.svg" alt="" width="34" height="34">Doug Rakel</a>
      <div class="nav-links">
        <a href="../../#lessons">Lessons</a>
        <a href="../../#projects">Projects</a>
        <a href="../../#about">About</a>
        <a class="btn btn-small" href="../../#contact">Get in Touch</a>
      </div>
    </nav>
  </header>
  <main id="main">
    <section class="lesson-hero container">
      <a class="back-link" href="../../#lessons">← Back to Lessons</a>
      <div class="badges">{badges}</div>
      <h1>{title}</h1>
      <ul class="facts">{facts}</ul>{credit}
    </section>
    <section class="container lesson-section">
      <h2>{preview_title}</h2>
      <div class="preview-grid">{previews}</div>
    </section>
{sections}
  </main>
  <footer class="site-footer"><div class="container">© <span id="year">2026</span> Doug Rakel</div></footer>
  <script>document.getElementById("year").textContent = new Date().getFullYear();</script>
</body>
</html>
"""

def file_row(href, label):
    k,act=kind(href)
    extra=' download' if k=="Slides" else ' target="_blank" rel="noopener"'
    return f'<li class="file-row"><span class="file-type file-{k.lower()}">{k}</span><span class="file-name">{e(label)}</span><a class="btn btn-small btn-outline" href="{e(href)}"{extra} aria-label="{act} {e(label)}">{act}</a></li>'

def build(slug, cfg):
    out=os.path.join(SITE,"lessons",slug)
    if os.path.exists(out): shutil.rmtree(out)
    os.makedirs(os.path.join(out,"img"))
    src=os.path.join(SRC,cfg["src"])
    for root,_,files in os.walk(src):
        for f in files:
            if f.lower().endswith((".pdf",".pptx")):
                rel=os.path.relpath(os.path.join(root,f),src)
                dst=os.path.join(out,"files",rel); os.makedirs(os.path.dirname(dst),exist_ok=True)
                copy_pdf(os.path.join(root,f),dst,cfg.get("label",nice)(f))
    href=lambda rel: "files/"+quote(rel)
    prev=[]
    for i,pv in enumerate(cfg["previews"]):
        rel,cap=pv[0],pv[1]; page=pv[2] if len(pv)>2 else 1
        img=f"img/preview-{i+1}.png"; thumb(os.path.join(src,rel), os.path.join(out,img), page=page)
        link=href(rel)+(f"#page={page}" if page>1 else "")
        prev.append(f'<a class="preview" href="{e(link)}" target="_blank" rel="noopener"><img src="{img}" alt="" loading="lazy"><span>{e(cap)}</span></a>')
    secs=[]
    for sec in cfg["sections"](src):
        if "html" in sec: secs.append(sec["html"]); continue
        body=""
        if sec.get("sub"): body+=f'<p class="section-sub">{e(sec["sub"])}</p>'
        if "grid" in sec:
            cols,rows=sec["grid"]
            body+='<div class="level-table-wrap"><table class="level-table"><thead><tr><td></td>'+"".join(f'<th scope="col">{e(c)}</th>' for c in cols)+"</tr></thead><tbody>"
            for rlabel,cells in rows:
                body+=f'<tr><th scope="row">{e(rlabel)}</th>'+"".join(f'<td><a class="btn btn-small btn-outline" href="{e(href(c))}" target="_blank" rel="noopener" aria-label="Open {e(rlabel)}, {e(cols[ci])}">Open</a></td>' if c else "<td></td>" for ci,c in enumerate(cells))+"</tr>"
            body+="</tbody></table></div>"
        for gname,items in sec.get("groups",[]):
            if not items: continue
            if gname: body+=f"<h3>{e(gname)}</h3>"
            body+='<ul class="file-list">'+"".join(file_row(href(r),lab) for r,lab in items)+"</ul>"
        secs.append(f'    <section class="container lesson-section"><h2>{e(sec["title"])}</h2>{body}</section>')
    credit=f'\n      <p class="credit">{cfg["credit"]}</p>' if cfg.get("credit") else ""
    page=PAGE.format(slug=slug, title=e(cfg["title"]), desc=e(cfg["desc"]), credit=credit, preview_title=e(cfg.get("preview_title","Preview")),
        badges="".join(f'<span class="badge">{e(b)}</span>' for b in cfg["badges"]),
        facts="".join(f"<li>{e(f)}</li>" for f in cfg["facts"]),
        previews="".join(prev), sections="\n".join(secs))
    open(os.path.join(out,"index.html"),"w").write(page)

def ls(d): return sorted(os.listdir(d))

# ---------- Amendments ----------
def amend_sections(src):
    root="Amendments Unit Sample"
    fs=[f for f in ls(os.path.join(src,root)) if f.endswith(".pdf")]
    pick=lambda pat:[(f"{root}/{f}",nice(f)) for f in fs if pat in f]
    return [{"title":"Materials","groups":[("Unit Overview",pick("Overview")),("Lesson 4: When Should Someone Be Allowed to Search Your Things?",pick("Lesson 4")),("Lesson 8: What Has to Change for Freedom to Be Real?",pick("Lesson 8"))]}]

# ---------- Early literacy & numeracy ----------
def lowela_sections(src):
    root="Worksheet portfolio sample"
    ela=os.path.join(src,root,"ELA")
    groups=[(tc(re.sub(r"^\d+\s+","",d)),[(f"{root}/ELA/{d}/{f}",nice(f)) for f in ls(os.path.join(ela,d))]) for d in ls(ela)]
    math=[(f"{root}/Math/{f}",nice(f)) for f in ls(os.path.join(src,root,"Math"))]
    return [{"title":"Reading & Writing","groups":groups},{"title":"Math","sub":"One file per Common Core domain. Each page type appears twice: an early version, then a harder one.","groups":[("",math)]}]

# ---------- ELA resource class ----------
R="Portfolio Sample - ELA Resource Class"
LEVEL_NAME={"0":"Level 0 (Decodable)","1":"Level 1","4":"Level 4","6":"Level 6"}
def res_label(f):
    n=nice(f)
    if f.endswith(".pptx"):
        return {"Lesson 36a - Short i and Minecraft":"Lesson Slides: Short i and Minecraft",
                "Lesson 71 - tch and dge and Stunt Performer":"Lesson Slides: tch, dge, and Stunt Performer",
                "Paired reading - Huge Storms From the Sea + Small Storms With Big Power":"Lesson Slides: Huge Storms from the Sea and Small Storms with Big Power",
                "Morphology M10 and Snowy Owls Hunters of the Far North":"Lesson Slides: Morphology M10 and Snowy Owls, Hunters of the Far North"}.get(n,"Lesson Slides: "+n)
    m=re.search(r"Fluency Practice - Level (\d)",n)
    if m: return "Fluency Practice: "+LEVEL_NAME[m[1]]
    m=re.match(r"Q\d W\d\d D\d \w+ Level (\d)( Packet)?$",n)
    if m: return "Student Packet: "+LEVEL_NAME[m[1]]
    if n.endswith("Class Set"): return "Class Set: All Levels in One Print File"
    n=re.sub(r"^Q\d W\d\d (D\d \w+ )?","",n)
    n=re.sub(r"^Research - (Project 2 - )?","",n)
    n=n.replace("(generic)","").replace("blank for modelling","Blank for Modeling").replace(" - ",": ").strip()
    n=re.sub(r"\(Level (\d)( starters)?\)",lambda m:f"(Level {m[1]}{' Starters' if m[2] else ''})",n)
    n={"Writing plan for this week (teacher)":"Weekly Writing Plan (Teacher)","Writing and reading plan for Quarter 3 (teacher)":"Quarter 3 Reading and Writing Plan (Teacher)",
       "Answer Key (teacher)":"Answer Key (Teacher)","How Santa's Sleigh Works":"Passage: How Santa's Sleigh Works"}.get(n,n)
    return tc(n)
def res_heading(d):
    d=re.sub(r"^\d+\s+","",d)
    m=re.match(r"Quarter (\d) - Week (\d+) (\w+) \((.*)\)",d)
    if m: return f"Quarter {m[1]}, Week {m[2]}: {m[3]}", m[4][0].upper()+m[4][1:]
    m=re.match(r"Stand-alone passage - (.*)",d)
    if m: return "Stand-Alone Passage", "A 6th grade nonfiction holiday article with questions and a cloze passage"
    return tc(d), ""
# The World Cup lesson is a hand-kept page in lessons/world-cup-reading/, so it is linked rather than built.
INTERACTIVE='''    <section class="container lesson-section"><h2>Interactive Reading</h2><p class="section-sub">An online lesson about the 2026 World Cup final at three reading levels.</p><ul class="file-list"><li class="file-row"><span class="file-type file-web">Web</span><span class="file-name">The Header That Won It All</span><a class="btn btn-small btn-outline" href="../world-cup-reading/" aria-label="Open The Header That Won It All">Open</a></li></ul></section>'''
def res_sections(src):
    q1="1 Quarter 1 - Week 3 Monday (short i, simile, main idea)"
    start=[(f"{R}/{q1}/Q1 W03 D1 Mon Level {l}.pdf",res_label(f"Q1 W03 D1 Mon Level {l}.pdf")) for l in "046"]+[(f"{R}/{q1}/Q1 W03 D1 Mon Teacher Guide.pdf","Teacher Guide")]
    secs=[{"title":"Start Here","sub":"One full day at all three levels. The passage on page 4 shows how each level differs.","groups":[("",start)]},{"html":INTERACTIVE}]
    for d in ls(os.path.join(src,R)):
        p=os.path.join(src,R,d)
        if not os.path.isdir(p): continue
        title,sub=res_heading(d)
        files=[f for f in ls(p) if f.lower().endswith((".pdf",".pptx"))]
        rel=lambda f:f"{R}/{d}/{f}"
        if title=="Stand-Alone Passage":
            secs.append({"title":title,"sub":sub,"groups":[("",[(rel(f),res_label(f)) for f in files])]}); continue
        def cat(f):
            if f.endswith(".pptx"): return "Slides"
            if (re.search(r"Level \d", f) and "Research" not in f) or "Class Set" in f: return "Student Packets"
            if re.search(r"Teacher|Answer|plan|Key",f,re.I): return "Teacher Materials"
            return "Supports"
        order=["Student Packets","Supports","Slides","Teacher Materials"]
        g={k:[] for k in order}
        for f in files: g[cat(f)].append((rel(f),res_label(f)))
        for k in g: g[k].sort(key=lambda x:("Class Set" in x[1], x[1]))
        groups=[(k,g[k]) for k in order]
        flu=os.path.join(p,"Fluency (for the timer)")
        if os.path.isdir(flu):
            groups.append(("Fluency",sorted([(f"{R}/{d}/Fluency (for the timer)/{f}",res_label(f)) for f in ls(flu) if f.endswith(".pdf")],key=lambda x:x[1])))
        secs.append({"title":title,"sub":sub,"groups":groups})
    return secs

# ---------- Unit 7.3 ----------
U="Portfolio Sample - Unit 7.3 Lesson 3"
# Body Systems Work Together is also a hand-kept page, in lessons/body-systems-work-together/.
BODY_SYSTEMS='''    <section class="container lesson-section"><h2>Interactive Lesson</h2><p class="section-sub">An online lesson from the start of the same unit at four reading levels.</p><ul class="file-list"><li class="file-row"><span class="file-type file-web">Web</span><span class="file-name">Body Systems Work Together</span><a class="btn btn-small btn-outline" href="../body-systems-work-together/" aria-label="Open Body Systems Work Together">Open</a></li></ul></section>'''
def unit_sections(src):
    secs=[{"title":"Start Here","groups":[("",[(f"{U}/Showcase - One Day at Four Reading Levels.pdf","Showcase: One Day at Four Reading Levels")])]},{"html":BODY_SYSTEMS}]
    levels=["Level 1","Level 3","Level 5","Level 7"]
    for d in ls(os.path.join(src,U)):
        p=os.path.join(src,U,d)
        if not os.path.isdir(p): continue
        files=ls(p)
        sets=sorted({re.match(r"(Set [ABC] - .*?) - Level",f)[1] for f in files if f.startswith("Set")})
        rows=[(tc(s.replace(" - ",": ",1)),[next((f"{U}/{d}/{f}" for f in files if f.startswith(s) and f" {lv}." in f),None) for lv in levels]) for s in sets]
        rows.append(("Full Packet (Sets A, B, C)",[next((f"{U}/{d}/{f}" for f in files if f.startswith("Packet") and f"- {lv} -" in f),None) for lv in levels]))
        secs.append({"title":tc(d.replace("L03 ","").replace(" - ",": ")),"grid":(levels,rows)})
    return secs

CFG={
 "amendments-unit":{"src":"amend","title":"Amendments to the U.S. Constitution","badges":["Social Studies","Grade 8"],
   "desc":"A problem-based 8th grade civics unit with every reading written at four levels.",
   "facts":["Problem-based civics unit, 12 lessons","Every reading written at four levels (about grades 1, 3, 6, and 8) with the same facts and questions","Built-in supports for students with IEPs and English learners","Sample: 2 of the 12 lessons"],
   "previews":[("Amendments Unit Sample/1 Unit Overview.pdf","Unit Overview"),("Amendments Unit Sample/2 Lesson 4 Plan and Handout.pdf","Lesson 4 Plan"),("Amendments Unit Sample/3 Lesson 4 Readings at Four Levels.pdf","Lesson 4 Readings"),("Amendments Unit Sample/5 Lesson 8 Readings at Four Levels.pdf","Lesson 8 Readings")],
   "sections":amend_sections},
 "early-literacy-numeracy":{"src":"lowela","title":"Early Literacy & Numeracy Worksheets","badges":["ELA","Math","Individualized"],
   "desc":"Independent reading, writing, and math worksheets for middle school students working at an early kindergarten level.",
   "facts":["Written for middle school students working at an early kindergarten level","Built for independent work: little reading, worked examples, plain black and white","Sample: 103 pages from a set of about 950"],
   "previews":[("Worksheet portfolio sample/ELA/1 Three-letter word families (CVC)/-at and -an.pdf","Word Families: -at and -an"),("Worksheet portfolio sample/ELA/3 Words that start with two consonants (CCVC)/fl- and cl-.pdf","Blends: fl- and cl-"),("Worksheet portfolio sample/Math/2 Operations and Algebraic Thinking.pdf","Operations & Algebraic Thinking"),("Worksheet portfolio sample/Math/4 Measurement and Data.pdf","Measurement & Data")],
   "sections":lowela_sections},
 "ela-resource-class":{"src":"resource","title":"ELA Resource Class","badges":["ELA","Middle School","Special Education"],"label":res_label,
   "desc":"Middle school special education ELA lessons, each built at three reading levels.",
   "facts":["One complete lesson from each quarter of a 181-day curriculum, plus a stand-alone passage","Every lesson built at three reading levels: Level 0 (decodable), Level 4, and Level 6","Each lesson includes student packets, a class set, slides, answer keys, a teacher guide, and a script"],
   "credit":'Word work follows the lesson sequence of <a href="https://ufli.education.ufl.edu/foundations/" target="_blank" rel="noopener">UFLI Foundations</a>.',
   "preview_title":"One Passage, Three Levels",
   "previews":[(f"{R}/1 Quarter 1 - Week 3 Monday (short i, simile, main idea)/Q1 W03 D1 Mon Level {l}.pdf",LEVEL_NAME[l],4) for l in "046"]+[(f"{R}/4 Quarter 4 - Week 5 Thursday (research project 2, orcas)/Research - Paragraph Outline - Stacked Boxes.pdf","Research Outline")],
   "sections":res_sections},
 "science-unit-7-3":{"src":"unit73","title":"Leveled Readings for OpenSciEd Unit 7.3","badges":["Science","Middle School"],
   "desc":"Three days of middle school science readings, each written at four reading levels.",
   "facts":["Three days of a science lesson: a dialysis tubing model, indicators, and absorption","Each day has three reading sets, each written at four levels (1, 3, 5, and 7)","Every level shares the same content and questions"],
   "credit":'Written to accompany <a href="https://openscied.org/" target="_blank" rel="noopener">OpenSciEd</a> Unit 7.3. Molecule image from OpenSciEd, used under <a href="https://creativecommons.org/licenses/by/4.0/" target="_blank" rel="noopener">CC BY 4.0</a>.',
   "previews":[(f"{U}/L03 Day 2 - Indicators/Set A - Indicators - Level {l}.pdf",f"Level {l}") for l in "1357"],
   "sections":unit_sections},
}
# old slug for the science page is kept as a redirect
for slug,cfg in CFG.items():
    build(slug,cfg); print("built",slug)
