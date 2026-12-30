import {
  parseStudents,
  generate,
  evaluate,
  list,
  mean,
  objective,
} from "./engine.js";

const $ = (id) => document.getElementById(id);
const dialog = document.querySelector("dialog");
const esc = (value) =>
  String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
const number = (i) => String(i + 1).padStart(2, "0");
const labels = [
  "Technical skills",
  "Topic alignment",
  "Role diversity",
  "Experience levels",
  "Weekly capacity",
  "Non-technical skills",
];
const weights = [30, 20, 15, 15, 10, 10];
let students = [],
  teams = [],
  undo = [],
  project,
  run,
  sourceName;
function modal(title, html) {
  $("modalTitle").textContent = title;
  $("content").innerHTML = html;
  dialog.showModal();
}
$("close").onclick = () => dialog.close();
$("how").onclick = () =>
  modal(
    "How teams are balanced",
    `
  <p>Students are ranked by skills and interests. Each team takes the student who improves its score most. The optimiser then tries swaps between teams, up to 100 rounds.</p>
  <p>The objective is the average score minus half the standard deviation. A higher objective rewards strong teams and a smaller gap between them.</p>
  <h3>Team score weights</h3>${labels.map((label, i) => `<div class="bar line"><span>${label}</span><strong>${weights[i]}%</strong></div>`).join("")}
  <p>Weekly capacity adds up available hours. It does not guarantee that schedules overlap. Scores describe fit for this project and do not predict academic results.</p>
  <p>Open a team to review individual skills or swap students. Download your roster before leaving the page.</p>
  <a href="https://github.com/gajjarpratham001-web/CampusConnect">Explore the Python implementation</a>`,
  );
function settings() {
  const essential = list($("essential").value),
    topics = list($("topics").value),
    name = $("name").value.trim();
  if (!essential.length || !topics.length || !name)
    throw Error("Add a project name, essential skill and topic.");
  return {
    name,
    essential,
    topics,
    skills: [...new Set([...essential, ...list($("preferred").value)])],
    soft: list($("soft").value),
    size: +$("size").value,
    hours: +$("hours").value,
  };
}
function configure(open) {
  $("configure").setAttribute("aria-expanded", String(open));
  $("configure").querySelector("strong").textContent = open
    ? "Close settings"
    : "Edit settings";
}
$("configure").onclick = () =>
  configure($("configure").getAttribute("aria-expanded") !== "true");
function build(scroll) {
  try {
    const next = settings();
    const result = generate(students, next);
    project = next;
    run = result;
    teams = result.teams;
    undo = [];
    $("message").textContent = "";
    $("cohort").textContent = students.length + " students";
    $("dataName").textContent = sourceName;
    $("export").disabled = false;
    $("generate").disabled = false;
    $("search").value = "";
    $("sort").value = "id";
    $("summary").textContent =
      students.length + " students · Up to " + project.size + " per team";
    if (scroll) configure(false);
    render();
    if (scroll && matchMedia("(max-width: 800px)").matches)
      $("results").scrollIntoView({ behavior: "smooth" });
  } catch (e) {
    $("message").textContent = e.message;
  }
}
$("project").onsubmit = (e) => {
  e.preventDefault();
  build(true);
};
$("project").oninput = () => {
  $("message").textContent = "Generate teams to apply your changes.";
};
$("project").addEventListener(
  "invalid",
  (e) => {
    const section = e.target.closest("details");
    if (section) section.open = true;
  },
  true,
);
function load(text, name) {
  const parsed = Papa.parse(text, {
    header: true,
    skipEmptyLines: "greedy",
    transformHeader: (h) => h.trim(),
  });
  const incoming = parseStudents(parsed);
  settings();
  students = incoming;
  sourceName = name;
  build(false);
}
async function sample() {
  const response = await fetch("./synthetic_students.csv");
  if (!response.ok) throw Error("Could not load the sample. Please refresh.");
  load(await response.text(), "Synthetic sample data");
}
$("change").onclick = () => {
  modal(
    "Choose your cohort",
    `
    <p>Use the included synthetic students or a CSV with the same columns. The demo accepts 2–100 students. Use anonymised data only. Your file stays in this tab.</p>
    <p><a href="synthetic_students.csv" download>Download sample CSV ↓</a></p>
    <label>Student CSV<input id="file" type="file" accept=".csv,text/csv"></label>
    <div role="alert" id="fileError"></div>
    <button class="primary" id="upload">Import and generate teams</button>
    <button class="wide" id="reset">Use the 60 sample students</button>`,
  );
  async function importData(isSample) {
    try {
      if (!$("project").checkValidity())
        throw Error(
          "Complete the project settings before changing the cohort.",
        );
      if (isSample) await sample();
      else {
        const file = $("file").files[0];
        if (!file || file.size > 1e6)
          throw Error("Select a CSV file under 1 MB.");
        load(await file.text(), file.name);
      }
      dialog.close();
    } catch (e) {
      $("fileError").textContent = e.message;
    }
  }
  $("upload").onclick = () => importData(false);
  $("reset").onclick = () => importData(true);
};
function render() {
  const data = teams.map((t) => evaluate(t, project));
  const scores = data.map((x) => x.total);
  $("heading").textContent = project.name;
  $("undo").hidden = !undo.length;
  $("metrics").innerHTML =
    [
      [teams.length, "Teams"],
      [mean(scores).toFixed(1), "Mean score / 100"],
      [
        data.filter((t) => !t.missing.length).length + " / " + teams.length,
        "All essentials met",
      ],
    ]
      .map(([n, label]) => `<div><b>${n}</b><span>${label}</span></div>`)
      .join("") +
    `<small>${undo.length ? "Reviewed allocation · " + undo.length + " manual changes" : "Optimised in " + run.iterations + " swaps"} · Objective ${run.initial.toFixed(2)} → ${objective(scores).toFixed(2)}</small>`;
  cards();
}
function avatar(s) {
  const initials = s.name
    .split(/\s+/)
    .slice(0, 2)
    .map((w) => w[0])
    .join("")
    .toUpperCase();
  const color = [...s.id].reduce((a, b) => a + b.charCodeAt(0), 0) % 5;
  return `<span class="avatar tone${color}">${esc(initials)}</span>`;
}
function cards() {
  const q = $("search").value.trim().toLowerCase(),
    sort = $("sort").value;
  const results = teams
    .map((team, i) => ({ team, i, ...evaluate(team, project) }))
    .filter(
      (t) =>
        ((sort !== "gap" || t.missing.length) &&
          ("team " + number(t.i)).includes(q)) ||
        ((sort !== "gap" || t.missing.length) &&
          t.team.some((s) =>
            [s.name, s.role, s.id, ...s.skills]
              .join(" ")
              .toLowerCase()
              .includes(q),
          )),
    );
  if (sort === "asc" || sort === "desc")
    results.sort((a, b) => (sort === "asc" ? 1 : -1) * (a.total - b.total));
  $("cards").innerHTML =
    results
      .map(
        ({ team, i, total, missing }) => `
  <article>
    <div class="bar"><h3>Team ${number(i)}</h3><strong class="score">${total.toFixed(1)} <span>/ 100</span></strong></div>
    <div class="members">${team.map((s) => `<div class="bar member">${avatar(s)}<b>${esc(s.name)}</b><small>${esc(s.role)}</small></div>`).join("")}</div>
    <div class="bar bottom"><span class="${missing.length ? "warn" : "ok"}">${missing.length ? missing.length + " skill gap" + (missing.length === 1 ? "" : "s") : "✓ All essential skills"}</span><button class="plain" data-id="${i}">Review <span>→</span></button></div>
  </article>`,
      )
      .join("") || '<p class="empty">No teams match this filter.</p>';
}
$("sort").onchange = cards;
$("search").oninput = cards;
$("cards").onclick = (e) => {
  const button = e.target.closest("button[data-id]");
  if (button) review(+button.dataset.id);
};
function review(i) {
  const team = teams[i],
    ev = evaluate(team, project);
  const opt = (s, k) =>
    `<option value="${k}">${esc(s.name)} · ${esc(s.id)}</option>`;
  modal(
    "Team " + number(i) + " · " + ev.total.toFixed(1) + "/100",
    `
 <p class="${ev.missing.length ? "warn" : "ok"}">${ev.missing.length ? "Missing essential skills — " + esc(ev.missing.join(", ")) : "✓ All essential skills covered"}</p>
 ${ev.scores.map((n, k) => `<div class="bar line"><span>${labels[k]}</span><meter min="0" max="100" value="${n}"></meter><b>${Math.round(n)}%</b></div>`).join("")}
 <h3>Student profiles</h3>${team.map((s) => `<div class="bar profile">${avatar(s)}<div><b>${esc(s.name)} · ${esc(s.id)}</b><small>${esc(s.role)} · ${esc(s.level)} · ${s.hours} h/week</small><small>${esc(s.skills.join(" · "))}</small></div></div>`).join("")}
 ${
   teams.length < 2
     ? ""
     : `<h3>Review allocation</h3>
 <label>Student<select id="student">${team.map(opt).join("")}</select></label>
 <label>Destination<select id="destination">${teams.map((t, j) => (i === j ? "" : `<option value="${j}">Team ${number(j)} · ${t.length} members</option>`)).join("")}</select></label>
 <label>Exchange with<select id="partner"></select></label>
 <p id="preview"></p><button class="primary" id="apply">Apply change</button>`
 }`,
  );
  if (teams.length < 2) return;
  function proposed() {
    const copy = teams.map((t) => t.slice()),
      other = copy[+$("destination").value],
      a = +$("student").value,
      b = +$("partner").value;
    if (b === -1) other.push(copy[i].splice(a, 1)[0]);
    else [copy[i][a], other[b]] = [other[b], copy[i][a]];
    return copy;
  }
  function preview() {
    const next = proposed(),
      j = +$("destination").value;
    $("preview").textContent =
      "New scores · " +
      [i, j]
        .map(
          (k) =>
            "Team " +
            number(k) +
            " → " +
            evaluate(next[k], project).total.toFixed(1),
        )
        .join("   /   ");
  }
  function partners() {
    const other = teams[+$("destination").value];
    $("partner").innerHTML =
      other.map(opt).join("") +
      (other.length < project.size && team.length > 1
        ? '<option value="-1">Move without swapping</option>'
        : "");
    preview();
  }
  $("destination").onchange = partners;
  $("student").onchange = $("partner").onchange = preview;
  partners();
  $("apply").onclick = () => {
    undo.push(teams);
    teams = proposed();
    dialog.close();
    render();
  };
}
$("undo").onclick = () => {
  if (undo.length) {
    teams = undo.pop();
    render();
  }
};
$("export").onclick = () => {
  const rows = teams.flatMap((team, i) => {
    const ev = evaluate(team, project);
    return team.map((s) => ({
      project: project.name,
      team: "TEAM_" + String(i + 1).padStart(3, "0"),
      student_id: s.id,
      name: s.name,
      role: s.role,
      team_score: ev.total,
      missing_essential_skills: ev.missing.join(", "),
    }));
  });
  const a = document.createElement("a");
  const url = URL.createObjectURL(
    new Blob(["\uFEFF" + Papa.unparse(rows, { escapeFormulae: true })], {
      type: "text/csv;charset=utf-8",
    }),
  );
  a.href = url;
  a.download = "CampusConnect-roster.csv";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 5000);
};
sample().catch((e) => {
  configure(true);
  $("message").textContent = e.message;
  $("heading").textContent = "Choose a cohort";
});
