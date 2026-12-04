(function () {
  "use strict";
  const {profiles, funds, workflows, changes, segments, evaluate} = globalThis.HopeJourneys;
  const byId = id => document.getElementById(id);
  const person = byId("person"), flow = byId("flow"), change = byId("change");
  const form = byId("scenario");
  const make = (tag, value, className) => {
    const element = document.createElement(tag);
    if (value) element.textContent = value;
    if (className) element.className = className;
    return element;
  };
  function fill(select, options) {
    for (const [value, label] of options) select.add(new Option(label, value));
  }
  fill(person, Object.entries(profiles).map(([id, p]) => [id, p.name + " · " + p.descriptor]));
  fill(flow, Object.entries(workflows).map(([id, f]) => [id, f.title]));
  fill(change, Object.entries(changes));
  const index = byId("rule-index");
  for (const f of Object.values(workflows)) {
    const li = make("li");
    li.append(make("strong", f.title), make("span", f.entry));
    index.append(li);
  }
  const statusLabel = {ready: "Eligible", held: "Suppressed", exit: "Exit branch"};
  function node(state, meta, title, body, template) {
    const li = make("li"), dot = make("span", "", "node " + state), copy = make("div");
    dot.setAttribute("aria-hidden", "true");
    copy.append(make("div", meta, "stage-meta"), make("h3", title, "stage-title"), make("p", body));
    if (template) {
      const a = make("a", "View related email design", "spec-link");
      a.href = "../email-studio/?message=" + template;
      copy.append(a);
    }
    li.append(dot, copy);
    return li;
  }
  function render() {
    const p = profiles[person.value], f = workflows[flow.value];
    const run = evaluate(person.value, flow.value, {
      change: change.value, consent: byId("consent").checked, pauseAsks: byId("pause-asks").checked,
      atCap: byId("at-cap").checked, replay: byId("replay").checked
    });
    const latest = p.gifts ? (p.lastGift ? "last gift " + p.lastGift + " days ago" : "a gift just recorded") : "no previous gifts";
    byId("profile-note").textContent = funds[p.interest].title + " interest · " + latest + ".";
    byId("segments").replaceChildren(...segments(p).map(s => make("span", s)));
    byId("flow-title").textContent = f.title;
    byId("flow-note").textContent = f.note;
    const trace = byId("timeline"), rows = [];
    rows.push(node(run.entry ? "entry" : "exit", "Entry check · " + f.trigger,
      run.entry ? p.name + " enters this workflow" : "Entry condition unmet", f.entry));
    if (run.repeated) rows.push(node("held", "Replay · same event key", "Duplicate enrollment suppressed",
      "The first event already opened this workflow. Replaying that event creates no additional messages."));
    run.rows.forEach((row, i) => {
      if (i === 1 && change.value !== "none") {
        const invalidClick = change.value === "click" && run.rows[0].status !== "ready";
        rows.push(node("change", "Profile update · after the first checkpoint", invalidClick ? "Click unavailable" : changes[change.value],
          invalidClick ? "The first message was suppressed, so there is no campaign link to click." :
          "The next checkpoint evaluates the updated profile before it releases any communication."));
      }
      const moment = f === workflows.giving ? row.step.clock :
        (row.step.day === 0 ? "Day 0" : "Day +" + row.step.day) + " · " + row.step.clock;
      rows.push(node(row.status, moment + " · " + statusLabel[row.status], row.step.title, row.reason,
        row.status === "ready" ? row.step.template : null));
    });
    trace.replaceChildren(...rows);
    const eligible = run.rows.filter(r => r.status === "ready").length;
    byId("result").textContent = run.entry ?
      p.name + " · " + eligible + " of " + run.rows.length + " scheduled messages eligible" +
        (run.repeated ? " · Duplicate trigger ignored." : ".") :
      p.name + " · No enrollment. No messages scheduled.";
  }
  function reset() {
    form.reset(); person.value = "june"; flow.value = "giving"; change.value = "none"; render();
  }
  form.addEventListener("change", event => {
    if (event.target === person) { flow.value = profiles[person.value].home; change.value = "none"; }
    render();
  });
  form.addEventListener("submit", event => event.preventDefault());
  byId("reset-scenario").addEventListener("click", reset);
  byId("gift-example").addEventListener("click", () => {
    reset(); change.value = "gift"; render(); flow.focus();
  });
  reset();
})();
