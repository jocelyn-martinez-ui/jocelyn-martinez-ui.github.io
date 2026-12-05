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
