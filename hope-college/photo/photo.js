for (const comparison of document.querySelectorAll('.compare')) {
  const slider = comparison.querySelector('input[type="range"]');
  const imagePair = comparison.querySelector('.image-pair');
  function update() {
    imagePair.style.setProperty('--split', `${slider.value}%`);
    slider.setAttribute('aria-valuetext', `${slider.value}% source, ${100 - Number(slider.value)}% edited`);
  }
  slider.addEventListener('input', update);
  update();
}
