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
  });
});
