(() => {
  'use strict';

  const editions = {
    dawn: {
      name: 'Dawn',
      flavour: 'Citrus & green tea',
      line: 'First light. Fresh page.',
      description: 'A bright beginning, with space for a fresh page and one clear intention.',
      question: 'What deserves your attention today?',
      image: 'assets/product-dawn.webp',
      alt: 'Dawn edition tea packaging, the first-light concept in the VERDANT HOUR collection'
    },
    noon: {
      name: 'Noon',
      flavour: 'Garden mint',
      line: 'A moment in the middle.',
      description: 'Pause between one thing and the next. Leave a little space around the middle of your day.',
      question: 'What can you make more room for?',
      image: 'assets/product-noon.webp',
      alt: 'Noon edition tea packaging, the garden-mint concept in the VERDANT HOUR collection'
    },
    dusk: {
      name: 'Dusk',
      flavour: 'Spiced rooibos',
      line: 'Close the day gently.',
      description: 'Set the day down one thought at a time. Keep what matters; let the rest wait.',
      question: 'What would you like to carry into tomorrow?',
      image: 'assets/product-dusk.webp',
      alt: 'Dusk edition tea packaging, the spiced-rooibos concept in the VERDANT HOUR collection'
    }
  };

  const buttons = Array.from(document.querySelectorAll('[data-variant]'));
  if (!buttons.length) return;

  const fields = {
    name: document.getElementById('edition-name'),
    flavour: document.getElementById('edition-flavour'),
    line: document.getElementById('edition-line'),
    description: document.getElementById('edition-description'),
    question: document.getElementById('edition-question')
  };
  const image = document.getElementById('edition-image');
  const imageCaption = document.getElementById('image-edition');
  const announcement = document.getElementById('edition-announcement');

  function selectEdition(key, updateUrl = false, announce = false) {
    const selected = Object.hasOwn(editions, key) ? key : 'dawn';
    const edition = editions[selected];
    document.body.dataset.edition = selected;
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.variant === selected)));
    Object.entries(fields).forEach(([field, element]) => { element.textContent = edition[field]; });
    image.src = edition.image;
    image.alt = edition.alt;
    imageCaption.textContent = edition.name + ' edition';
    if (announce) announcement.textContent = edition.name + ' selected. ' + edition.flavour + '. ' + edition.line;
    if (updateUrl) {
      const url = new URL(window.location.href);
      url.searchParams.set('edition', selected);
      window.history.replaceState(null, '', url);
    }
  }

  buttons.forEach((button, index) => {
    button.addEventListener('click', () => selectEdition(button.dataset.variant, true, true));
    button.addEventListener('keydown', event => {
      const next = {
        ArrowRight: (index + 1) % buttons.length,
        ArrowLeft: (index + buttons.length - 1) % buttons.length,
        Home: 0,
        End: buttons.length - 1
      }[event.key];
      if (next === undefined) return;
      event.preventDefault();
      buttons[next].focus();
      selectEdition(buttons[next].dataset.variant, true, true);
    });
  });

  function restoreEdition() {
    selectEdition(new URL(window.location.href).searchParams.get('edition'));
  }
  restoreEdition();
  window.addEventListener('popstate', restoreEdition);
})();
