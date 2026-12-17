const get = (id) => document.getElementById(id);
const repo = "https://github.com/Rave28/FSDP-Skills";
const tree = (name, path = "") => `${repo}/tree/main/skills/${name}${path ? "/" + path : ""}`;
const blob = (name, path) => `${repo}/blob/main/skills/${name}/${path}`;
const selected = new Set();
const state = { task: "", query: "", category: "", tags: [], sort: "name", view: "grid", skill: "" };
const excluded = new Set("about an and are can could for from how i in is it me my of on or please should the to use what when which with would".split(" "));
let limit = 12;
const tasks = {
  decide: ["Decide with incomplete data", [
    ["target-first-inference", "Can the existing evidence settle the decision?", "Bound [decision contrast] using [observations and constraints]. Give compatible endpoint states."],
    ["fsdp-observability-design", "Which new measurement would resolve the ambiguity?", "Compare [possible measurements] under [noise and cost limits]. Identify what each can distinguish."]
  ]],
  discover: ["Explore a research idea", [
    ["fsdp-creativity-first", "Find a new construction or counterexample.", "Change one assumption in [problem]. Construct an example and show where it fails."],
    ["scientific-experiment-architect", "Test competing explanations.", "Design a test separating [explanations]. Specify the outcome that would challenge each one."]
  ]],
  prove: ["Check a proof", [
    ["formal-proof-meaning-auditor", "Does the formal statement capture the intended claim?", "Compare [formal statement] with [intended claim]. Identify missing assumptions or a counterexample."],
    ["algebraic-proof-certificates", "Can an exact identity certify the bound?", "Certify [polynomial bound] under [constraints]. Verify the identity term by term."]
  ]],
  design: ["Improve an interface", [
    ["human-factors-and-usability-engineering", "Can a user recover from an error?", "Trace [task] in [interface]. Show one likely error, a recovery path and a test for it."],
    ["visual-explanation-and-info-design", "Can readers see the distinction that matters?", "Show [distinction] using [data]. Include a text equivalent and a question that checks understanding."],
    ["adaptive-interaction-design", "What should a user be able to do next?", "Design the next interaction for [goal] at [current state]. Include an alternative if the control is unavailable."]
  ]]
};
const suggestion = name => tasks[state.task]?.[1].find(row => row[0] === name);
let skills, indexes, byName, feedbackTimer;

function element(tag, text, attributes = {}) {
  const result = document.createElement(tag);
  if (text) result.textContent = text;
  for (const [key, value] of Object.entries(attributes)) result.setAttribute(key, value);
  return result;
}

function button(text, click, attributes = {}) {
  const result = element("button", text, {type: "button", class: "control", ...attributes});
  result.addEventListener("click", click);
  return result;
}

function link(label, href) {
  return element("a", label, {href});
}

function tokens(text) {
  return [...new Set(text.toLowerCase().match(/[a-z0-9]+/g) || [])];
}

function readURL() {
  const params = new URLSearchParams(location.search);
  state.task = Object.hasOwn(tasks, params.get("task")) ? params.get("task") : "";
  state.query = params.get("q") || "";
  state.category = Object.hasOwn(indexes.categories, params.get("category")) ? params.get("category") : "";
  state.tags = [...new Set(params.getAll("tag").filter(tag => Object.hasOwn(indexes.tags, tag)))];
  state.sort = ["name", "category", "relevance"].includes(params.get("sort")) ? params.get("sort") : (state.query ? "relevance" : "name");
  state.view = params.get("view") === "list" ? "list" : "grid";
  state.skill = params.get("skill") || "";
  get("query").value = state.query;
}

function urlFor(skill = state.skill) {
  const args = new URLSearchParams();
  if (state.task) args.set("task", state.task);
  if (state.query) args.set("q", state.query);
  if (state.category) args.set("category", state.category);
  for (const tag of state.tags) args.append("tag", tag);
  if (state.sort !== (state.query ? "relevance" : "name")) args.set("sort", state.sort);
  if (state.view === "list") args.set("view", "list");
  if (skill) args.set("skill", skill);
  return `${location.pathname}${args.size ? "?" + args : ""}${location.hash}`;
}

function update(change) {
  limit = 12;
  Object.assign(state, change);
  history.replaceState(null, "", urlFor());
  render();
}

function tagsAndCategories() {
  const categories = get("categories");
  const focusedCategory = categories.contains(document.activeElement) ? document.activeElement.dataset.category : null;
  categories.replaceChildren();
  for (const [i, [name, count]] of [["", skills.length], ...Object.entries(indexes.categories)].entries()) {
    const choice = button("", () => update({category: name}), {class: "category", "aria-pressed": String(state.category === name)});
    choice.dataset.category = name;
    choice.append(i ? element("img", "", {src: `assets/category-${(i - 1) % 13}.svg`, alt: ""}) : element("span", "●", {class: "dot", "aria-hidden": "true"}),
                  element("span", name || "All categories"), element("b", String(count)));
    categories.append(choice);
    if (focusedCategory === name) choice.focus();
  }
  const picker = get("tags");
  picker.replaceChildren(element("option", "Add a tag", {value: ""}));
  for (const [tag, count] of Object.entries(indexes.tags)) {
    if (!state.tags.includes(tag)) picker.append(element("option", `${tag} (${count})`, {value: tag}));
  }
  get("active-tags").replaceChildren(...state.tags.map(tag =>
    button(`${tag} ×`, () => {
      update({tags: state.tags.filter(item => item !== tag)});
      picker.focus();
    }, {class: "chip", "aria-label": `Remove tag ${tag}`})));
}

function matches() {
  const query = state.query.trim().toLowerCase();
  const rawTerms = tokens(query);
  const meaningful = rawTerms.filter(term => !excluded.has(term));
  const terms = meaningful.length ? meaningful : rawTerms;
  return skills
    .filter(item => (!state.task || suggestion(item.name)) && (!state.category || item.category === state.category) && state.tags.every(tag => item.tags.includes(tag)))
    .map(item => {
      const title = `${item.name} ${item.title}`.toLowerCase();
      const description = tokens(item.description);
      const facets = tokens(`${item.category} ${item.tags.join(" ")}`);
      const score = (query && title.includes(query) ? 25 : 0) + terms.reduce((sum, term) =>
        sum + (tokens(title).includes(term) ? 7 : facets.includes(term) ? 4 : description.includes(term) ? 2 :
          description.some(word => term.length > 4 && word.startsWith(term)) ? 1 : 0), 0);
      // A match for both "heat" and "recovery" outranks a title matching only "recovery".
      const vocabulary = new Set([...tokens(title), ...facets, ...description]);
      const coverage = terms.filter(term => vocabulary.has(term)).length;
      return {item, score, coverage};
    })
    .filter(value => !query || value.score > 0)
    .sort((a, b) => (state.sort === "relevance" ? b.coverage - a.coverage || b.score - a.score :
      state.sort === "category" ? a.item.category.localeCompare(b.item.category) : 0) ||
      a.item.title.localeCompare(b.item.title) || a.item.name.localeCompare(b.item.name))
    .map(value => value.item);
}

function toggleSelection(name) {
  if (selected.has(name)) selected.delete(name);
  else selected.add(name);
  refreshSelection();
}

function refreshSelection() {
  get("basket-count").textContent = selected.size;
  get("results").querySelectorAll("[data-skill-selection]").forEach(control => {
    const active = selected.has(control.dataset.skillSelection);
    control.textContent = active ? "Selected ✓" : "Select";
    control.setAttribute("aria-pressed", String(active));
  });
}

function card(item) {
  const result = element("article", "", {class: "card"});
  const heading = element("h3");
  const title = link(item.title, urlFor(item.name));
  title.addEventListener("click", event => openLink(event, item.name));
  heading.append(title);
  const controls = element("div", "", {class: "card-controls"});
  if (item.adoption === "Selective install") {
    controls.append(button(selected.has(item.name) ? "Selected ✓" : "Select", () => toggleSelection(item.name), {
      "data-skill-selection": item.name, "aria-label": `Select ${item.title}`, "aria-pressed": String(selected.has(item.name))
    }));
  }
  controls.append(element("span", item.adoption === "Selective install"
    ? (item.reconciliation ? "Reconciled source" : "Admitted source") : item.adoption, {class: "badge"}));
  const hint = suggestion(item.name);
  result.append(element("span", item.category, {class: "eyebrow"}), heading, element("p", hint ? hint[1] : item.description), controls);
  return result;
}

function render() {
  tagsAndCategories();
  get("sort").value = state.sort;
  for (const view of ["grid", "list"]) get(view).setAttribute("aria-pressed", String(state.view === view));
  const result = get("results");
  result.classList.toggle("list", state.view === "list");
  const found = matches();
  get("select-results").disabled = !(state.query || state.category || state.tags.length) || !found.some(item => item.adoption === "Selective install");
  get("result-count").textContent = `${found.length} of ${skills.length} Skills`;
  const active = tasks[state.task];
  for (const control of get("tasks").children) {
    control.setAttribute("aria-pressed", String(control.dataset.task === state.task));
  }
  get("task-note").hidden = !active;
  get("task-note").textContent = active ? "Choose by the question each Skill answers. Search to leave this task." : "";
  const applied = get("applied");
  applied.replaceChildren();
  if (state.category || state.tags.length || state.task) {
    applied.append([active?.[0], state.category, ...state.tags].filter(Boolean).join(" · "), " ",
      button("Clear filters", () => get("clear").click(), {class:"text-button"}));
  }
  const eligible = found.filter(item => item.adoption === "Selective install").length;
  get("select-results").textContent = "Select all " + eligible + " eligible";
  get("more").hidden = found.length <= limit;
  get("more").textContent = "Show more (" + Math.max(0, found.length - limit) + " remaining)";
  result.replaceChildren(...found.slice(0, limit).map(card));
  if (!found.length) {
    const empty = element("div", "No Skills matched. Try a shorter query or clear the filters.", {class: "empty"});
    empty.append(" ", button("Reset search", () => get("clear").click()));
    result.append(empty);
  }
}

async function copy(text) {
  try {
    await navigator.clipboard.writeText(text);
    get("feedback").textContent = "Copied to clipboard.";
  } catch {
    get("feedback").textContent = "Clipboard unavailable. Select the displayed text to copy it.";
    // Dialogs use the top layer, so feedback must be inside the active dialog.
  }
  const feedback = get("feedback");
  (document.querySelector("dialog[open]") || document.body).append(feedback);
  clearTimeout(feedbackTimer);
  feedbackTimer = setTimeout(() => { feedback.textContent = ""; }, 3000);
}

function openLink(event, name) {
  if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  state.skill = name;
  history.pushState(null, "", urlFor());
  detail();
}

function detail() {
  const target = get("detail");
  if (!state.skill) {
    if (target.open) target.close();
    return;
  }
  const body = get("detail-body");
  const item = byName.get(state.skill);
  const heading = element("h2", item?.title || "Skill not found", {id: "detail-title", tabindex: "-1"});
  body.replaceChildren(heading);
  if (!item) {
    body.append(element("p", "The link may refer to a renamed or removed Skill."));
    if (!target.open) target.showModal();
    heading.focus();
    return;
  }
  const actions = element("div", "", {class: "detail-actions"});
  const activation = `Codex: $${item.name}\nClaude Code: /${item.name}\nChatGPT: select ${item.name} with @ when available.`;
  if (item.adoption === "Selective install") {
    actions.append(button("Copy activation", () => copy(activation)));
    const pick = button(selected.has(item.name) ? "Remove from selection" : "Add to selection", () => {
      toggleSelection(item.name);
      pick.textContent = selected.has(item.name) ? "Remove from selection" : "Add to selection";
    });
    actions.append(pick);
  }
  actions.append(button("Copy identifier", () => copy(item.name)));
  const resources = element("div", "", {class: "detail-links"});
  resources.append(link("Source directory", tree(item.name)), link("SKILL.md", blob(item.name, "SKILL.md")),
                   ...item.resources.map(path => link(`${path}`, tree(item.name, path))));
  const related = element("ul");
  for (const name of item.related) {
    const sibling = byName.get(name);
    if (!sibling) continue;
    const row = element("li");
    const anchor = link(sibling.title, urlFor(name));
    anchor.addEventListener("click", event => openLink(event, name));
    row.append(anchor);
    related.append(row);
  }
  const evidence = `${item.reconciliation ? "Reconciled source" : "Admitted source"} · ${item.version}. Review the Skill’s assumptions, evidence and limitations in its source guide.`;
  const starter = suggestion(item.name)?.[2] || `Use ${item.title} to [goal]. Work from [inputs] under [constraints]. State assumptions and provide a checkable result.`;
  body.append(element("p", item.category, {class: "eyebrow"}), element("h3", "Capability and activation"), element("p", item.description),
    element("h3", "Starter prompt"), element("p", starter), button("Copy starter prompt", () => copy(starter)),
    element("h3", "Resources and evidence"), element("p", evidence), resources, element("h3", "Installation"));
  if (item.adoption === "Selective install") {
    body.append(element("p", item.implicit ? "Select explicitly first, or let a compatible host select the Skill when the task matches." : "Select explicitly on OpenAI platforms."),
      element("p", activation.replaceAll("\n", " · ")), link("Platform installation instructions", `${repo}/blob/main/docs/INSTALL.md`));
  } else {
    body.append(element("p", item.adoption));
  }
  body.append(actions, element("h3", "Related Skills"), element("p", "Shared category and terms in Skill descriptions."), related);
  if (!target.open) target.showModal();
  heading.focus();
}

function basket() {
  const names = [...selected].sort();
  const zip = get("platform").value === "zip";
  const dest = get("platform").value === "claude" ? ".claude/skills" : ".agents/skills";
  const list = get("basket-list");
  list.replaceChildren();
  for (const name of names) {
    const row = element("div", "", {class: "basket-row"});
    row.append(element("span", byName.get(name).title),
      button("Remove", () => { toggleSelection(name); basket(); get("platform").focus(); }, {"aria-label": `Remove ${name}`}));
    list.append(row);
  }
  if (!names.length) list.append(element("p", "Select Skills in the Explorer to build an installation list."));
  get("install-note").textContent = zip
    ? "Run from the library checkout. Upload the selected ZIP through the platform’s Skills interface when uploads are supported."
    : "Run from your receiving project with FSDP-Skills checked out beside it. Existing local copies are preserved.";
  get("commands").textContent = !names.length ? "" : zip
    ? names.map(name => `python -B tools/library.py package ${name} --out dist`).join("\n")
    : `mkdir -p ${dest}\n` + names.map(name => `test -e ${dest}/${name} || cp -R ../FSDP-Skills/skills/${name} ${dest}/`).join("\n");
  get("copy-commands").disabled = !names.length;
}

function setup() {
  const input = get("query");
  const narrow = matchMedia("(max-width: 760px)");
  const adapt = () => { get("filters").open = !narrow.matches; };
  adapt();
  narrow.addEventListener("change", adapt);
  for (const [key, [label]] of Object.entries(tasks)) {
    get("tasks").append(button(label, () => {
      input.value = "";
      update({task: state.task === key ? "" : key, query: "", category: "", tags: [], sort: "name"});
    }, {"data-task": key}));
  }
  get("more").addEventListener("click", () => {
    const first = limit;
    limit += 12;
    render();
    get("results").children[first]?.querySelector("h3 a").focus();
  });
  input.addEventListener("input", () => update({task: "", query: input.value, sort: input.value ? "relevance" : "name"}));
  get("filter-form").addEventListener("submit", event => {
    event.preventDefault();
    get("results").querySelector("h3 a, .empty button")?.focus();
  });
  get("clear").addEventListener("click", () => { input.value = ""; update({task: "", query: "", category: "", tags: [], sort: "name"}); input.focus(); });
  get("tags").addEventListener("change", event => { if (event.target.value) update({tags: [...state.tags, event.target.value]}); });
  get("sort").addEventListener("change", event => update({sort: event.target.value}));
  for (const view of ["grid", "list"]) get(view).addEventListener("click", () => update({view}));
  get("detail").addEventListener("close", () => {
    if (state.skill) { state.skill = ""; history.replaceState(null, "", urlFor()); }
  });
  get("select-results").addEventListener("click", () => {
    for (const item of matches()) {
      if (item.adoption === "Selective install") selected.add(item.name);
    }
    refreshSelection();
    get("open-basket").click();
  });
  get("open-basket").addEventListener("click", () => { basket(); get("basket").showModal(); });
  get("copy-commands").addEventListener("click", () => copy(get("commands").textContent));
  get("platform").addEventListener("change", basket);
  addEventListener("popstate", () => { readURL(); render(); detail(); });
  const pairs = [
    ["fsdp-creativity-first", "scientific-experiment-architect"],
    ["formal-proof-meaning-auditor", "algebraic-proof-certificates"],
    ["physical-inverse-design", "certified-numerical-linear-algebra"],
    ["target-first-inference", "fsdp-observability-design"],
    ["scientific-evidence-synthesis", "research-to-application-compiler"],
    ["api-and-interface-design", "test-driven-development"]
  ];
  for (const pair of pairs.filter(pair => pair.every(name => byName.has(name)))) {
    const row = element("li");
    pair.forEach((name, index) => {
      if (index) row.append(" + ");
      const anchor = link(byName.get(name).title, `?skill=${name}#explorer`);
      anchor.addEventListener("click", event => openLink(event, name));
      row.append(anchor);
    });
    get("pairs").append(row);
  }
}

const theme = get("theme");
try { document.documentElement.dataset.theme = localStorage.getItem("fsdp-theme") || ""; } catch {}
theme.hidden = false;
theme.addEventListener("click", () => {
  const explicit = document.documentElement.dataset.theme;
  const dark = explicit ? explicit === "dark" : matchMedia("(prefers-color-scheme: dark)").matches;
  const next = dark ? "light" : "dark";
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem("fsdp-theme", next); } catch {}
});

async function data(file) {
  const response = await fetch(file);
  if (!response.ok) throw new Error(file);
  return response.json();
}

try {
  [skills, indexes] = await Promise.all([data("catalog.json"), data("indexes.json")]);
  byName = new Map(skills.map(item => [item.name, item]));
  if (byName.size !== indexes.count || byName.size !== skills.length) throw new Error("catalog count");
  get("total").textContent = indexes.count;
  get("category-total").textContent = Object.keys(indexes.categories).length;

  readURL();
  setup();
  render();
  get("workspace").hidden = false;
  get("open-basket").hidden = false;
  get("load").hidden = true;
  detail();
} catch {
  get("load").replaceChildren("The catalog could not load. Serve this site over HTTP, or open the ",
    link("static directory", "directory.html"), ".");
}
