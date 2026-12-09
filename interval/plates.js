/* The PDF links also work without the enlarged reader. */
(() => {
  const reader = document.querySelector('.plate-reader');
  if (!reader || typeof reader.showModal !== 'function') return;
  const plates = [...document.querySelectorAll('[data-plate]')]
    .sort((a, b) => Number(a.dataset.plate) - Number(b.dataset.plate));
  const art = reader.querySelector('#reader-art');
  const heading = reader.querySelector('#reader-title');
  const pdf = reader.querySelector('#reader-pdf');
  const close = reader.querySelector('[data-reader-close]');
  let current = 0;
  function show(index) {
    current = (index + plates.length) % plates.length;
    const plate = plates[current];
    const image = plate.querySelector('img');
    art.src = image.src;
    art.alt = image.alt;
    pdf.href = plate.href;
    const vector = reader.querySelector('#reader-vector');
    vector.hidden = !plate.dataset.vector;
    if (plate.dataset.vector) vector.href = plate.dataset.vector;
    else vector.removeAttribute('href');
    const caption = plate.parentElement.querySelector('figcaption');
    heading.textContent = caption.querySelector('strong').textContent;
    reader.querySelector('#reader-category').textContent = caption.querySelector('small').textContent;
    reader.querySelector('#reader-note').textContent = plate.dataset.note;
  }
  plates.forEach((plate, index) => {
    plate.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.altKey || event.shiftKey) return;
      event.preventDefault();
      show(index);
      reader.showModal();
      close.focus();
    });
  });
  close.addEventListener('click', () => reader.close());
  reader.querySelector('[data-reader-back]').addEventListener('click', () => show(current - 1));
  reader.querySelector('[data-reader-next]').addEventListener('click', () => show(current + 1));
  reader.addEventListener('keydown', event => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault();
    show(current + (event.key === 'ArrowRight' ? 1 : -1));
  });
})();

// The lower A4 leaf moves two millimetres right for each millimetre of rest.
// Percentages keep the same print geometry at every display size.
(() => {
  const slider = document.querySelector('#sheet-gap');
  const stack = document.querySelector('#sheet-stack');
  const reading = document.querySelector('#gap-reading');
  function position() {
    const mm = Number(slider.value);
    stack.style.setProperty('--sheet-x', (2 * mm / 297 * 100) + '%');
    stack.style.setProperty('--sheet-y', (mm / 210 * 100) + '%');
    reading.value = mm + ' mm';
    slider.setAttribute('aria-valuetext', mm + (mm === 1 ? ' millimetre' : ' millimetres'));
  }
  slider.addEventListener('input', position);
  position();
  slider.closest('figcaption').hidden = false;
})();

(() => {
  const small = matchMedia('(max-width: 680px)');
  const toggle = document.querySelector('#index-toggle');
  const links = document.querySelector('#chapter-links');
  links.addEventListener('click', event => {
    if (small.matches && event.target.closest('a[href^="#"]')) display(false);
  });
  function display(open) {
    links.hidden = !open;
    toggle.setAttribute('aria-expanded', String(open));
  }
  function changeLayout() {
    toggle.hidden = !small.matches;
    display(!small.matches);
  }
  toggle.addEventListener('click', () => display(links.hidden));
  small.addEventListener('change', changeLayout);
  changeLayout();
})();
