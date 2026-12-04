(() => {
  const messages = JSON.parse(document.getElementById('mail-data').textContent);
  const frame = document.getElementById('email-frame');
  const readout = document.getElementById('readout');
  const smallSelect = document.getElementById('small-select');
  const buttons = Array.from(document.querySelectorAll('[data-width]'));
  const links = Array.from(document.querySelectorAll('[data-message]'));
  let current = messages[0];
  let requestedWidth = 600;
  let frameObserver;

  function measure() {
    const doc = frame.contentDocument;
    if (!doc || !doc.body || !doc.body.firstElementChild) return;
    const table = doc.body.querySelector('table');
    if (table) frame.style.height = Math.ceil(table.getBoundingClientRect().height + 1) + 'px';
    readout.textContent = frame.clientWidth + ' px wide · Browser preview for Robin, a fictional reader';
  }

  function attachMeasure() {
    if (frameObserver) frameObserver.disconnect();
    const doc = frame.contentDocument;
    if (!doc || !doc.body) return;
    const table = doc.body.querySelector('table');
    if (table && 'ResizeObserver' in window) {
      frameObserver = new ResizeObserver(measure);
      frameObserver.observe(table);
    }
    measure();
  }

  function setWidth(width) {
    requestedWidth = width;
    frame.style.width = 'min(100%, ' + requestedWidth + 'px)';
    buttons.forEach(button => button.setAttribute('aria-pressed', String(Number(button.dataset.width) === requestedWidth)));
    window.requestAnimationFrame(measure);
  }

  const platform = document.getElementById('platform');
  function setSourceLinks() {
    const mailchimp = platform.value === 'mailchimp';
    document.getElementById('source').href = mailchimp ? current.mailchimp_html : current.html;
    document.getElementById('plain').href = mailchimp ? current.mailchimp_text : current.text;
  }
  platform.addEventListener('change', setSourceLinks);

  function setMessage(slug, changeUrl) {
    const next = messages.find(item => item.slug === slug) || messages[0];
    const previous = current.slug;
    current = next;
    for (const key of ['stage','subject','preheader','audience','objective','eligibility','schedule','measurement']) {
      document.getElementById(key).textContent = next[key];
    }
    document.getElementById('selected').textContent = next.title;
    document.getElementById('open').href = next.preview;
    setSourceLinks();
    links.forEach(link => {
      if (link.dataset.message === next.slug) link.setAttribute('aria-current','page');
      else link.removeAttribute('aria-current');
    });
    smallSelect.value = next.slug;
    frame.title = next.title + ' — rendered email preview';
    if (frame.getAttribute('src') !== next.preview) frame.src = next.preview;
    if (changeUrl && next.slug !== previous) {
      if (window.location.protocol === 'file:') return;
      const url = new URL(window.location.href);
      url.searchParams.set('message', next.slug);
      window.history.pushState({},'',url);
    }
  }

  links.forEach(link => link.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.altKey || event.shiftKey || event.button !== 0) return;
    event.preventDefault();
    setMessage(link.dataset.message, true);
  }));
  smallSelect.addEventListener('change', () => setMessage(smallSelect.value, true));
  buttons.forEach(button => button.addEventListener('click', () => setWidth(Number(button.dataset.width))));
  window.addEventListener('popstate', () => setMessage(new URLSearchParams(window.location.search).get('message'), false));
  frame.addEventListener('load', attachMeasure);
  if ('ResizeObserver' in window) new ResizeObserver(measure).observe(frame.parentElement);
  else window.addEventListener('resize',measure);
  setMessage(new URLSearchParams(window.location.search).get('message'), false);
  attachMeasure();
})();
