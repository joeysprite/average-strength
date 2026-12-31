document.documentElement.classList.add("js");

// Rink: show a team's record on hover or focus
const readout = document.querySelector(".readout");
document.querySelectorAll(".team").forEach(team => {
  for (const type of ["pointerenter", "focus"]) team.addEventListener(type, () => { readout.textContent = team.dataset.note; });
});

// Games: show one day at a time
const days = [...document.querySelectorAll(".day")];
if (days.length) {
  const tabs = [...document.querySelectorAll(".days a")];
  const show = () => {
    const today = tabs.find(tab => tab.hasAttribute("aria-current")) || tabs[0];
    const tab = tabs.find(t => t.hash === location.hash) || today;
    tabs.forEach(t => t.classList.toggle("on", t === tab));
    days.forEach(day => day.classList.toggle("on", "#" + day.id === tab.hash));
    const strip = tab.parentElement;
    strip.scrollLeft = tab.offsetLeft - strip.offsetLeft - (strip.clientWidth - tab.offsetWidth) / 2;
  };
  tabs.forEach(tab => tab.addEventListener("click", event => {
    event.preventDefault();
    history.replaceState(null, "", tab.hash);
    show();
  }));
  addEventListener("hashchange", show);
  show();
}

// Teams: filter by conference, sort by column
const table = document.querySelector(".teams");
if (table) {
  const body = table.tBodies[0];
  document.querySelectorAll(".filter button").forEach((button, _, all) => button.addEventListener("click", () => {
    all.forEach(b => b.setAttribute("aria-pressed", b === button));
    [...body.rows].forEach(row => { row.hidden = Boolean(button.dataset.conf) && row.dataset.conf !== button.dataset.conf; });
  }));
  table.querySelectorAll("thead button").forEach(button => button.addEventListener("click", () => {
    const th = button.parentElement, col = +button.dataset.col, now = th.getAttribute("aria-sort");
    const up = now ? now === "descending" : button.dataset.up === "1";
    table.querySelectorAll("[aria-sort]").forEach(el => el.removeAttribute("aria-sort"));
    th.setAttribute("aria-sort", up ? "ascending" : "descending");
    const value = row => row.cells[col].dataset.v;
    body.append(...[...body.rows].sort((a, b) => (up ? 1 : -1) * (col === 1 ? value(a).localeCompare(value(b)) : value(a) - value(b))));
  }));
}
