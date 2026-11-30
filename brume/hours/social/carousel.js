const strip = document.querySelector('.carousel-strip');
const controls = document.querySelector('.controls');
const previous = controls.querySelector('[data-prev]');
const next = controls.querySelector('[data-next]');
const status = controls.querySelector('output');

function syncControls() {
  const index = Array.from(strip.children).findIndex(slide =>
    slide.getBoundingClientRect().right > strip.getBoundingClientRect().left + 12
  );
  previous.disabled = strip.scrollLeft < 2;
  next.disabled = strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 2;
  status.value = index < 0 ? '' : 'Viewing from ' + (index + 1) + ' of 5';
}
function pageBySlide(direction) {
  const slides = [...strip.children];
  const origin = strip.getBoundingClientRect().left;
  const offsets = slides.map(slide => slide.getBoundingClientRect().left - origin + strip.scrollLeft);
  const target = direction > 0 ? offsets.find(x => x > strip.scrollLeft + 6) :
    offsets.filter(x => x < strip.scrollLeft - 6).at(-1);
  strip.scrollTo({ left: target ?? (direction > 0 ? strip.scrollWidth : 0) });
}
controls.hidden = false;
next.addEventListener('click', () => pageBySlide(1));
previous.addEventListener('click', () => pageBySlide(-1));
strip.addEventListener('scroll', syncControls, { passive: true });
window.addEventListener('resize', syncControls);
syncControls();
