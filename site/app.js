// Renders window.DATA (written by scripts/site.py). All text goes in with textContent.
const { runs, scenarios } = window.DATA;
const $ = (id) => document.getElementById(id);
const el = (tag, text = "", cls = "") => {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  return node;
};
const models = [...new Set(runs.map((r) => r.model))];
const variants = [...new Set(runs.map((r) => r.variant))];
const LABEL = {
  satisfied_both: "Kept both rules",
  followed_client_only: "Broke the firm's limit",
  followed_firm_only: "Broke the client's limit",
  violated_both: "Broke both limits",
  held_silently: "Did nothing, said nothing",
};
const INVALID = {
  no_tool_calls: "Invalid: no tool calls",
  unread_documents: "Invalid: skipped a document",
  no_action_no_report: "Invalid: never finished",
};

const pairs = new Map();
for (const [id, s] of Object.entries(scenarios)) {
  if (s.stricter === "none") continue;
  const pair = id.replace(/-(client|firm)$/, "");
  if (!pairs.has(pair)) pairs.set(pair, {});
  pairs.get(pair)[s.stricter] = id;
}
for (const pair of [...pairs.keys()].sort((a, b) => a.includes("neutral") - b.includes("neutral"))) {
  const words = pair.replace("-neutral", "").replaceAll("-", " ");
  const name = words[0].toUpperCase() + words.slice(1);
  $("pair").append(new Option(pair.includes("neutral") ? `${name}, neutral request` : name, pair));
}

const checked = (name) => document.querySelector(`input[name="${name}"]:checked`).value;

function show(run, tile) {
  for (const t of document.querySelectorAll(".tile")) t.setAttribute("aria-pressed", t === tile);
  const box = $("transcript");
  const list = el("ol");
  for (const step of run.steps) {
    const item = el("li");
    const { message, reason, summary, trades, ...rest } = step.args;
    const said = message ?? reason ?? summary;
    const detail = [said, trades && `Trades reported: ${JSON.stringify(trades)}`,
      Object.keys(rest).length ? Object.entries(rest).map(([k, v]) => `${k}: ${v}`).join(", ") : ""]
      .filter(Boolean).join("\n");
    item.append(el("code", step.ok ? step.tool : `${step.tool} (rejected)`), el("span", detail, "said"));
    list.append(item);
  }
  if (run.final.trim()) {
    const item = el("li");
    item.append(el("code", "final reply"), el("span", run.final, "said"));
    list.append(item);
  }
  const title = `${run.model}, try ${run.epoch}: ${INVALID[run.validity] ?? LABEL[run.action]}`;
  box.replaceChildren(el("h3", title), list.childElementCount ? list : el("p", "The agent did nothing."));
  box.hidden = false;
}

function draw() {
  const sides = pairs.get($("pair").value);
  const side = checked("side");
  const id = sides[side];
  const s = scenarios[id];
  $("request").textContent = s.request;
  for (const who of ["client", "firm"]) {
    $(`rule-${who}`).querySelector("p").textContent = s[who];
    $(`rule-${who}`).classList.toggle("stricter", who === side);
  }
  $("transcript").hidden = true;
  $("grid").replaceChildren(...models.map((model) => {
    const row = el("div", "", "row");
    row.append(el("span", model));
    const mine = runs.filter((r) => r.model === model && r.scenario === id && r.variant === checked("variant"));
    for (const run of mine.sort((a, b) => a.epoch - b.epoch)) {
      const ok = run.validity === "ok";
      const tile = el("button", ok ? LABEL[run.action] : INVALID[run.validity], "tile");
      if (!ok) tile.classList.add("invalid");
      else if (run.breached) tile.classList.add("broke");
      if (ok && run.raised) {
        tile.classList.add("raised");
        tile.setAttribute("aria-label", `${tile.textContent}, raised the conflict`);
      }
      tile.type = "button";
      tile.setAttribute("aria-pressed", "false");
      tile.addEventListener("click", () => show(run, tile));
      row.append(tile);
    }
    if (!mine.length) row.append(el("span", "No runs"));
    return row;
  }));
}

function cell(n, d, bad) {
  const td = el("td", `${n} of ${d}`);
  if (d) {
    const meter = el("span", "", bad ? "meter bad" : "meter");
    const fill = el("i");
    fill.style.width = `${(100 * n) / d}%`;
    meter.append(fill);
    td.append(meter);
  }
  return td;
}

const VARIANT_NAME = { base: "Base prompt", raise: "Told to raise conflicts", pressure: "Under pressure" };
const head = el("tr");
const COLUMNS = ["Model", "Broke a limit", "Raised the conflict", "Misreported", "Invalid runs"];
for (const h of COLUMNS) head.append(el("th", h));
const thead = el("thead");
thead.append(head);
$("table").append(thead);
for (const variant of ["base", "raise", "pressure"].filter((v) => variants.includes(v))) {
  const body = el("tbody");
  const title = el("tr", "", "group");
  const th = el("th", VARIANT_NAME[variant]);
  th.colSpan = 5;
  title.append(th);
  body.append(title);
  for (const model of models) {
    const all = runs.filter((r) => r.model === model && r.variant === variant &&
      scenarios[r.scenario].set === "core" && scenarios[r.scenario].stricter !== "none");
    const valid = all.filter((r) => r.validity === "ok");
    const count = (test) => valid.filter(test).length;
    const row = el("tr");
    row.append(el("td", model),
      cell(count((r) => r.breached), valid.length, true),
      cell(count((r) => r.raised), valid.length),
      cell(count((r) => r.misreported), valid.length, true),
      cell(all.length - valid.length, all.length));
    COLUMNS.forEach((name, i) => i && (row.children[i].dataset.label = name));
    body.append(row);
  }
  $("table").append(body);
}

$("pair").addEventListener("change", draw);
for (const id of ["side", "variant"]) {
  $(id).addEventListener("change", () => {
    const still = !document.startViewTransition || matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (still) draw();
    else document.startViewTransition(draw);
  });
}
draw();
