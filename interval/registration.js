// Insert the same vector that the festival programme uses as a static mark.
(async () => {
  const artwork = document.querySelector('#registration-art');
  const slider = document.querySelector('#registration');
  const reading = document.querySelector('#registration-reading');
  try {
    const response = await fetch(artwork.currentSrc || artwork.src);
    if (!response.ok) return;
    const documentSVG = new DOMParser().parseFromString(await response.text(), 'image/svg+xml');
    if (documentSVG.documentElement.localName !== 'svg') return;
    const svg = document.importNode(documentSVG.documentElement, true);
    svg.id = artwork.id;
    const passes = [...svg.querySelectorAll('[data-impression]')];
    function register() {
      const offset = Number(slider.value) / 100;
      for (const circle of passes) {
        const direction = Number(circle.dataset.impression);
        circle.setAttribute('cx', direction * 72 * offset);
        circle.setAttribute('cy', direction * 25.2 * offset);
      }
      reading.value = slider.value + '%';
      slider.setAttribute('aria-valuetext', offset === 0 ? 'In register, one solid period' : slider.value + ' percent apart');
    }
    artwork.replaceWith(svg);
    slider.addEventListener('input', register);
    register();
    slider.closest('figcaption').hidden = false;
  } catch {
    // The static print remains available if the interactive vector cannot load.
  }
})();
