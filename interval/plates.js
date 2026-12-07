/* The PDF links also work without the enlarged reader. */
(() => {
  const reader = document.querySelector('.plate-reader');
  if (!reader || typeof reader.showModal !== 'function') return;
  const plates = [...document.querySelectorAll('[data-plate]')];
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
    heading.textContent = plate.parentElement.querySelector('figcaption span').textContent;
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
