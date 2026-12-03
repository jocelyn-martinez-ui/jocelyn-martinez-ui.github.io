for (const section of document.querySelectorAll(".study")) {
  const figure = section.querySelector(".image-block");
  const display = figure.querySelector("img");
  const caption = figure.querySelector(".stage-note");
  const links = [...figure.querySelectorAll(".stage-nav a")];

  for (const link of links) {
    link.addEventListener("click", event => {
      if (event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      display.src = link.href;
      display.alt = link.dataset.alt;
      caption.textContent = link.dataset.note;
      for (const candidate of links) {
        if (candidate === link) candidate.setAttribute("aria-current", "true");
        else candidate.removeAttribute("aria-current");
      }
    });
  }
}
