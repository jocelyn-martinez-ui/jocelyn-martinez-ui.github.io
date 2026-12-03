(() => {
  const pages = JSON.parse(document.getElementById('journal-data').textContent);
  const picker = document.getElementById('page-select');
  const stage = document.getElementById('stage');
  const status = document.getElementById('status');
  const caption = document.getElementById('caption');
  const reading = document.getElementById('reading-link');
  const previous = document.getElementById('previous');
  const next = document.getElementById('next');
  const smallScreen = window.matchMedia('(max-width: 720px)');
  function currentPage() {
    const match = /^#page-(\d+)$/.exec(window.location.hash);
    const value = match ? Number(match[1]) : 1;
    return value >= 1 && value <= pages.length ? value : 1;
  }
  function firstPage(page) {
    return smallScreen.matches || page === 1 || page === pages.length ? page : page - (page % 2);
  }
  function go(page) {
    const target = '#page-' + page;
    if (location.hash !== target) location.hash = target;
    else render();
  }
  function render() {
    const requested = currentPage(), first = firstPage(requested);
    const pair = !smallScreen.matches && first > 1 && first < pages.length;
    const visible = pages.slice(first - 1, first + (pair ? 1 : 0));
    stage.classList.toggle('double', pair);
    stage.replaceChildren(...visible.map((item) => {
      const img = document.createElement('img');
      img.src = 'pages/' + String(item.n).padStart(2, '0') + '.webp';
      img.alt = item.alt;
      img.width = 777;
      img.height = 1102;
      return img;
    }));
    picker.value = String(requested);
    status.textContent = pair ? 'Pages ' + first + '–' + (first + 1) + ' of 24' : 'Page ' + first + ' of 24';
    caption.textContent = visible.map(item => item.title).join(' / ');
    reading.href = 'transcript.html#page-' + requested;
    previous.disabled = first <= 1;
    next.disabled = first >= pages.length;
  }
  function turn(forward) {
    const first = firstPage(currentPage());
    const page = forward ? (smallScreen.matches || first === 1 ? first+1 : first+2)
      : (smallScreen.matches ? first-1 : Math.max(1, first-2));
    if (page >= 1 && page <= pages.length) go(page);
  }
  previous.addEventListener('click', () => turn(false));
  next.addEventListener('click', () => turn(true));
  picker.addEventListener('change', () => go(Number(picker.value)));
  stage.addEventListener('keydown', (event) => {
    if (!['ArrowLeft','ArrowRight'].includes(event.key)) return;
    event.preventDefault(); turn(event.key==='ArrowRight');
  });
  window.addEventListener('hashchange', render);
  smallScreen.addEventListener('change', render);
  render();
})();
