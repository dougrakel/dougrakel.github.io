document.getElementById("year").textContent = new Date().getFullYear();

const chips = document.querySelectorAll(".chip");
const lessons = document.querySelectorAll("#lesson-grid .card");
chips.forEach((chip) => {
  chip.addEventListener("click", () => {
    chips.forEach((c) => { c.classList.remove("active"); c.setAttribute("aria-pressed", "false"); });
    chip.classList.add("active");
    chip.setAttribute("aria-pressed", "true");
    const f = chip.dataset.filter;
    lessons.forEach((card) => {
      card.classList.toggle("hidden", f !== "all" && !card.dataset.type.split(" ").includes(f));
    });
    const n = document.querySelectorAll("#lesson-grid .card:not(.hidden)").length;
    document.getElementById("filter-status").textContent = n + (n === 1 ? " lesson shown" : " lessons shown");
  });
});

// Section tabs: Lessons, Training, Projects, Data, About. Without JS all sections stay visible.
const tabsBar = document.querySelector(".tabs-bar");
if (tabsBar) {
  const tabs = [...tabsBar.querySelectorAll('[role="tab"]')];
  const panels = tabs.map((t) => document.getElementById(t.getAttribute("aria-controls")));
  tabsBar.hidden = false;
  document.body.classList.add("has-tabs");
  panels.forEach((p, i) => {
    p.setAttribute("role", "tabpanel");
    p.setAttribute("aria-labelledby", tabs[i].id);
  });

  const select = (i, focus) => {
    tabs.forEach((t, j) => {
      const on = i === j;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      panels[j].hidden = !on;
    });
    if (focus) tabs[i].focus();
  };

  const fromHash = () => {
    const i = panels.findIndex((p) => "#" + p.id === location.hash);
    return i;
  };

  tabs.forEach((t, i) => {
    t.addEventListener("click", () => {
      select(i);
      history.replaceState(null, "", "#" + panels[i].id);
    });
    t.addEventListener("keydown", (e) => {
      let n = null;
      if (e.key === "ArrowRight") n = (i + 1) % tabs.length;
      else if (e.key === "ArrowLeft") n = (i - 1 + tabs.length) % tabs.length;
      else if (e.key === "Home") n = 0;
      else if (e.key === "End") n = tabs.length - 1;
      if (n === null) return;
      e.preventDefault();
      select(n, true);
      history.replaceState(null, "", "#" + panels[n].id);
    });
  });

  // Links to #lessons, #training, #projects, #data, or #about open that tab and scroll to the tabs.
  document.querySelectorAll('a[href^="#"]').forEach((a) => {
    const i = panels.findIndex((p) => a.getAttribute("href") === "#" + p.id);
    if (i < 0) return;
    a.addEventListener("click", (e) => {
      e.preventDefault();
      select(i);
      history.pushState(null, "", "#" + panels[i].id);
      tabsBar.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  const start = fromHash();
  select(start < 0 ? 0 : start);
  if (start >= 0) tabsBar.scrollIntoView({ block: "start" });
  window.addEventListener("hashchange", () => {
    const i = fromHash();
    if (i >= 0) { select(i); tabsBar.scrollIntoView({ block: "start" }); }
  });
  window.addEventListener("popstate", () => { const i = fromHash(); select(i < 0 ? 0 : i); });
}
