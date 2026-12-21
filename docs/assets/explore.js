// Author: Jan Machacek, jan-machacek@outlook.com
// Data files are plain JavaScript so that the local file:// build also works.
(() => {
  const byId = id => document.getElementById('ng-' + id);
  const load = (name, ready) => {
    const script = document.createElement('script');
    script.src = 'benchmarks/' + name + '.js';
    script.onload = ready;
    document.head.appendChild(script);
  };
  if (byId('road')) load('tutorial25', () => {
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
      const [day, s, toe, probe, peak] = rows[i];
      const stage = day === 0 ? 'Initial' : day <= 1 ? 'First lift' : day <= 2 ? 'Pause' :
                    day <= 3 ? 'Second lift' : 'Consolidation';
      state.value = i;
      const title = 'Day ' + day.toFixed(3) + ' · ' + stage;
      byId('day').textContent = title;
      state.setAttribute('aria-valuetext', title);
      field.src = 'benchmarks/tutorial25/' + i + '.webp';
      field.alt = 'numgeo section at ' + title + '. Maximum excess pressure ' + peak.toFixed(2) + ' kPa.';
      byId('settle').textContent = s.toFixed(1) + ' mm';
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
  const panel = byId('lab');
  if (panel) load('paths', () => load('deformation', () => {
    const paths = window.numgeoPaths, selector = byId('case'), metric = byId('metric');
    const scale = byId('i'), svg = byId('curve'), shape = byId('specimen');
    const play = byId('animate'), physical = byId('true');
    let timer, magnification;
    function stop() {
      clearInterval(timer);
      timer = null;
      play.textContent = 'Play';
    }
    function specimen(index) {
      const [p0, rows] = window.numgeoDeformation[selector.value];
      const m = physical.checked ? 1 : magnification;
      const strain = rows[index];
      const [ex,ey,ez,g] = strain.map(value => m * value / 100);
      // Small-strain affine display with u_x = ex*x + gamma_xy*y.
      // Front, side and top project normal strains in all three directions.
      function project(x, y, z, k) {
        const px = 52 + 112*(x*(1+k*ex) + k*g*y) + 38*z*(1+k*ez);
        const py = 181 - 112*y*(1+k*ey) - 22*z*(1+k*ez);
        return px.toFixed(2)+','+py.toFixed(2);
      }
      const cube = [[0,0,0],[1,0,0],[1,1,0],[0,1,0],[0,0,1],[1,0,1],[1,1,1],[0,1,1]];
      const pts = (ids,k) => ids.map(j=>project(...cube[j], k)).join(' ');
      const faces = [[0,1,2,3],[1,5,6,2],[3,2,6,7]];
      const fill = ['#e4c69a','#bc9c78','#eee0ca'];
      let out = '<g stroke="#38354c" stroke-width="1.7" stroke-linejoin="round">';
      faces.forEach((face,i) => {
        out += '<polygon fill="'+fill[i]+'" points="'+pts(face,1)+'"/>';
      });
      out += '</g><g stroke="currentColor" fill="none" stroke-dasharray="4 4" stroke-width="1.5">';
      for (const f of faces) out += '<polygon points="'+pts(f,0)+'"/>';
      out += '</g><path stroke="currentColor" stroke-width="1.6" fill="none" d="M22 146v42h42 M18 152l4-7 4 7 M58 184l7 4-7 4"/>';
      out += '<g font-size="16"><text x="18" y="139">y</text><text x="71" y="193">x</text>';
      out += '<text x="124" text-anchor="middle" y="218">Deformation ×'+m+'</text></g>';
      shape.innerHTML = out;
      byId('pressure').textContent = 'Initial p′ = '+p0+' kPa';
      const readout = strain.map((v,k) => ['εxx','εyy','εzz','γxy'][k]+' = '+v.toFixed(3)+'%');
      byId('strain').textContent = readout.join('   ');
      shape.setAttribute('aria-label', 'SoilTest specimen. '+readout.join(', ')+'. Magnification '+m+'.');
    }
    const groups = {clay:'Clay', peat:'Peat', independent:'Held out', dilatant:'Dilatant',
      clayload:'Clay at low p′', peatload:'Peat at low p′', failure:'Yield crossings'};
    const names = {cd:'Drained triaxial', cu:'Undrained triaxial', dss:'Simple shear',
      is3:'Isotropic at 3 kPa', is10:'Isotropic at 10 kPa',
      ociso3:'OC isotropic at 3 kPa', ociso10:'OC isotropic at 10 kPa',
      ocx3:'OC confined at 3 kPa', ocx10:'OC confined at 10 kPa',
      od3:'Confined at 3 kPa', od10:'Confined at 10 kPa',
      sh3:'Shear at 3 kPa', sh10:'Shear at 10 kPa',
      un3:'Unload at 3 kPa', un10:'Unload at 10 kPa',
      te:'Triaxial extension', iso:'Isotropic compression', oed:'Confined compression',
      ocd:'Overconsolidated drained', oc:'Overconsolidated', unload:'Unloading',
      k0:'At-rest compression', comp:'Compression', ext:'Extension', mixed:'Mixed loading',
      true:'True triaxial', rotate:'Rotation', cycle:'Cyclic path', rotate1:'Rotation 1', rotate2:'Rotation 2'};
    for (const [prefix, label] of Object.entries(groups)) {
      const group = document.createElement('optgroup');
      group.label = label;
      for (const path of Object.keys(paths)) {
        const [family, code] = path.split('_');
        if (family !== prefix) continue;
        const option = new Option(label + ' · ' + (names[code] ? names[code] + ' (' + code + ')' : code), path);
        group.appendChild(option);
      }
      selector.appendChild(group);
    }
    selector.value = 'clay_cd';
    function render() {
      const a = paths[selector.value];
      const j = +metric.value, y = a[j], ref = a[j < 2 ? j + 2 : j + 1], n = y.length;
      const i = +scale.value - 1;
      specimen(i);
      const low = Math.min(...y, ...ref), high = Math.max(...y, ...ref);
      const pad = Math.max((high - low)*.08, .01);
      const x = t => 111 + 560*t/(n-1);
      const yp = v => 260 - 220*(v-low+pad)/(high-low+2*pad);
      const loc = (t,v) => x(t).toFixed(2) + ',' + yp(v).toFixed(2);
      let body = '<text x="110" y="23">kPa</text><text x="671" y="324" text-anchor="end">Increment</text>';
      for (let k = 0; k <= 4; k++) {
        const v = low-pad + (high-low+2*pad)*k/4;
        const t = Math.max(0, Math.round(n*k/4)-1);
        body += '<path d="M111 '+yp(v)+' h560" stroke="currentColor" opacity=".14"/>';
        body += '<text x="101" y="'+(yp(v)+6)+'" text-anchor="end">'+v.toFixed(high-low<2 ? 3 : 1)+'</text>';
        body += '<text x="'+x(t)+'" y="285" text-anchor="middle">'+(t+1)+'</text>';
      }
      body += '<polyline class="ng-stroke" stroke-width="3.6" fill="none" points="'+y.map((v,t) => loc(t,v)).join(' ')+'"/>';
      for (let t = 0; t < n; t += Math.max(1,Math.floor(n/18))) {
        body += '<path class="ng-symbol" stroke-width="2.4" d="M'+loc(t,ref[t])+' m0,-5 5,5 -5,5 -5,-5 z"/>';
      }
      body += '<path d="M'+x(i)+' 30V260" stroke="currentColor" stroke-dasharray="4 4"/>';
      body += '<circle class="ng-stroke" stroke-width="3" cx="'+x(i)+'" cy="'+yp(y[i])+'" r="7" fill="none"/>';
      svg.innerHTML = body;
      const value = v => v.toFixed(5) + ' kPa';
      byId('native').textContent = value(y[i]);
      byId('ref').textContent = value(ref[i]);
      byId('step').textContent = 'Increment ' + (i+1) + ' of ' + n;
      scale.setAttribute('aria-valuetext', (i+1)+', numgeo '+value(y[i])+', PLAXIS '+value(ref[i]));
    }
    function select() {
      stop();
      const a = paths[selector.value];
      const [, rows] = window.numgeoDeformation[selector.value];
      const extent = Math.max(...rows.map(([x,y,z,g]) =>
        Math.max(Math.abs(x)+Math.abs(g)+.34*Math.abs(z),Math.abs(y)+.2*Math.abs(z))));
      magnification = Math.max(1, Math.min(200, Math.floor(25 / extent)));
      const hasPW = a.length > 8;
      metric.querySelector('[value="8"]').disabled = !hasPW;
      if (!hasPW && metric.value === '8') metric.value = '1';
      scale.max = a[0].length;
      scale.value = scale.max;
      render();
    }
    selector.onchange = select;
    physical.onchange = metric.onchange = render;
    scale.oninput = () => { stop(); render(); };
    play.onclick = () => {
      if (timer) return stop();
      if (scale.value === scale.max) scale.value=1;
      render();
      play.textContent = 'Pause';
      timer = setInterval(() => {
        scale.value = +scale.value+1;
        render();
        if (scale.value === scale.max) stop();
      }, Math.max(38, 6000 / +scale.max));
    };
    document.addEventListener('visibilitychange', () => { if (document.hidden) stop(); });
    panel.hidden = false;
    select();
  }));
})();
