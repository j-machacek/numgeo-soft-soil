// Author: Jan Machacek, jan-machacek@outlook.com
// Data files are plain JavaScript so that the local file:// build also works.
(() => {
  const byId = id => document.getElementById('ng-' + id);
  if (!byId('road')) return;
  const load = ready => {
    const script = document.createElement('script');
    script.src = 'benchmarks/tutorial25.js';
    script.onload = ready;
    document.head.appendChild(script);
  };
  load(() => {
    const rows = window.numgeoRoad;
    const field = byId('field'), state = byId('state'), play = byId('play');
    const stages = document.querySelector('.ng-stage');
    let timer;
    function stop() {
      clearInterval(timer);
      timer = null;
      play.textContent = 'Play';
    }
    function draw(i) {
      const [day, s, toe, probe, peak, reference, interpolated] = rows[i];
      const stage = day === 0 ? 'Initial' : day <= 1 ? 'First lift' : day <= 2 ? 'Pause' :
                    day <= 3 ? 'Second lift' : 'Consolidation';
      state.value = i;
      const title = 'Day ' + day.toFixed(3) + ' · ' + stage;
      byId('day').textContent = title;
      field.src = 'benchmarks/tutorial25/' + i + '.webp';
      field.alt = 'numgeo section at ' + title + '. Maximum excess pressure ' + peak.toFixed(2) + ' kPa.';
      byId('settle').textContent = s.toFixed(1) + ' mm';
      const reading = reference == null ? 'No sample' :
        (interpolated ? '≈ ' : '') + reference.toFixed(1) + ' mm';
      byId('road-ref').textContent = reading;
      state.setAttribute('aria-valuetext', title + ', centre settlement in numgeo ' +
        s.toFixed(1) + ' mm, PLAXIS 3D ' + reading);
      byId('toe').textContent = toe.toFixed(1) + ' mm';
      byId('probe').textContent = probe.toFixed(2) + ' kPa';
      byId('max').textContent = peak.toFixed(2) + ' kPa';
      for (const b of stages.querySelectorAll('button')) {
        b.setAttribute('aria-pressed', Number(b.dataset.frame) === i);
      }
    }
    play.onclick = () => {
      if (timer) return stop();
      if (+state.value === rows.length - 1) draw(0);
      play.textContent = 'Pause';
      timer = setInterval(() => {
        draw(+state.value + 1);
        if (+state.value === rows.length - 1) stop();
      }, 175);
    };
    stages.querySelectorAll('button').forEach(button => {
      button.onclick = () => { stop(); draw(Number(button.dataset.frame)); };
    });
    state.oninput = () => { stop(); draw(Number(state.value)); };
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    draw(Number(state.value));
    stages.hidden = state.hidden = play.hidden = false;
  });
})();
