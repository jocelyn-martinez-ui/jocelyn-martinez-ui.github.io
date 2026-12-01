(() => {
  const dialog = document.getElementById("art-viewer");
  const canvas = document.getElementById("dialog-canvas");
  const art = document.getElementById("dialog-image");
  const imageModes = dialog.querySelectorAll("[data-zoom]");
  let opener;

  function setZoom(pixels) {
    canvas.classList.toggle("pixels", pixels);
    for (const button of imageModes) {
      button.setAttribute("aria-pressed", String((button.dataset.zoom === "pixels") === pixels));
    }
    canvas.scrollTo(0, 0);
  }

  if (typeof dialog.showModal === "function") {
    document.addEventListener("click", event => {
      const link = event.target.closest("a[data-view]");
      if (!link || event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      opener = link;
      document.getElementById("dialog-title").textContent = link.dataset.view;
      document.getElementById("dialog-meta").textContent = link.dataset.meta;
      art.src = link.href;
      art.alt = link.dataset.description;
      setZoom(false);
      dialog.showModal();
      dialog.querySelector(".close").focus();
    });
    for (const button of imageModes) {
      button.addEventListener("click", () => setZoom(button.dataset.zoom === "pixels"));
    }
    function closeViewer() {
      dialog.close();
      opener?.focus({ preventScroll: true });
    }
    dialog.querySelector("form").addEventListener("submit", event => {
      event.preventDefault();
      closeViewer();
    });
    dialog.addEventListener("cancel", event => {
      event.preventDefault();
      closeViewer();
    });
    dialog.addEventListener("click", event => {
      if (event.target !== dialog) return;
      const box = dialog.getBoundingClientRect();
      if (event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom) closeViewer();
    });
    dialog.addEventListener("close", () => {
      if (!dialog.open) art.removeAttribute("src");
    });
  }

  const stage = document.querySelector(".mail-stage");
  const frame = document.getElementById("mail-preview");
  const choices = document.querySelectorAll(".mail-choice");
  const widths = document.querySelectorAll("[data-mail-width]");
  const readout = document.getElementById("mail-readout");
  let currentTitle = "Around campus";
  function describePreview() {
    readout.textContent = currentTitle + " · " + Math.round(frame.getBoundingClientRect().width) + " px browser preview";
  }
  for (const choice of choices) {
    choice.addEventListener("click", event => {
      if (event.button !== 0 || event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      for (const other of choices) other.removeAttribute("aria-current");
      choice.setAttribute("aria-current", "true");
      currentTitle = choice.dataset.title;
      frame.title = currentTitle + " — live portfolio email sample";
      describePreview();
    });
  }
  for (const button of widths) {
    button.addEventListener("click", () => {
      stage.style.setProperty("--inbox-width", button.dataset.mailWidth + "px");
      for (const other of widths) other.setAttribute("aria-pressed", String(other === button));
      describePreview();
    });
  }
  if ("ResizeObserver" in window) new ResizeObserver(describePreview).observe(frame);
  frame.addEventListener("load", describePreview);
  document.documentElement.classList.add("js");
  describePreview();
})();
