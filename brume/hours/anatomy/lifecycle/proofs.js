/* Render the actual source files. The sandbox prevents a merge-tag link or a CTA
   from replacing the proof; the standalone letters retain their working links. */
(() => {
  const form = document.querySelector("form");
  const frame = document.querySelector("iframe");
  const status = document.querySelector(".status");
  const search = new URLSearchParams(location.search);
  const root = new URL("../../email/", location.href);
  const deliveryBase = "https://jocelyn-martinez-ui.github.io/brume/hours/email/";
  let current = 0;
  let sizeObserver;

  for (const field of form.elements) {
    if ([...field.options].some(option => option.value === search.get(field.name))) {
      field.value = search.get(field.name);
    }
  }

  async function render() {
    const revision = ++current;
    sizeObserver?.disconnect();
    const values = Object.fromEntries(new FormData(form));
    const send = values.view === "delivery";
    const source = send ? "delivery/brume-borrowed-hours-" + values.letter + ".html" : values.letter + ".html";
    const url = new URL(source, root);
    history.replaceState(null, "", "?" + new URLSearchParams(values));
    frame.style.width = values.width + "px";
    frame.style.colorScheme = values.theme;
    status.textContent = "Loading the letter…";
    try {
      const response = await fetch(url);
      if (!response.ok) throw new Error("template");
      const html = await response.text();
      if (revision !== current) return;
      // Only assets are mapped to the branch. Keep the original delivery CTA/ESP hrefs.
      const template = html.replaceAll(deliveryBase + "assets/", new URL("assets/", root).href);
      const policy = values.images === "off" ? '<meta http-equiv="Content-Security-Policy" content="img-src &#39;none&#39;">' : "";
      frame.onload = () => {
        if (revision !== current) return;
        const doc = frame.contentDocument;
        const letter = doc.querySelector(".letter");
        if (!letter) return;
        const fit = () => { frame.style.height = Math.ceil(letter.getBoundingClientRect().height) + "px"; };
        fit();
        sizeObserver = new ResizeObserver(fit);
        sizeObserver.observe(letter);
        // Production CTAs are active in direct proofs. Token URLs remain inert here.
        doc.addEventListener("click", event => {
          if (event.target.closest("a")) event.preventDefault();
        });
        status.textContent = values.width + " px · " + values.theme + " · images " + values.images + " · " + (send ? "delivery HTML" : "web proof");
      };
      frame.title = form.elements.letter.selectedOptions[0].text + " email preview";
      frame.srcdoc = template.replace("<head>", '<head><base href="' + root.href + '">' + policy);
    } catch (error) {
      if (revision === current) status.textContent = "The source could not be opened. Use the standalone letters in the email series.";
    }
  }
  form.addEventListener("change", render);
  render();
})();
