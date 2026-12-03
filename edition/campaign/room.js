"use strict";

const byId = (id) => document.getElementById(id);
const controls = {
  first: byId("format-a"), second: byId("format-b"), scale: byId("view-size"),
  compare: byId("compare-toggle"), email: byId("mail-choice"), mode: byId("mail-mode"),
  width: byId("mail-width"), frame: byId("mail-frame"), status: byId("mail-status")
};

async function readJSON(path) {
  const response = await fetch(path);
  if (!response.ok) throw new Error(path);
  return response.json();
}

function addChoices(select, rows, display) {
  select.replaceChildren(...rows.map((row) => new Option(display(row), row.slug)));
}

function destination(format) {
  if (format.objective === "Event registration") return "#invitation";
  if (format.objective === "Brand awareness") return "../../";
  return "../journal/";
}

function showFormat(panel, format) {
  const size = format.width + " × " + format.height;
  const img = panel.querySelector("img");
  img.src = format.export;
  img.alt = format.label + " artwork for " + format.objective.toLowerCase() + ". " + format.decision;
  img.width = format.width;
  img.height = format.height;
  img.style.setProperty("--pixel-width", format.width + "px");
  img.style.setProperty("--pixel-height", format.height + "px");
  panel.querySelector("h3").textContent = format.label;
  panel.querySelector(".meta").textContent = [size + " px", format.placement, (format.bytes / 1024).toFixed(1) + " KiB JPG"].join(" · ");
  panel.querySelector(".decision").textContent = format.decision;
  panel.querySelector(".jpg").href = format.export;
  panel.querySelector(".svg").href = format.source;
  panel.querySelector(".landing").href = destination(format);
  panel.querySelector(".proof-board").scrollTo(0, 0);
}

async function setupFormats() {
  const formats = await readJSON("formats.json");
  const formatMap = new Map(formats.map((format) => [format.slug, format]));
  for (const [control, panelId, initial] of [
    [controls.first, "proof-one", "medium-rectangle"],
    [controls.second, "proof-two", "mobile-banner"]
  ]) {
    addChoices(control, formats, (format) => format.label + " · " + format.width + " × " + format.height);
    control.value = initial;
    const update = () => showFormat(byId(panelId), formatMap.get(control.value));
    control.addEventListener("change", update);
    update();
  }
  controls.scale.addEventListener("change", () => {
    byId("proofs").dataset.view = controls.scale.value;
  });
  controls.compare.addEventListener("click", () => {
    const on = controls.compare.getAttribute("aria-pressed") !== "true";
    controls.compare.setAttribute("aria-pressed", String(on));
    byId("proof-two").hidden = !on;
    byId("proofs").classList.toggle("compare", on);
    controls.compare.textContent = on ? "Close comparison" : "Compare two formats";
  });
}

const base = "https://jocelyn-martinez-ui.github.io/proof/";
const previewStyle = {
  light: ".outside{background:#dedbd5!important}.paper{background:#f2efe8!important;color:#181917!important}.paper h1,.paper h2,.paper p{color:#181917!important}.button-cell{background:#181917!important}.button{color:#fff!important}",
  dark: ".outside{background:#282925!important}.paper{background:#242522!important;color:#f2efe8!important}.paper h1,.paper h2,.paper p{color:#f2efe8!important}.paper div{border-color:#b1b1a6!important}.button-cell{background:#dbfa36!important}.button{color:#181917!important}.solid{color:#181917!important}"
};

function makePreview(html, mode) {
  const doc = new DOMParser().parseFromString(html, "text/html");
  const previewCSS = doc.createElement("style");
  previewCSS.textContent = previewStyle[mode === "dark" ? "dark" : "light"];
  doc.head.append(previewCSS);
  for (const img of doc.images) {
    const name = img.getAttribute("src").split("/").pop();
    img.src = new URL("email/" + name, location.href).href;
  }
  if (mode === "blocked") {
    for (const img of [...doc.images]) {
      const alternative = doc.createElement("p");
      alternative.textContent = img.alt;
      alternative.setAttribute("style", "margin:0;padding:12px 20px;border:1px dashed #666;color:#181917;background:#eee;font:15px/1.4 Arial,sans-serif");
      img.replaceWith(alternative);
    }
  }
  for (const link of doc.querySelectorAll("a[href]")) {
    const raw = link.getAttribute("href");
    if (raw.startsWith(base)) link.href = new URL("../../" + raw.slice(base.length), location.href).href;
    link.target = "_blank";
    link.rel = "noopener";
  }
  return "<!doctype html>" + doc.documentElement.outerHTML;
}

function showMailInfo(mail) {
  const details = [["Audience", mail.audience], ["Objective", mail.objective], ["Subject", mail.subject], ["Preheader", mail.preheader]];
  const list = byId("mail-metadata");
  list.replaceChildren();
  for (const [key, value] of details) {
    const term = document.createElement("dt");
    const definition = document.createElement("dd");
    term.textContent = key;
    definition.textContent = value;
    list.append(term, definition);
  }
  byId("mail-html").href = "email/" + mail.slug + ".html";
  byId("mail-open").href = "email/" + mail.slug + ".html";
  byId("mail-text").href = "email/" + mail.slug + ".txt";
}

async function setupMail() {
  const mails = await readJSON("emails.json");
  const cache = new Map();
  let revision = 0;
  addChoices(controls.email, mails, (mail) => mail.label);
  async function update() {
    const token = ++revision;
    const selected = mails.find((mail) => mail.slug === controls.email.value);
    const mode = controls.mode.value;
    showMailInfo(selected);
    controls.frame.title = selected.label + " email · " + mode + " browser preview";
    controls.status.textContent = "Loading " + selected.label.toLowerCase() + "…";
    if (!cache.has(selected.slug)) {
      const response = await fetch("email/" + selected.slug + ".html");
      if (!response.ok) throw new Error(selected.slug);
      cache.set(selected.slug, await response.text());
    }
    if (token !== revision) return;
    controls.frame.srcdoc = makePreview(cache.get(selected.slug), mode);
    controls.status.textContent = mode === "blocked" ? "Images blocked preview · Alternative text, live copy and action remain visible." : mode === "dark" ? "Dark browser proof · Email services can apply different color overrides." : "Light browser proof · The selected width fits within your screen.";
  }
  const refresh = () => update().catch(() => {
    controls.status.textContent = "Preview unavailable. Use Open email to read the source.";
  });
  const setWidth = () => controls.frame.style.setProperty("--preview-width", controls.width.value + "px");
  controls.email.addEventListener("change", refresh);
  controls.mode.addEventListener("change", refresh);
  controls.width.addEventListener("change", setWidth);
  setWidth();
  await update();
}

byId("reserve").addEventListener("click", () => {
  const button = byId("reserve");
  const open = button.getAttribute("aria-expanded") !== "true";
  button.setAttribute("aria-expanded", String(open));
  byId("reservation").hidden = !open;
  button.textContent = open ? "Close sample confirmation" : "Preview a seat reservation";
});
setupFormats().catch(() => {
  byId("proof-one").querySelector(".decision").textContent = "Open the placement matrix below for the full set of source and export paths.";
});
setupMail().catch(() => {
  controls.status.textContent = "Use Open email to inspect the source proof.";
});
