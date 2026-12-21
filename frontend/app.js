const list = document.getElementById("task-list");
const empty = document.getElementById("empty");
const form = document.getElementById("task-form");
const input = document.getElementById("task-input");
const message = document.getElementById("message");
const serverInfo = document.getElementById("server-info");

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!res.ok) throw new Error("Request failed (" + res.status + ")");
  return res.status === 204 ? null : res.json();
}

const $ = (id) => document.getElementById(id);
let allTasks = [];

function render() {
  const q = $("search").value.toLowerCase();
  const f = $("filter").value;
  const tasks = allTasks.filter((t) =>
    (f === "all" || t.done === (f === "done")) &&
    `${t.title} ${t.owner} ${t.release}`.toLowerCase().includes(q));
  list.innerHTML = "";
  empty.hidden = tasks.length > 0;
  for (const t of tasks) {
    const li = document.createElement("li");
    li.className = t.done ? "done" : "";
    li.dataset.id = t.id;

    const box = document.createElement("input");
    box.type = "checkbox";
    box.checked = t.done;
    box.id = "task-" + t.id;
    box.addEventListener("change", () => act(() => api("/api/tasks/" + t.id, { method: "PUT" })));

    const label = document.createElement("label");
    label.htmlFor = box.id;
    label.textContent = t.title;          // textContent prevents XSS

    const del = document.createElement("button");
    del.className = "remove";
    del.textContent = "Remove";
    del.addEventListener("click", () => act(() => api("/api/tasks/" + t.id, { method: "DELETE" })));

    const tag = document.createElement("span");
    tag.className = "tag " + t.priority;
    tag.textContent = [t.release, t.priority, t.owner, t.due_date && "due " + t.due_date].filter(Boolean).join(" · ");

    li.append(box, label, tag, del);
    list.appendChild(li);
  }
}

async function load() {
  allTasks = await api("/api/tasks");
  render();
  const s = await api("/api/stats");
  $("stats").textContent = `${s.done}/${s.total} done, ${s.urgent} high priority open`;
  $("progress").max = s.total || 1;
  $("progress").value = s.done;
  renderDashboard();
  for (const table of ["projects", "members"]) await loadItems(table);
}

function renderDashboard() {
  const groups = {};
  for (const t of allTasks) {
    const g = (groups[t.release] ||= { done: 0, total: 0 });
    g.total++;
    if (t.done) g.done++;
  }
  $("project-progress").replaceChildren(...Object.entries(groups).map(([name, g]) => {
    const p = document.createElement("p");
    const bar = document.createElement("progress");
    bar.max = g.total;
    bar.value = g.done;
    p.append(`${name}: ${g.done}/${g.total} `, bar);
    return p;
  }));
  const today = new Date().toLocaleDateString("en-CA");
  $("overdue").replaceChildren(...allTasks
    .filter((t) => !t.done && t.due_date && t.due_date < today)
    .map((t) => Object.assign(document.createElement("li"), { textContent: `${t.title} (${t.due_date})` })));
}

async function loadItems(table) {
  const items = await api("/api/" + table);
  $(table + "-list").replaceChildren(...items.map((i) => new Option(i.name)));
  $(table + "-items").replaceChildren(...items.map((i) => {
    const li = document.createElement("li");
    const del = Object.assign(document.createElement("button"), { textContent: "Remove", className: "remove" });
    del.addEventListener("click", () => act(() => api(`/api/${table}/${i.id}`, { method: "DELETE" })));
    li.append(i.info ? `${i.name} - ${i.info} ` : `${i.name} `, del);
    return li;
  }));
}

for (const tab of document.querySelectorAll("nav button")) {
  tab.addEventListener("click", () => {
    for (const s of document.querySelectorAll("section")) s.hidden = s.id !== tab.dataset.tab;
  });
}

for (const f of document.querySelectorAll(".item-form")) {
  f.addEventListener("submit", (e) => {
    e.preventDefault();
    act(async () => {
      await api("/api/" + f.dataset.table, { method: "POST", body: JSON.stringify(Object.fromEntries(new FormData(f))) });
      f.reset();
    });
  });
}

async function act(fn) {
  message.textContent = "";
  try { await fn(); await load(); }
  catch (e) { message.textContent = "Something went wrong: " + e.message + ". Try again."; }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const title = input.value.trim();
  if (!title) return;
  act(async () => {
    await api("/api/tasks", { method: "POST", body: JSON.stringify({
      title, owner: $("owner-input").value, release: $("release-input").value,
      priority: $("priority-input").value, due_date: $("due-input").value }) });
    input.value = "";
  });
});

$("search").addEventListener("input", render);
$("filter").addEventListener("change", render);

(async () => {
  try {
    const info = await api("/api/info");
    serverInfo.textContent = "Served by " + info.host;
    await load();
  } catch (e) {
    serverInfo.textContent = "Server unavailable";
    message.textContent = "Could not load tasks: " + e.message;
  }
})();
