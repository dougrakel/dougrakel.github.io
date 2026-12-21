// Expandable sections with a side rail (present levels and behavior plan pages)
const all = document.querySelectorAll(".acc details"), btn = document.getElementById("toggle-all");
const sync = () => { btn.textContent = [...all].every((d) => d.open) ? "Collapse All" : "Expand All"; };
btn.addEventListener("click", () => { const open = btn.textContent === "Expand All"; all.forEach((d) => (d.open = open)); sync(); });
all.forEach((d) => d.addEventListener("toggle", sync));
// Print every section, then restore what was open
let wasOpen = null;
window.addEventListener("beforeprint", () => { wasOpen = [...all].map((d) => d.open); all.forEach((d) => (d.open = true)); });
window.addEventListener("afterprint", () => { if (wasOpen) all.forEach((d, i) => (d.open = wasOpen[i])); wasOpen = null; sync(); });
const rail = document.querySelectorAll(".pl-rail a");
rail.forEach((a) => a.addEventListener("click", (e) => {
  const d = document.querySelector(a.getAttribute("href"));
  if (!d) return;
  e.preventDefault();
  d.open = true;
  d.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
  history.replaceState(null, "", a.getAttribute("href"));
  d.querySelector("summary").focus({ preventScroll: true });
}));
const mark = (id) => rail.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + id));
const io = new IntersectionObserver((es) => es.forEach((en) => { if (en.isIntersecting) mark(en.target.id); }), { rootMargin: "-90px 0px -60% 0px" });
all.forEach((d) => io.observe(d));
if (location.hash) { const d = document.querySelector(location.hash); if (d && d.tagName === "DETAILS") d.open = true; }
