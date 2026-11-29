(() => {
  'use strict';
  const triggers = document.querySelectorAll('[data-artwork]');
  if (!triggers.length || typeof HTMLDialogElement === 'undefined') return;
  const dialog = document.createElement('dialog');
  dialog.className = 'art-dialog';
  dialog.setAttribute('aria-labelledby', 'art-dialog-title');
  const toolbar = document.createElement('div');
  toolbar.className = 'dialog-toolbar';
  const title = document.createElement('h2');
  title.id = 'art-dialog-title';
  const close = document.createElement('button');
  close.type = 'button';
  close.textContent = 'Close artwork';
  const image = document.createElement('img');
  image.className = 'dialog-image';
  toolbar.append(title, close);
  dialog.append(toolbar, image);
  document.body.append(dialog);
  let opener;
  let previousOverflow;
  for (const trigger of triggers) {
    trigger.addEventListener('click', () => {
      opener = trigger;
      const thumbnail = trigger.querySelector('img');
      title.textContent = trigger.dataset.title || 'Artwork';
      image.src = trigger.dataset.artwork;
      image.alt = thumbnail ? thumbnail.alt : title.textContent;
      previousOverflow = document.body.style.overflow;
      document.body.style.overflow = 'hidden';
      dialog.showModal();
      close.focus();
    });
  }
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
  dialog.addEventListener('close', () => {
    document.body.style.overflow = previousOverflow || '';
    if (opener && opener.isConnected) opener.focus();
  });
})();
