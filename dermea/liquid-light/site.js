'use strict';

const bagKey = 'dermea.liquid-light.bag.v2';
const legacyKey = 'dermea.liquid-light.bag.v1';
const maximum = 99;
const products = {
  serum: {name: 'Barrier Restore Concentrate', size: '30 mL', type: 'Hydration serum', price: 86, image: 'petal/concentrate-720.webp'},
  cream: {name: 'Barrier Restore Cream', size: '50 mL', type: 'Daily face cream', price: 68, image: 'petal/cream-720.webp'}
};
const activeSku = document.body.dataset.sku || 'serum';
const price = products[activeSku].price;
const bag = document.getElementById('bag');
const bagBody = document.getElementById('bag-body');
const statusLine = document.getElementById('bag-status');
const currency = value => '$' + value.toLocaleString('en-US');
let selectedQuantity = 1;
let storageAvailable = true;
let items = {serum: 0, cream: 0};
let receipt = {};
let bagView = 'items';

function quantity(value) {
  return Number.isInteger(value) ? Math.max(0, Math.min(maximum, value)) : 0;
}

function readBag() {
  if (!storageAvailable) return {...items};
  try {
    const saved = localStorage.getItem(bagKey);
    if (saved === null) return {serum: quantity(Number(localStorage.getItem(legacyKey))), cream: 0};
    const parsed = JSON.parse(saved);
    return {serum: quantity(parsed?.serum), cream: quantity(parsed?.cream)};
  } catch { return {...items}; }
}

function updateCounts() {
  for (const count of document.querySelectorAll('[data-bag-count]')) count.textContent = items.serum + items.cream;
}

function writeBag(next) {
  items = next;
  try {
    localStorage.setItem(bagKey, JSON.stringify(items));
    localStorage.removeItem(legacyKey);
  } catch { storageAvailable = false; }
  updateCounts();
}

function lines(order) {
  return Object.keys(products).filter(key => order[key] > 0);
}

function subtotal(order) {
  return lines(order).reduce((sum, key) => sum + order[key] * products[key].price, 0);
}

function orderSummary(order) {
  return lines(order).map(key => {
    const product = products[key];
    return `<p>${order[key]} × ${product.name}, ${product.size}</p>`;
  }).join('') + `<div class="bag-summary"><span>Total</span><strong>${currency(subtotal(order))} USD</strong></div>`;
}

function itemRow(key) {
  const product = products[key];
  const count = items[key];
  return `<div class="bag-line" data-item="${key}"><img src="${product.image}" alt="${product.name}"><div>
    <p class="eyebrow">${product.type}</p><h3>${product.name}</h3><p>${product.size} · ${currency(product.price)} each</p>
    <div class="bag-controls"><div class="quantity" role="group" aria-label="${product.name} quantity">
    <button type="button" data-action="decrease" aria-label="Decrease ${product.name} quantity" ${count === 1 ? 'disabled' : ''}>−</button>
    <span data-number>${count}</span><button type="button" data-action="increase" aria-label="Increase ${product.name} quantity" ${count === maximum ? 'disabled' : ''}>+</button></div>
    <button class="remove-item" data-action="remove" aria-label="Remove ${product.name}">Remove</button></div></div></div>`;
}

function drawBag() {
  if (bagView === 'complete') {
    const followUp = receipt.serum ? '<a class="text-link" href="assets/case/email/first-use.html">Preview the serum first-use email</a>' : '<a class="text-link" href="cream.html">Explore the cream ritual</a>';
    bagBody.innerHTML = `<div class="confirm-copy"><p class="eyebrow">Concept checkout</p><h3>Demo order complete.</h3>${orderSummary(receipt)}<p>Your demonstration is complete. No payment was taken.</p><p>${followUp}</p><button class="button" data-close>Continue exploring</button></div>`;
    return;
  }
  if (!lines(items).length) {
    bagView = 'items';
    bagBody.innerHTML = '<div class="bag-empty"><h3>Your bag is empty.</h3><p>Discover the two pieces in the Barrier Restore collection.</p><a class="button" href="index.html#collection">Explore the collection</a></div>';
    return;
  }
  if (bagView === 'review') {
    bagBody.innerHTML = `<div class="confirm-copy"><p class="eyebrow">Concept checkout</p><h3>Review your order.</h3>${orderSummary(items)}</div><div class="bag-actions"><p>Illustrative prices. This demonstration collects no payment or delivery details.</p><button class="button" data-action="confirm">Complete demo order</button><button class="subtle-link" data-action="back">Return to bag</button></div>`;
    return;
  }
  bagBody.innerHTML = lines(items).map(itemRow).join('') + `<div class="bag-summary"><span>Subtotal</span><strong>${currency(subtotal(items))} USD</strong></div><div class="bag-actions"><button class="button" data-action="review">Review demo order</button><p>Illustrative prices · Portfolio checkout</p><button class="subtle-link" data-close>Continue exploring</button></div>`;
}

function openDialog(id) {
  const dialog = document.getElementById(id);
  if (id === 'bag') {
    items = readBag();
    bagView = 'items';
    statusLine.textContent = '';
    updateCounts();
    drawBag();
  }
  if (dialog && !dialog.open) dialog.showModal();
}

document.addEventListener('click', event => {
  const navigationLink = event.target.closest('dialog a[href]');
  if (navigationLink && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) navigationLink.closest('dialog').close();
  const close = event.target.closest('[data-close]');
  if (close) { close.closest('dialog').close(); return; }
  const trigger = event.target.closest('[data-open]');
  if (trigger) { openDialog(trigger.dataset.open); return; }
  const photo = event.target.closest('[data-photo]');
  if (photo) {
    const full = document.getElementById('photo-full');
    full.src = photo.dataset.photoSrc || 'assets/' + photo.dataset.photo + '.webp';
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
  const displayed = items;
  items = readBag();
  const key = button.closest('[data-item]')?.dataset.item;
  let focusSelector;
  if (key && ['increase', 'decrease', 'remove'].includes(action)) {
    const count = action === 'remove' || !items[key] ? 0 : Math.max(1, quantity(items[key] + (action === 'increase' ? 1 : -1)));
    writeBag({...items, [key]: count});
    statusLine.textContent = products[key].name + (count ? ', quantity ' + count : ' removed') + '. Subtotal ' + currency(subtotal(items)) + '.';
    const next = count <= 1 ? 'increase' : count === maximum ? 'decrease' : action;
    focusSelector = '[data-item="' + key + '"] [data-action="' + next + '"]';
  } else if (action === 'review' || action === 'back') {
    bagView = action === 'review' ? 'review' : 'items';
    focusSelector = action === 'review' ? '[data-action="confirm"]' : '[data-action="review"]';
  } else if (action === 'confirm' && lines(items).length) {
    if (Object.keys(products).some(sku => displayed[sku] !== items[sku])) {
      statusLine.textContent = 'Your bag changed. Review the updated total.';
      focusSelector = '[data-action="confirm"]';
    } else {
      receipt = {...items};
      writeBag({serum: 0, cream: 0});
      bagView = 'complete';
      statusLine.textContent = 'Demo order complete.';
      focusSelector = '[data-close]';
    }
  }
  drawBag();
  (bagBody.querySelector(focusSelector || 'button') || bagBody.querySelector('a, button:not(:disabled)'))?.focus();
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
    const requested = previous[activeSku] + selectedQuantity;
    writeBag({...previous, [activeSku]: quantity(requested)});
    openDialog('bag');
    statusLine.textContent = requested > maximum ? 'Maximum of 99 units per product.' : 'Added to bag.';
    if (requested > maximum) {
      const note = document.createElement('p');
      note.textContent = statusLine.textContent;
      bagBody.prepend(note);
    }
  });
  document.querySelectorAll('[data-gallery]').forEach(button => {
    button.addEventListener('click', () => {
      const image = document.getElementById('product-image');
      image.width = Number(button.dataset.width);
      image.height = Number(button.dataset.height);
      image.srcset = button.dataset.srcset;
      image.src = button.dataset.src;
      image.alt = button.dataset.alt;
      document.getElementById('gallery-caption').textContent = button.textContent.trim();
      const zoom = image.parentElement.querySelector('[data-photo]');
      zoom.dataset.photo = button.dataset.gallery;
      zoom.dataset.photoSrc = button.dataset.src;
      zoom.dataset.caption = button.dataset.alt;
      document.querySelectorAll('[data-gallery]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
    });
  });

  function showCartonFromLink() {
    if (location.hash !== '#inside-the-carton' && location.hash !== '#carton-view') return;
    document.getElementById('carton-view')?.click();
    if (location.hash === '#inside-the-carton') document.getElementById('inside-the-carton')?.setAttribute('open', '');
  }
  const cartonLink = document.querySelector('#inside-the-carton a');
  cartonLink?.addEventListener('click', () => {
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

items = readBag();
updateCounts();
window.addEventListener('storage', event => {
  if (![bagKey, legacyKey, null].includes(event.key)) return;
  items = readBag();
  updateCounts();
  if (bag.open && bagView !== 'complete') {
    const focused = document.activeElement;
    const action = focused?.dataset.action;
    const key = focused?.closest('[data-item]')?.dataset.item;
    const restoreFocus = bagBody.contains(focused);
    drawBag();
    if (restoreFocus) {
      const matching = action && bagBody.querySelector((key ? '[data-item="' + key + '"] ' : '') + '[data-action="' + action + '"]:not(:disabled)');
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
