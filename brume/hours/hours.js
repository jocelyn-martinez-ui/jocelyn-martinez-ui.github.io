(() => {
  const times = { morning: "07:10", afternoon: "16:40", evening: "20:15" };
  const get = id => document.getElementById(id);
  const picker = get("picker");
  const detailPicker = get("detail-picker");
  const detailNames = {whole: "Whole lamp", rim: "Shade rim", foot: "Fluted foot"};
  const photo = get("study-photo");
  const button = get("save-study");
  const status = get("save-status");
  let finish;
  let light;
  let detail;

  function report(name, selected = finish, hour = light) {
    const url = new URL(location.href);
    document.dispatchEvent(new CustomEvent("brume:study", {
      detail: {
        action: name, finish: selected, light: hour, campaign: url.searchParams.get("utm_campaign"),
        source: url.searchParams.get("utm_source"), medium: url.searchParams.get("utm_medium"),
        creative: url.searchParams.get("utm_content"), detail
      }
    }));
  }

  function show() {
    const study = brumeStudies[finish];
    const view = study.views[light];
    photo.src = "../images/register/" + finish + "-" + light + ".webp";
    const detailCopy = detail === "whole" ? "" : brumeDetails[finish][light][detail === "rim" ? 0 : 1];
    photo.alt = detailCopy ? detailNames[detail] + " of " + study.name + ". " + detailCopy : view.alt;
    get("study-frame").dataset.detail = detail;
    get("locator-photo").src = photo.src;
    get("detail-observation").textContent = detailCopy;
    for (const input of detailPicker.elements) input.checked = input.value === detail;
    get("finish-name").textContent = study.name;
    get("study-code").textContent = study.code + " / " + study.name;
    get("study-clock").textContent = times[light] + " / " + light[0].toUpperCase() + light.slice(1);
    get("study-observation").textContent = view.copy;
    const register = new URL("../collection.html", location.href);
    const incoming = new URL(location.href).searchParams;
    for (const [name, value] of incoming) {
      if (name.startsWith("utm_")) register.searchParams.append(name, value);
    }
    register.searchParams.set("light", light);
    register.hash = finish;
    get("full-register").href = register.href;
    for (const link of document.querySelectorAll("[data-signature]")) {
      const target = new URL(location.href);
      target.searchParams.set("finish", link.dataset.signature);
      target.searchParams.set("light", brumeStudies[link.dataset.signature].signature);
      target.searchParams.delete("detail");
      target.hash = "compare";
      link.href = target.href;
    }
    for (const input of picker.querySelectorAll("input")) {
      input.checked = input.value === (input.name === "finish" ? finish : light);
    }
    status.textContent = "";
  }

  function fromUrl() {
    const params = new URL(location.href).searchParams;
    finish = Object.hasOwn(brumeStudies, params.get("finish")) ? params.get("finish") : "plum";
    light = Object.hasOwn(times, params.get("light")) ? params.get("light") : brumeStudies[finish].signature;
    detail = Object.hasOwn(detailNames, params.get("detail")) ? params.get("detail") : "whole";
    show();
  }

  function setUrl(method) {
    const url = new URL(location.href);
    url.searchParams.set("finish", finish);
    url.searchParams.set("light", light);
    if (detail === "whole") url.searchParams.delete("detail");
    else url.searchParams.set("detail", detail);
    url.hash = "compare";
    history[method](null, "", url);
  }

  picker.addEventListener("change", event => {
    const input = event.target;
    if (input.name === "finish") finish = input.value;
    else if (input.name === "light") light = input.value;
    else return;
    setUrl("replaceState");
    show();
    report(input.name + "_change");
  });
  detailPicker.addEventListener("change", event => {
    if (!Object.hasOwn(detailNames, event.target.value)) return;
    detail = event.target.value;
    setUrl("replaceState");
    show();
    report("detail_change");
  });
  for (const link of document.querySelectorAll("[data-signature]")) {
    link.addEventListener("click", event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      const previous = finish;
      finish = link.dataset.signature;
      light = brumeStudies[finish].signature;
      detail = "whole";
      setUrl("pushState");
      show();
      const section = get("compare");
      section.focus({preventScroll:true});
      section.scrollIntoView();
      report("signature_select");
      if (previous !== finish) report("finish_change");
    });
  }
  window.addEventListener("popstate", fromUrl);
  fromUrl();
  picker.hidden = false;
  detailPicker.hidden = false;

  async function renderCard(selected, hour) {
    const study = brumeStudies[selected];
    const image = new Image();
    image.src = "../images/register/" + selected + "-" + hour + ".webp";
    await Promise.all([image.decode(), document.fonts.ready]);
    const canvas = document.createElement("canvas");
    canvas.width = 1080;
    canvas.height = 1350;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "#151523";
    ctx.fillRect(0, 0, 1080, 1350);
    ctx.fillStyle = "#d8f36a";
    ctx.font = '800 48px "BRUME Sans", sans-serif';
    ctx.fillText("BRUME", 56, 79);
    ctx.font = '400 26px "BRUME Mono", monospace';
    ctx.textAlign = "right";
    ctx.fillText("BORROWED HOURS", 1024, 75);
    ctx.drawImage(image, 56, 119, 968, 968);
    ctx.fillStyle = "#f5f4ee";
    ctx.textAlign = "left";
    ctx.font = '600 104px "BRUME Display", sans-serif';
    ctx.fillText(study.name, 56, 1200);
    ctx.textAlign = "right";
    ctx.fillText(times[hour], 1024, 1200);
    ctx.strokeStyle = "#777682";
    ctx.beginPath(); ctx.moveTo(56, 1235); ctx.lineTo(1024, 1235); ctx.stroke();
    ctx.font = '400 25px "BRUME Mono", monospace';
    ctx.textAlign = "left";
    ctx.fillText(study.code + " / RIBBED GLASS TABLE LIGHT", 56, 1292);
    ctx.textAlign = "right";
    ctx.fillText(hour.toUpperCase(), 1024, 1292);
    return new Promise((resolve, reject) => canvas.toBlob(
      blob => blob ? resolve(blob) : reject(new Error("Card unavailable")), "image/png"
    ));
  }
  button.addEventListener("click", async () => {
    const selected = finish, hour = light;
    button.disabled = true;
    status.textContent = "Preparing your study…";
    try {
      const file = await renderCard(selected, hour);
      const url = URL.createObjectURL(file);
      const link = document.createElement("a");
      link.href = url;
      link.download = "BRUME-" + selected + "-" + hour + "-study.png";
      document.body.append(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = "Download ready · " + brumeStudies[selected].name + " at " + times[hour] + ".";
      report("study_save", selected, hour);
    } catch {
      status.textContent = "The card could not be prepared. ";
      const fallback = document.createElement("a");
      fallback.href = "../images/register/" + selected + "-" + hour + ".webp";
      fallback.textContent = "Open the photograph";
      status.append(fallback);
    } finally {
      button.disabled = false;
    }
  });
})();
