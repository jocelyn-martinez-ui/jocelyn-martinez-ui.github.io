(() => {
const motion=document.querySelector('#motion-toggle'), mark=document.querySelector('.motion-mark');
const preference=matchMedia('(prefers-reduced-motion: reduce)');
function syncMotion(){
  mark.classList.remove('is-playing');
  motion.setAttribute('aria-pressed','false');
  motion.disabled=preference.matches;
  motion.textContent=preference.matches?'Motion reduced':'Play motion study';
}
syncMotion();
preference.addEventListener('change',syncMotion);
motion.addEventListener('click',()=>{const on=motion.getAttribute('aria-pressed')!=='true';motion.setAttribute('aria-pressed',on);motion.textContent=on?'Pause motion study':'Play motion study';mark.classList.toggle('is-playing',on);});
const select=document.querySelector('#sample-add');select.addEventListener('click',()=>{const on=select.getAttribute('aria-pressed')!=='true';select.setAttribute('aria-pressed',on);select.classList.toggle('added',on);select.classList.toggle('primary',!on);select.textContent=on?'✓ In my plan · Remove':'+ Add to my plan';document.querySelector('#specimen-status').textContent=on?'Selected state: a label and checkmark reinforce the colour change.':'Default state restored. This specimen does not modify your festival plan.';});
document.querySelector('#sample-loading').addEventListener('click',e=>{const b=e.target;b.disabled=true;b.classList.add('loading-preview');b.setAttribute('aria-busy','true');b.textContent='Loading programme';document.querySelector('#specimen-status').textContent='Illustrative asynchronous loading state. The working sample programme is local and loads immediately.';setTimeout(()=>{b.disabled=false;b.classList.remove('loading-preview');b.removeAttribute('aria-busy');b.textContent='Preview loading state';document.querySelector('#specimen-status').textContent='Loading preview complete. A live service would also need retry and cached-content states.';},1500);});
})();
