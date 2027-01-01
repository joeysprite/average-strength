document.documentElement.classList.add("js");

// Rink: show a team's numbers for the chosen view. Clicking keeps the team selected.
const readout = document.querySelector(".readout"), teams = [...document.querySelectorAll(".team")];
let picked = null;
const describe = abbr => {
  const team = teams.find(t => t.dataset.team === abbr && !t.closest("[hidden]"));
  if (team) readout.textContent = team.getAttribute("aria-label");
};
const pick = abbr => {
  picked = abbr;
  teams.forEach(t => t.classList.toggle("picked", t.dataset.team === abbr));
  describe(abbr);
};
teams.forEach(team => {
  team.addEventListener("pointerenter", () => describe(team.dataset.team));
  team.addEventListener("pointerleave", () => { if (picked) describe(picked); });
  team.addEventListener("focus", () => describe(team.dataset.team));
  team.addEventListener("click", event => { event.preventDefault(); pick(team.dataset.team); });
});

// Articles: filter by theme, and hide seasons with nothing left
document.querySelectorAll("button[data-theme]").forEach((button, _, all) => button.addEventListener("click", () => {
  all.forEach(b => b.setAttribute("aria-pressed", b === button));
  document.querySelectorAll(".season li").forEach(li => { li.hidden = Boolean(button.dataset.theme) && li.dataset.theme !== button.dataset.theme; });
  document.querySelectorAll(".season").forEach(s => { s.hidden = !s.querySelector("li:not([hidden])"); });
}));

// Switches: show only the chosen view, such as 5-on-5 over the last 10 games
const views = document.querySelectorAll(".view"), chosen = { view: "all", window: "season", show: "team" };
const showViews = () => views.forEach(el => {
  el.hidden = Object.keys(chosen).some(key => key in el.dataset && el.dataset[key] !== chosen[key]);
});
document.querySelectorAll("[data-set]").forEach(button => button.addEventListener("click", () => {
  chosen[button.dataset.set] = button.dataset.to;
  button.parentElement.querySelectorAll("button").forEach(b => b.setAttribute("aria-pressed", b === button));
  showViews();
  if (picked) describe(picked);
  else if (readout) readout.textContent = hint;
}));
const hint = readout?.textContent;
showViews();

// Tables: filter by conference, sort by column
document.querySelectorAll("table.teams").forEach(table => {
  const body = table.tBodies[0];
  document.querySelectorAll("button[data-conf]").forEach((button, _, all) => button.addEventListener("click", () => {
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
});
