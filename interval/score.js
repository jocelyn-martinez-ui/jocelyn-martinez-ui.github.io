/* A score is a function of one phase value. Playback and manual scrubbing
   use the same drawing, including when motion is reduced. */
(() => {
  const field = document.querySelector('#field');
  const keys = [...document.querySelectorAll('.keys button')];
  const phase = document.querySelector('#phase');
  const play = document.querySelector('#play');
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const descriptions = [
    'Hold a single point in an otherwise empty field.',
    'Repeat the mark at a measured distance.',
    'Leave two beats unplayed. Keep their places.',
    'Double the diameter every two beats.',
    'Let the edge of a single mark travel outwards.',
    'Keep two marks equal. Change only the time between them.',
    'Remove a circle from a field of identical points.'
  ];
  let choice = 4, animation = 0, last = 0;
  const dots = [];
  function draw(position) {
    // A short rest at each end of the eight-second cycle.
    const t = (1 - Math.cos(Math.PI * 2 * Math.max(0, Math.min(1, (position - .08) / .84)))) / 2;
    let count = 0;
    function point(x, y, r, ring = false, signal = false) {
      let circle = dots[count++];
      if (!circle) {
        circle = document.createElementNS(field.namespaceURI, 'circle');
        dots.push(circle);
        field.append(circle);
        circle.setAttribute('fill', ring ? 'none' : signal ? '#d9f44c' : '#f2efe8');
        if (ring) {
          circle.setAttribute('stroke','#f2efe8');
          circle.setAttribute('stroke-width','1.6');
        }
      }
      circle.setAttribute('cx',x);
      circle.setAttribute('cy',y);
      circle.setAttribute('r',r);
    }
    if (choice === 0) point(400,245,13+t*100);
    if (choice === 1 || choice === 2) {
      for (let i = -5; i <= 5; i++) {
        if (choice === 2 && (i === 0 || i === 1)) continue;
        point(400+i*(37+32*t),245,14);
      }
    }
    if (choice === 3) {
      let x = 58;
      for (let i = 0; i < 11; i++) {
        const r = 2.45 * 2 ** (i / 2);
        point(x+r,245,r);
        x += 2*r+9+t*12;
      }
    }
    if (choice === 4) {
      for (let i = 1; i <= 40; i++) {
        const u = i/40;
        point(310+128*u*t,300-55*u*t,20+(110+97*t)*u**1.36,true);
      }
      point(310,300,12,false,true);
    }
    if (choice === 5) {
      const distance = 55+239*t;
      point(400-distance,245,44);
      point(400+distance,245,44);
    }
    if (choice === 6) {
      for (let x = 55; x <= 745; x += 30) {
        for (let y = 35; y <= 455; y += 30) {
          const d = Math.hypot(x-400,y-245);
          point(x,y,Math.min(11,Math.max(0,d-38-112*t)));
        }
      }
    }
  }
  function select(index) {
    choice = index;
    field.replaceChildren();
    dots.length = 0;
    keys.forEach((button,i) => button.setAttribute('aria-pressed',i === choice));
    field.setAttribute('aria-label',keys[index].textContent+'. '+descriptions[index]);
    document.querySelector('#explain').textContent = descriptions[index];
    draw(phase.value/100);
  }
  function stop() {
    cancelAnimationFrame(animation);
    animation = 0;
    play.textContent = reduced.matches ? 'Next phase' : 'Play score';
  }
  function tick(now) {
    if (now-last >= 1000/30) {
      const value = (Number(phase.value) + (now-last)/80) % 100;
      phase.value = value;
      draw(value/100);
      last = now;
    }
    animation = requestAnimationFrame(tick);
  }
  phase.step = '0.01';
  phase.addEventListener('input',() => {stop(); draw(phase.value/100);});
  phase.addEventListener('keydown',event => {
    if (!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key)) return;
    event.preventDefault();
    phase.value = Number(phase.value) + (['ArrowLeft','ArrowDown'].includes(event.key) ? -5 : 5);
    stop(); draw(phase.value/100);
  });
  play.addEventListener('click',() => {
    if (reduced.matches) {
      phase.value = (Number(phase.value)+20)%100;
      draw(phase.value/100);
    } else if (animation) stop();
    else {
      play.textContent = 'Pause score';
      last = performance.now();
      animation = requestAnimationFrame(tick);
    }
  });
  keys.forEach((button,i) => button.addEventListener('click',() => select(i)));
  reduced.addEventListener('change',stop);
  document.addEventListener('visibilitychange',() => {if (document.hidden) stop();});
  new IntersectionObserver(([entry]) => { if (!entry.isIntersecting) stop(); }).observe(field);
  stop();
  select(choice);
  const value = document.querySelector('[data-break-value]');
  new MutationObserver(() => {
    document.querySelector('.gap i').style.width = (Number(value.textContent)/45*100)+'%';
  }).observe(value,{childList:true});
})();
