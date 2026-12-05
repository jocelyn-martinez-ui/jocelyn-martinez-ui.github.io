'use strict';

const bagKey = 'dermea.liquid-light.bag.v1';
const price = 86;
const maximum = 99;
let selectedQuantity = 1;
let storedQuantity = 0;
let bagView = 'items';
let completedQuantity = 0;
const bag = document.getElementById('bag');
const bagBody = document.getElementById('bag-body');
const statusLine = document.getElementById('bag-status');
const currency = value => '$' + value.toLocaleString('en-US');

function readBag() {
  try {
    const value = Number(localStorage.getItem(bagKey));
    if (Number.isInteger(value)) return Math.max(0, Math.min(maximum, value));
  } catch (_) { /* The bag remains usable in memory. */ }
  return storedQuantity;
}

function writeBag(value) {
  storedQuantity = Math.max(0, Math.min(maximum, value));
  try { localStorage.setItem(bagKey, String(storedQuantity)); } catch (_) {}
  updateCounts();
}

function updateCounts() {
  document.querySelectorAll('[data-bag-count]').forEach(element => {
    element.textContent = storedQuantity;
  });
}

function showBagItems() {
  const quantity = storedQuantity;
  if (quantity === 0) {
    bagBody.innerHTML = '<div class="bag-empty"><p class="eyebrow">Shopping bag</p><h3>Your bag is empty.</h3><p>Explore the Barrier Restore Concentrate.</p><a class="button" href="product.html">Discover the concentrate</a></div>';
    return;
  }
  bagBody.innerHTML = `<div class="bag-line"><img src="assets/responsive/packshot-160.webp" srcset="assets/responsive/packshot-160.webp 160w, assets/responsive/packshot-320.webp 320w" sizes="(max-width:650px) 72px, 95px" alt="Barrier Restore Concentrate bottle"><div><p class="eyebrow">Hydration serum</p><h3>Barrier Restore Concentrate</h3><p>30 mL · ${currency(price)} each</p><div class="bag-controls"><div class="quantity" role="group" aria-label="Bag quantity"><button type="button" data-action="decrease" aria-label="Decrease bag quantity" ${quantity === 1 ? 'disabled' : ''}>−</button><span data-number aria-label="Quantity">${quantity}</span><button type="button" data-action="increase" aria-label="Increase bag quantity" ${quantity === maximum ? 'disabled' : ''}>+</button></div><button class="remove-item" data-action="remove">Remove</button></div></div></div>
    <div class="bag-summary"><span>Subtotal</span><strong>${currency(quantity * price)} USD</strong></div><div class="bag-actions"><button class="button" data-action="review">Review demo order</button><p>Portfolio checkout uses illustrative prices. No payment or delivery details are collected.</p><button class="subtle-link" data-close>Continue exploring</button></div>`;
}

function drawBag() {
  if (bagView === 'review' && storedQuantity > 0) {
    bagBody.innerHTML = `<div class="confirm-copy"><p class="eyebrow">Concept checkout</p><h3>Review your order.</h3><p>Barrier Restore Concentrate, 30 mL</p><div class="order-row"><span>${storedQuantity} × ${currency(price)}</span><strong>${currency(price * storedQuantity)} USD</strong></div></div><div class="bag-actions"><p>This demonstration creates a local confirmation. No charge or shipment will follow.</p><button class="button" data-action="confirm">Complete demo order</button><button class="subtle-link" data-action="back">Return to bag</button></div>`;
  } else if (bagView === 'complete') {
    bagBody.innerHTML = `<div class="confirm-copy"><p class="eyebrow">Concept checkout</p><h3>Demo order complete.</h3><p>${completedQuantity} × Barrier Restore Concentrate, 30 mL<br>Total ${currency(completedQuantity * price)} USD</p><p>Your demonstration is complete. No payment was taken.</p><p><a class="text-link" href="assets/case/email/first-use.html">Preview your first-use email</a></p><button class="button" data-close>Continue exploring</button></div>`;
  } else {
    bagView = 'items';
    showBagItems();
  }
}

function openDialog(id) {
  const dialog = document.getElementById(id);
  if (id === 'bag') {
    storedQuantity = readBag();
    bagView = 'items';
    statusLine.textContent = '';
    updateCounts();
    drawBag();
  }
  if (dialog && !dialog.open) dialog.showModal();
}

document.addEventListener('click', event => {
  const close = event.target.closest('[data-close]');
  if (close) { close.closest('dialog').close(); return; }
  const trigger = event.target.closest('[data-open]');
  if (trigger) { openDialog(trigger.dataset.open); return; }
  const photo = event.target.closest('[data-photo]');
  if (photo) {
    const full = document.getElementById('photo-full');
    full.src = 'assets/' + photo.dataset.photo + '.webp';
    const caption = photo.dataset.caption;
    full.alt = caption;
    document.getElementById('photo-caption').textContent = caption;
    openDialog('photo-dialog');
  }
});

document.querySelectorAll('dialog').forEach(dialog => {
  dialog.addEventListener('click', event => {
    if (event.target !== dialog) return;
    const bounds = dialog.getBoundingClientRect();
    if (event.clientX < bounds.left || event.clientX > bounds.right || event.clientY < bounds.top || event.clientY > bounds.bottom) dialog.close();
  });
});

bagBody.addEventListener('click', event => {
  const button = event.target.closest('[data-action]');
  if (!button) return;
  const action = button.dataset.action;
  const prior = readBag();
  let focusSelector = '';
  if (action === 'increase' || action === 'decrease') {
    writeBag(Math.max(1, prior + (action === 'increase' ? 1 : -1)));
    statusLine.textContent = 'Quantity ' + storedQuantity + '. Subtotal ' + currency(price * storedQuantity) + '.';
    const focusAction = storedQuantity === 1 ? 'increase' : storedQuantity === maximum ? 'decrease' : action;
    focusSelector = '[data-action="' + focusAction + '"]';
  } else if (action === 'remove') {
    writeBag(0);
    statusLine.textContent = 'Item removed. Your bag is empty.';
    focusSelector = '.bag-empty a';
  } else if (action === 'review' || action === 'back') {
    storedQuantity = prior;
    bagView = action === 'review' ? 'review' : 'items';
    focusSelector = action === 'review' ? '[data-action="confirm"]' : '[data-action="review"]';
  } else if (action === 'confirm' && prior > 0) {
    completedQuantity = prior;
    writeBag(0);
    bagView = 'complete';
    statusLine.textContent = 'Demo order complete.';
    focusSelector = '[data-close]';
  }
  drawBag();
  if (focusSelector) bagBody.querySelector(focusSelector)?.focus();
});

function showProductQuantity() {
  document.getElementById('qty').textContent = selectedQuantity;
  document.getElementById('qty-minus').disabled = selectedQuantity <= 1;
  document.getElementById('qty-plus').disabled = selectedQuantity >= maximum;
  document.getElementById('add-price').textContent = currency(price * selectedQuantity);
}

if (document.body.dataset.page === 'product') {
  document.getElementById('qty-minus').addEventListener('click', () => { selectedQuantity--; showProductQuantity(); });
  document.getElementById('qty-plus').addEventListener('click', () => { selectedQuantity++; showProductQuantity(); });
  document.getElementById('add-to-bag').addEventListener('click', () => {
    const previous = readBag();
    writeBag(previous + selectedQuantity);
    openDialog('bag');
    statusLine.textContent = storedQuantity < previous + selectedQuantity ? 'The bag holds a maximum of 99 bottles.' : 'Added to bag.';
    if (storedQuantity < previous + selectedQuantity) {
      const note = document.createElement('p');
      note.textContent = 'The bag holds a maximum of 99 bottles.';
      bagBody.prepend(note);
    }
  });
  document.querySelectorAll('[data-gallery]').forEach(button => {
    button.addEventListener('click', () => {
      const image = document.getElementById('product-image');
      image.width = Number(button.dataset.width);
      image.height = Number(button.dataset.height);
      image.srcset = button.dataset.srcset;
      image.src = 'assets/' + button.dataset.gallery + '.webp';
      image.alt = button.dataset.alt;
      document.getElementById('gallery-caption').textContent = button.textContent.trim();
      const zoom = image.parentElement.querySelector('[data-photo]');
      zoom.dataset.photo = button.dataset.gallery;
      zoom.dataset.caption = button.dataset.alt;
      document.querySelectorAll('[data-gallery]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    });
  });

  function showCartonFromLink() {
    if (location.hash !== '#inside-the-carton' && location.hash !== '#carton-view') return;
    document.getElementById('carton-view').click();
    if (location.hash === '#inside-the-carton') document.getElementById('inside-the-carton').open = true;
  }
  const cartonLink = document.querySelector('#inside-the-carton a');
  cartonLink.addEventListener('click', () => {
    if (location.hash === cartonLink.hash) showCartonFromLink();
  });
  window.addEventListener('hashchange', showCartonFromLink);
  showCartonFromLink();
}

if (document.body.dataset.page === 'atlas') {
  const panels = [...document.querySelectorAll('[data-study-panel]')];
  const links = [...document.querySelectorAll('[data-study-link]')];
  function selectStudy() {
    const id = location.hash.slice(1);
    const selected = panels.some(panel => panel.id === id) ? id : 'loop';
    panels.forEach(panel => { panel.hidden = panel.id !== selected; });
    links.forEach(link => {
      if (link.dataset.studyLink === selected) link.setAttribute('aria-current', 'true');
      else link.removeAttribute('aria-current');
    });
  }
  links.forEach(link => link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    if (location.hash !== link.hash) history.pushState(null, '', link.hash);
    selectStudy();
  }));
  window.addEventListener('hashchange', selectStudy);
  window.addEventListener('popstate', selectStudy);
  selectStudy();
}

storedQuantity = readBag();
updateCounts();
window.addEventListener('storage', event => {
  if (event.key !== bagKey && event.key !== null) return;
  storedQuantity = readBag();
  updateCounts();
  if (bag.open && bagView !== 'complete') {
    const focused = document.activeElement;
    const action = focused?.dataset.action;
    const restoreFocus = bagBody.contains(focused);
    drawBag();
    if (restoreFocus) {
      const matching = action && bagBody.querySelector('[data-action="' + action + '"]:not(:disabled)');
      (matching || bagBody.querySelector('a, button:not(:disabled)'))?.focus();
    }
  }
});

if (document.body.dataset.page === 'ritual') {
  const cards = [...document.querySelectorAll('.gesture-card')];
  const links = [...document.querySelectorAll('[data-gesture-link]')];
  function selectGesture() {
    const active = cards.find(card => '#' + card.id === location.hash) || cards[0];
    for (const card of cards) card.hidden = card !== active;
    for (const link of links) {
      if (link.hash === '#' + active.id) link.setAttribute('aria-current', 'step');
      else link.removeAttribute('aria-current');
    }
  }
  for (const link of links) {
    link.addEventListener('click', event => {
      if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      if (link.hash !== location.hash) history.pushState(null, '', link.hash);
      selectGesture();
    });
  }
  window.addEventListener('hashchange', selectGesture);
  selectGesture();
}
