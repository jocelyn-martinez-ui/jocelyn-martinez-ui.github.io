(() => {
  const spreads = [[1],[2,3],[4,5],[6,7],[8,9],[10,11],[12]];
  const $ = selector => document.querySelector(selector);
  const previous = $('#previous-spread'), next = $('#next-spread');
  const select = $('#page-select');
  let current = 0;

  function show() {
    const match = location.hash.match(/^#page-(\d+)$/);
    // Following a skip link or opening the text edition keeps the current spread.
    const requested = match ? Number(match[1]) : location.hash ? Number(select.value) : 1;
    const page = requested >= 1 && requested <= 12 ? requested : 1;
    current = spreads.findIndex(pages => pages.includes(page));
    document.querySelectorAll('[data-spread]').forEach((el,i) => el.hidden = i !== current);
    previous.disabled = current === 0;
    next.disabled = current === spreads.length-1;
    select.value = String(page);
    const pages = spreads[current];
    $('#reader-status').textContent = (pages.length===1?'Page ':'Pages ')+pages.join('–')+' / 12';
    if (location.hash === '#text-edition') {
      $('#text-edition details').open = true;
      $('#text-edition').scrollIntoView();
    }
  }
  previous.addEventListener('click', () => { if (current>0) location.hash = 'page-'+spreads[current-1][0]; });
  next.addEventListener('click', () => { if (current<spreads.length-1) location.hash = 'page-'+spreads[current+1][0]; });
  select.addEventListener('change', () => location.hash = 'page-'+select.value);
  window.addEventListener('hashchange',show);
  show();
})();
