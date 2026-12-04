(() => {
  'use strict';
  const editions = window.printEditions;
  if (!Array.isArray(editions) || !editions.length) return;
  const node = id => document.getElementById(id);
  const params = new URLSearchParams(location.search);
  let book = editions.find(entry => entry.slug === params.get('edition')) || editions[0];
  let mode = params.get('view') === 'page' ? 'page' : 'spread';
  const requestedPage = Number.parseInt(params.get('page'), 10);
  let page = Number.isInteger(requestedPage) ? requestedPage : (book === editions[0] ? 2 : 1);
  const dialog = node('zoom');
  let lastSheet;

  function pageGroups() {
    const count = book.pages.length;
    if (mode === 'page' || count <= 2) return Array.from({ length: count }, (_, n) => [n + 1]);
    const groups = [[1]];
    for (let start = 2; start <= count; start += 2) {
      groups.push(start === count ? [start] : [start, start + 1]);
    }
    return groups;
  }
  function imageFor(number) {
    return 'pages/' + book.slug + '-' + String(number).padStart(2, '0') + '.webp';
  }
  function openDetail(number, button) {
    if (!dialog.showModal) { window.open(imageFor(number), '_blank', 'noopener'); return; }
    lastSheet = button;
    node('zoom-title').textContent = book.name + ' · Page ' + number;
    node('zoom-image').src = imageFor(number);
    node('zoom-image').alt = book.pages[number - 1].alt;
    dialog.showModal();
    node('close-zoom').focus();
  }
  function makeSheet(number) {
    const pageData = book.pages[number - 1];
    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'sheet';
    button.setAttribute('aria-label', 'Enlarge page ' + number + ', ' + pageData.title);
    const img = document.createElement('img');
    img.src = imageFor(number);
    img.alt = pageData.alt;
    img.width = book.trim[0];
    img.height = book.trim[1];
    button.appendChild(img);
    button.addEventListener('click', () => openDetail(number, button));
    return button;
  }
  function transcript(number) {
    const data = book.pages[number - 1];
    const article = document.createElement('article');
    const heading = document.createElement('h3');
    heading.textContent = 'Page ' + number + ' · ' + data.title;
    article.appendChild(heading);
    for (const line of data.transcript.filter(line => line !== data.title && line !== data.tag.toUpperCase())) {
      const p = document.createElement('p');
      p.textContent = line;
      article.appendChild(p);
    }
    return article;
  }
  function selection() {
    const groups = pageGroups();
    const index = groups.findIndex(group => group.includes(page));
    return { groups, index: Math.max(0, index) };
  }
  function render() {
    page = Math.max(1, Math.min(page, book.pages.length));
    const { groups, index } = selection();
    const pages = groups[index];
    node('edition').value = book.slug;
    node('reader-title').textContent = book.name;
    node('description').textContent = book.description;
    node('spec').textContent = book.finish + ' · ' + book.pages.length + (book.pages.length === 1 ? ' page' : ' pages');
    node('proof').href = 'proofs/' + book.slug + '.pdf';
    node('proof').setAttribute('aria-label', 'Open ' + book.name + ' review PDF');
    node('prev').disabled = index === 0;
    node('next').disabled = index === groups.length - 1;
    node('spread').setAttribute('aria-pressed', String(mode === 'spread'));
    node('single').setAttribute('aria-pressed', String(mode === 'page'));
    node('position').textContent = (pages.length === 2 ? 'Pages ' : 'Page ') + pages.join('–') + ' of ' + book.pages.length;
    const stage = node('stage');
    stage.className = 'stage ' + (pages.length === 2 ? 'double' : 'single') + (book.trim[0] > book.trim[1] ? ' landscape' : '');
    stage.replaceChildren(...pages.map(makeSheet));
    node('transcript').replaceChildren(...pages.map(transcript));
    const url = new URL(location.href);
    url.searchParams.set('edition', book.slug);
    url.searchParams.set('page', String(page));
    url.searchParams.set('view', mode);
    history.replaceState(null, '', url);
  }
  function turn(direction) {
    const { groups, index } = selection();
    if (!groups[index + direction]) return;
    page = groups[index + direction][0];
    render();
  }
  node('edition').addEventListener('change', event => {
    book = editions.find(entry => entry.slug === event.target.value);
    page = 1;
    render();
  });
  node('prev').addEventListener('click', () => turn(-1));
  node('next').addEventListener('click', () => turn(1));
  node('single').addEventListener('click', () => { mode = 'page'; render(); });
  node('spread').addEventListener('click', () => { mode = 'spread'; render(); });
  node('close-zoom').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => { if (lastSheet) lastSheet.focus(); });
  dialog.addEventListener('click', event => { if (event.target === dialog) dialog.close(); });
  render();
})();
