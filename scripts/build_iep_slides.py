"""Build lessons/iep-meeting-slides/index.html from the IEP meeting deck.

Usage: python3 -I build_iep_slides.py <deck.pptx> <site root>
Slide images (img/slide-NN.jpg, img/thumb-NN.jpg) are rendered separately
with LibreOffice and pdftoppm.
"""
import html
import json
import sys
from pathlib import Path

from pptx import Presentation


def english(text):
    # Bilingual text boxes alternate English and Spanish lines, or put both on one line.
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    if len(lines) == 1:
        return lines[0].split("  ·  ")[0].strip()
    return "; ".join(lines[0::2])


def slide_info(slide):
    lines = []
    for sh in slide.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t and not t.isupper() and not t.isdigit():
                lines.append(english(t))
        elif sh.has_table:
            for r in list(sh.table.rows)[1:]:
                cells = [c.text.split("·")[0].strip() for c in r.cells]
                lines.append(": ".join([cells[0], ", ".join(cells[1:])]))
    return lines[0], lines[1:]


def main(deck, root):
    prs = Presentation(deck)
    slides = []
    for i, s in enumerate(prs.slides, 1):
        title, rest = slide_info(s)
        alt = title + (". " + "; ".join(rest) if rest else "")
        slides.append({"n": i, "title": title, "alt": alt})

    thumbs = "\n".join(
        f'          <li><button type="button" class="thumb" data-i="{s["n"] - 1}" aria-label="Slide {s["n"]}: {html.escape(s["title"])}">'
        f'<img src="img/thumb-{s["n"]:02d}.jpg" alt="" loading="lazy" width="160" height="90"><span>{s["n"]}</span></button></li>'
        for s in slides
    )
    data = json.dumps([{"t": s["title"], "a": s["alt"]} for s in slides], ensure_ascii=False)
    first = slides[0]
    page = PAGE.replace("{{THUMBS}}", thumbs).replace("{{DATA}}", data).replace(
        "{{FIRST_ALT}}", html.escape(first["alt"])
    ).replace("{{COUNT}}", str(len(slides))).replace("{{FIRST_TITLE}}", html.escape(first["title"]))
    out = Path(root) / "lessons/iep-meeting-slides/index.html"
    out.write_text(page, encoding="utf-8")
    print("wrote", out, len(slides), "slides")


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>IEP Meeting Presentation | Doug Rakel</title>
  <meta name="description" content="A bilingual English and Spanish annual IEP meeting presentation for a fictional 7th grade student.">
  <meta property="og:type" content="website">
  <meta property="og:title" content="IEP Meeting Presentation | Doug Rakel">
  <meta property="og:description" content="A bilingual English and Spanish annual IEP meeting presentation for a fictional 7th grade student.">
  <meta property="og:image" content="https://dougrakel.github.io/assets/img/og-image.png">
  <meta name="twitter:card" content="summary_large_image">
  <meta property="og:url" content="https://dougrakel.github.io/lessons/iep-meeting-slides/">
  <link rel="canonical" href="https://dougrakel.github.io/lessons/iep-meeting-slides/">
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
      <div class="badges"><span class="badge">IEP Meeting</span><span class="badge">English &amp; Spanish</span><span class="badge">Special Education</span></div>
      <h1>IEP Meeting Presentation</h1>
      <ul class="facts">
        <li>{{COUNT}} slides for an annual IEP meeting, with every slide in English and Spanish</li>
        <li>Sample only: the student and all data are invented</li>
      </ul>
      <div class="hero-actions pl-actions">
        <a class="btn" href="files/IEP%20Meeting%20Presentation%20-%20Sample%20Student.pptx" download>Download PowerPoint</a>
        <a class="btn btn-outline" href="../present-levels/">View Present Levels</a>
      </div>
    </section>

    <section class="container lesson-section deck-section" aria-label="Slides">
      <div class="deck" id="deck">
        <div class="deck-stage">
          <img id="deck-img" src="img/slide-01.jpg" alt="{{FIRST_ALT}}" width="1600" height="900">
          <button type="button" class="deck-hit prev" id="hit-prev" aria-label="Previous slide" tabindex="-1"></button>
          <button type="button" class="deck-hit next" id="hit-next" aria-label="Next slide" tabindex="-1"></button>
        </div>
        <div class="deck-bar">
          <button type="button" class="btn btn-small btn-outline" id="prev" aria-label="Previous slide">←<span class="lbl"> Previous</span></button>
          <p class="deck-count" aria-live="polite"><strong id="deck-title">{{FIRST_TITLE}}</strong><span id="deck-num">Slide 1 of {{COUNT}}</span></p>
          <button type="button" class="btn btn-small" id="next" aria-label="Next slide"><span class="lbl">Next </span>→</button>
        </div>
      </div>
      <div class="deck-tools">
        <button type="button" class="chip" id="fullscreen">Full Screen</button>
      </div>
      <ol class="thumbs" id="thumbs">
{{THUMBS}}
      </ol>
    </section>
  </main>
  <noscript><p class="noscript-note">The slide viewer needs JavaScript. The PowerPoint file above has every slide.</p></noscript>
  <footer class="site-footer"><div class="container">© <span id="year">2026</span> Doug Rakel</div></footer>
  <script>
    document.getElementById("year").textContent = new Date().getFullYear();
    const S = {{DATA}};
    const pad = (n) => String(n).padStart(2, "0");
    const img = document.getElementById("deck-img"), title = document.getElementById("deck-title"), num = document.getElementById("deck-num");
    const prev = document.getElementById("prev"), next = document.getElementById("next");
    const thumbs = [...document.querySelectorAll(".thumb")];
    let i = 0;
    function show(n, push) {
      i = Math.max(0, Math.min(S.length - 1, n));
      img.src = "img/slide-" + pad(i + 1) + ".jpg";
      img.alt = S[i].a;
      title.textContent = S[i].t;
      num.textContent = "Slide " + (i + 1) + " of " + S.length;
      const had = document.activeElement;
      prev.disabled = i === 0; next.disabled = i === S.length - 1;
      if (had === prev && prev.disabled) next.focus();
      if (had === next && next.disabled) prev.focus();
      thumbs.forEach((t, k) => { t.classList.toggle("active", k === i); t.setAttribute("aria-current", k === i ? "true" : "false"); });
      const strip = thumbs[i].closest(".thumbs"), li = thumbs[i].parentElement;
      if (li.offsetLeft < strip.scrollLeft || li.offsetLeft + li.offsetWidth > strip.scrollLeft + strip.clientWidth) strip.scrollLeft = li.offsetLeft - 8;
      if (push !== false) history.replaceState(null, "", "#slide-" + (i + 1));
      [i - 1, i + 1].forEach((k) => { if (k >= 0 && k < S.length) new Image().src = "img/slide-" + pad(k + 1) + ".jpg"; });
    }
    prev.onclick = () => show(i - 1); next.onclick = () => show(i + 1);
    document.getElementById("hit-prev").onclick = () => show(i - 1);
    document.getElementById("hit-next").onclick = () => show(i + 1);
    thumbs.forEach((t) => (t.onclick = () => show(+t.dataset.i)));
    document.addEventListener("keydown", (e) => {
      if (e.altKey || e.ctrlKey || e.metaKey || e.target.closest("input, textarea, select")) return;
      if (e.key === "ArrowRight") { show(i + 1); e.preventDefault(); }
      if (e.key === "ArrowLeft") { show(i - 1); e.preventDefault(); }
    });
    window.addEventListener("hashchange", () => {
      const h = location.hash.match(/^#slide-(\\d+)$/);
      if (h) show(+h[1] - 1, false);
    });
    let x0 = null;
    img.parentElement.addEventListener("touchstart", (e) => (x0 = e.touches[0].clientX), { passive: true });
    img.parentElement.addEventListener("touchend", (e) => {
      if (x0 === null) return;
      const dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 40) show(i + (dx < 0 ? 1 : -1));
    });
    const deck = document.getElementById("deck"), fs = document.getElementById("fullscreen");
    if (!deck.requestFullscreen) fs.hidden = true;
    fs.onclick = () => (document.fullscreenElement ? document.exitFullscreen() : deck.requestFullscreen());
    document.addEventListener("fullscreenchange", () => (fs.textContent = document.fullscreenElement ? "Exit Full Screen" : "Full Screen"));
    const m = location.hash.match(/^#slide-(\\d+)$/);
    show(m ? +m[1] - 1 : 0, !!m);
  </script>
</body>
</html>
"""

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
