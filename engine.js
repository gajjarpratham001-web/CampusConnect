// Browser implementation of agents/team_formation_agent.py, with the same
// six weights, balanced target sizes and best-improvement swap search.
export const list = (text) => [
  ...new Set(
    text
      .split(",")
      .map((s) => s.trim().toLowerCase())
      .filter(Boolean),
  ),
];
const round = (x) => Number(x.toFixed(2));
export const mean = (xs) => xs.reduce((a, b) => a + b, 0) / xs.length;
export function objective(scores) {
  const avg = mean(scores);
  return round(avg - 0.5 * Math.sqrt(mean(scores.map((s) => (s - avg) ** 2))));
}
const days = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
];
export function parseStudents(parsed) {
  const required = [
    "student_id",
    "name",
    "technical_skills",
    "experience_level",
    "interests",
    "preferred_role",
    "non_technical_skills",
    ...days,
  ];
  const ids = new Set();
  if (
    parsed.errors.length ||
    required.some((k) => !parsed.meta.fields?.includes(k))
  )
    throw Error("Use the column names and CSV format in the sample file.");
  if (parsed.data.length < 2 || parsed.data.length > 100)
    throw Error("Choose a cohort of 2 to 100 students for this demo.");
  return parsed.data.map((s, i) => {
    const invalid = (msg) => {
      throw Error("Row " + (i + 2) + " — " + msg);
    };
    if (required.some((k) => !s[k]?.trim()))
      invalid("fill in every required field.");
    const id = s.student_id.trim();
    if (ids.has(id)) invalid("student IDs must be unique.");
    ids.add(id);
    const level = s.experience_level.trim().toLowerCase();
    if (!["beginner", "intermediate", "advanced"].includes(level))
      invalid("use Beginner, Intermediate or Advanced.");
    const hours = days.map((d) => Number(s[d]));
    if (hours.some((h) => !Number.isFinite(h) || h < 0 || h > 24))
      invalid("enter 0–24 hours per day.");
    return {
      id,
      name: s.name.trim(),
      role: s.preferred_role.trim(),
      level,
      skills: list(s.technical_skills),
      topics: list(s.interests),
      soft: list(s.non_technical_skills),
      hours: hours.reduce((a, b) => a + b, 0),
    };
  });
}
export function evaluate(team, p) {
  const coverage = (key, needed) =>
    needed.length
      ? round(
          (needed.filter((x) => team.some((s) => s[key].includes(x))).length /
            needed.length) *
            100,
        )
      : 0;
  const scores = [
    coverage("skills", p.skills),
    coverage("topics", p.topics),
    round(
      (new Set(team.map((s) => s.role.toLowerCase())).size / team.length) * 100,
    ),
    round((new Set(team.map((s) => s.level)).size / 3) * 100),
    round(
      Math.min(100, (team.reduce((n, s) => n + s.hours, 0) / p.hours) * 100),
    ),
    coverage("soft", p.soft),
  ];
  const weights = [0.3, 0.2, 0.15, 0.15, 0.1, 0.1];
  return {
    scores,
    total: round(scores.reduce((a, v, i) => a + v * weights[i], 0)),
    missing: p.essential.filter((x) => !team.some((s) => s.skills.includes(x))),
  };
}
export function generate(students, p) {
  const priority = (s) => {
    const [a, b] = evaluate([s], p).scores;
    return a * 0.6 + b * 0.4;
  };
  const pool = [...students].sort((a, b) => priority(b) - priority(a));
  const count = Math.ceil(pool.length / p.size);
  const teams = Array.from({ length: count }, (_, i) => {
    const target =
      Math.floor(students.length / count) + Number(i < students.length % count);
    const team = [];
    while (team.length < target) {
      let best = -1,
        index = 0;
      pool.forEach((s, j) => {
        const value = evaluate([...team, s], p).total;
        if (value > best) {
          best = value;
          index = j;
        }
      });
      team.push(pool.splice(index, 1)[0]);
    }
    return team;
  });
  const score = (t) => evaluate(t, p).total;
  const initial = objective(teams.map(score));
  let best = initial,
    iterations = 0;
  while (iterations < 100) {
    let swap = null;
    const scores = teams.map(score);
    for (let i = 0; i < count; i++)
      for (let j = i + 1; j < count; j++) {
        const a = teams[i],
          b = teams[j],
          left = scores[i],
          right = scores[j];
        for (let x = 0; x < a.length; x++)
          for (let y = 0; y < b.length; y++) {
            const u = a[x],
              v = b[y];
            a[x] = v;
            b[y] = u;
            scores[i] = score(a);
            scores[j] = score(b);
            const value = objective(scores);
            if (value > best) {
              best = value;
              swap = { a, b, x, y };
            }
            a[x] = u;
            b[y] = v;
          }
        scores[i] = left;
        scores[j] = right;
      }
    if (!swap) break;
    const { a, b, x, y } = swap;
    [a[x], b[y]] = [b[y], a[x]];
    iterations++;
  }
  return { teams, initial, best, iterations };
}
