(() => {
  const formats = {
    "300x250": ["Plum", "20:15", "A narrow margin holds the Plum register and hour. The photograph keeps its diagonal beam and complete silhouette, with a separate paper field for the headline and action."],
    "728x90": ["Amber", "16:40", "A silhouette and a close crop of the foot explain what the amber ribs do to light. Only the material window moves."],
    "300x600": ["Ivory", "07:10", "A tall type block gives way to the quiet windowsill. The hour ticket bridges the morning plate and its material description."],
    "320x50": ["Ivory", "07:10", "An Ivory miniature, product name and comparison action stay on screen throughout. A single wipe moves the lamp from afternoon to morning."],
    "336x280": ["Amber", "16:40", "A vertical recess holds Amber beside a short observation. The horizontal footer makes room for the comparison link."],
    "160x600": ["Plum", "20:15", "The headline stacks in the narrow opening. Plum nearly fills the central frame, giving its bright rim a clear silhouette."],
    "970x250": ["Ivory", "07:10", "Three neighboring rooms let the visitor read morning, afternoon and evening side by side before opening the full comparison."]
  };
  const primary = new Set(["300x250", "728x90", "300x600"]);
  const labels = {jpg:"Static JPG", gif:"Animated GIF", html:"HTML5"};
  const size = document.querySelector("#size");
  const mode = document.querySelector("#mode");
  const variant = document.querySelector("#variant");
  const scale = document.querySelector("#scale");
  const stage = document.querySelector(".stage");
  const surface = document.querySelector("#surface");
  const replay = document.querySelector("#replay");
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const replayState = {gif:0};
  const initial = new URLSearchParams(location.search);
  for (const [name,input] of [["size",size],["mode",mode],["variant",variant]]) {
    if ([...input.options].some(option => option.value === initial.get(name))) input.value = initial.get(name);
  }

  function fit() {
    const [w,h] = size.value.split("x").map(Number);
    const padding = getComputedStyle(stage);
    const available = stage.clientWidth - parseFloat(padding.paddingLeft) - parseFloat(padding.paddingRight);
    const factor = scale.value === "fit" ? Math.min(available / w, 1) : 1;
    surface.style.width = (w * factor) + "px";
    surface.style.height = (h * factor) + "px";
    if (surface.firstElementChild) {
      surface.firstElementChild.style.width = w + "px";
      surface.firstElementChild.style.height = h + "px";
      surface.firstElementChild.style.transform = "scale(" + factor + ")";
    }
  }

  function show() {
    const key = size.value;
    const [w,h] = key.split("x").map(Number);
    variant.disabled = !primary.has(key);
    variant.querySelector('[value="c"]').disabled = key !== "300x250";
    if (variant.disabled || (variant.value === "c" && key !== "300x250")) variant.value = "a";
    mode.disabled = (!primary.has(key) && key !== "320x50") || variant.value === "c";
    if (mode.disabled) mode.value = "jpg";
    const ext = mode.value;
    const v = variant.value;
    const [edition, hour, note] = formats[key];
    const stem = "brume-borrowed-hours-" + key + "-" + v;
    const file = (ext === "html" ? "html5/" : "exports/") + stem;
    const proof = "proofs/" + edition.toLowerCase() + "/" + key.replace("x", "-by-") + "/" + v + "/";
    const isPaused = reduced.matches && ext !== "jpg";
    const description = key === "970x250" ? "Ivory, Amber and Plum" : edition + " at " + hour;
    document.querySelector("#status").textContent = w + " × " + h + " · " + description + " · " + labels[ext] +
      (isPaused ? " · Still preview for reduced motion" : "");
    document.querySelector("#note").textContent = v === "c" ? "The photographic window becomes a drawn field of displaced ribs. The copy, finish, hour, action, colors outside the image and landing state match the A still." : note;
    const download = document.querySelector("#output");
    download.href = file + (ext === "html" ? ".zip" : "." + ext);
    download.textContent = "Download " + (ext === "html" ? "HTML5 ZIP" : ext.toUpperCase());
    document.querySelector("#source").href = "artwork/" + stem + ".svg";
    const bytes = window.brumeAdBytes?.[download.getAttribute("href")];
    document.querySelector("#weight").textContent = bytes ? bytes.toLocaleString("en-US") + " bytes" : "";
    const media = ext === "html" ? "html5" : ext;
    const query = new URLSearchParams({utm_source:"display",utm_medium:"paid_display",utm_campaign:"borrowed_hours",utm_content:key+"_"+v+"_"+media,finish:edition.toLowerCase()});
    const destination = "../?" + query + "#compare";
    document.querySelector("#destination").href = destination;
    replay.hidden = ext === "jpg" || isPaused;
    surface.replaceChildren();
    if (ext === "html" && !isPaused) {
      const frame = document.createElement("iframe");
      frame.title = "BRUME " + w + " by " + h + " HTML5 advertisement, headline " + v.toUpperCase();
      frame.src = proof + "index.html";
      surface.append(frame);
    } else {
      const img = document.createElement("img");
      img.src = proof + (ext === "gif" && !isPaused ? "motion.gif?play=" + replayState.gif : "final.jpg");
      img.alt = "BRUME. " + description + ". Open the lighting comparison.";
      const exit = document.createElement("a");
      exit.href = destination;
      exit.append(img);
      surface.append(exit);
    }
    fit();
  }

  [size, variant, mode].forEach(input => input.addEventListener("change", show));
  scale.addEventListener("change", fit);
  replay.addEventListener("click", () => { replayState.gif += 1; show(); });
  reduced.addEventListener("change", show);
  if (window.ResizeObserver) new ResizeObserver(fit).observe(stage);
  else window.addEventListener("resize", fit);
  document.querySelector("#controls").hidden = false;
  show();
})();
