const studyLinks = Array.from(document.querySelectorAll('[data-study]'));
const plates = Array.from(document.querySelectorAll('.plates figure'));

function displayStudy(id) {
  const target = plates.find(plate => plate.id === id);
  if (!target) return;
  plates.forEach(plate => { plate.hidden = plate !== target; });
  studyLinks.forEach(link => {
    if (link.hash === '#' + id) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
}

displayStudy(plates.some(plate => '#' + plate.id === location.hash) ? location.hash.slice(1) : 'study-loop');
studyLinks.forEach(link => link.addEventListener('click', event => {
  if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  displayStudy(link.hash.slice(1));
}));
window.addEventListener('hashchange', () => displayStudy(location.hash.slice(1)));

const socialRail = document.getElementById('social-frames');
const frameNav = document.querySelector('.frame-nav');
const slides = Array.from(socialRail.children);
const frameStatus = document.getElementById('frame-status');
const frameButtons = Array.from(frameNav.querySelectorAll('button'));

function slideStops() {
  const first = slides[0].getBoundingClientRect().left;
  const end = socialRail.scrollWidth - socialRail.clientWidth;
  return slides.map(slide => Math.min(end, slide.getBoundingClientRect().left - first));
}

function currentSlide(stops) {
  return stops.reduce((closest, position, index) =>
    Math.abs(position - socialRail.scrollLeft) < Math.abs(stops[closest] - socialRail.scrollLeft) ? index : closest, 0);
}

function updateFrameNav() {
  const scrollable = socialRail.scrollWidth > socialRail.clientWidth + 2;
  frameNav.hidden = !scrollable;
  socialRail.tabIndex = scrollable ? 0 : -1;
  if (!scrollable) return;
  const selected = currentSlide(slideStops());
  frameStatus.textContent = (selected + 1) + ' / ' + slides.length;
  frameButtons[0].setAttribute('aria-disabled', String(selected === 0));
  frameButtons[1].setAttribute('aria-disabled', String(selected === slides.length - 1));
}

frameButtons.forEach(button => button.addEventListener('click', () => {
  if (button.getAttribute('aria-disabled') === 'true') return;
  const stops = slideStops();
  const next = currentSlide(stops) + Number(button.dataset.slide);
  socialRail.scrollTo({left: stops[next], behavior: 'instant'});
}));
socialRail.addEventListener('scroll', updateFrameNav, {passive: true});
window.addEventListener('resize', updateFrameNav);
updateFrameNav();

const film = document.getElementById('touch-film');
const cues = [...document.querySelectorAll('.film-cues li')];
function markChapter() {
  const current = cues.findLast(cue => film.currentTime + .015 >= Number(cue.dataset.start));
  for (const cue of cues) {
    const button = cue.querySelector('button');
    if (cue === current) button.setAttribute('aria-current', 'true');
    else button.removeAttribute('aria-current');
  }
}
for (const cue of cues) {
  const button = document.createElement('button');
  button.type = 'button';
  button.setAttribute('aria-controls', film.id);
  button.append(...cue.childNodes);
  cue.append(button);
  button.addEventListener('click', () => {
    const seek = () => { film.currentTime = Number(cue.dataset.start); };
    if (film.readyState >= 1) seek();
    else {
      film.addEventListener('loadedmetadata', seek, {once: true});
      film.load();
    }
  });
}
film.addEventListener('timeupdate', markChapter);
markChapter();
