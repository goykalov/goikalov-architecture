(() => {
  const page = document.getElementById('um');
  if (!page) return;
  const one = q => page.querySelector(q);
  const many = q => Array.from(page.querySelectorAll(q));
  const orbit = one('.um-orbit');
  const orbitButton = one('button[data-layer="orbit"]');
  let model, loading;
  function group(attr, update, initial) {
    const buttons = many('[data-'+attr+']');
    function choose(key) {
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset[attr] === key)));
      update(key);
    }
    buttons.forEach(b => b.addEventListener('click', () => choose(b.dataset[attr])));
    choose(initial ?? buttons.find(b => b.getAttribute('aria-pressed') === 'true').dataset[attr]);
  }
  group('setting', width => {
    page.dataset.width=width;
    one('#um-dim').textContent=width+' m';
    many('[data-width]').forEach(el => {
      el.toggleAttribute('hidden',el.dataset.width!==width);
      el.setAttribute('aria-hidden',String(el.dataset.width!==width));
    });
    if (!orbit.hidden) model?.refresh();
  });
  group('map', mode => {
    const sheet=one('.map-sheet');
    sheet.dataset.mode=mode;
    sheet.hidden=mode==='image';
    one('.aerial').hidden=mode!=='image';
    const mapped=mode==='mapped';
    one('.harbour').setAttribute('aria-label', mapped
      ? 'OpenStreetMap outlines of halls 1, 2 and 3 at the former Lenexpo grounds.'
      : 'Four proposed blocks on the footprints of halls 1 and 2 with a passage to the quay. Hall 3 remains.');
  });
  one('#um-middle').addEventListener('click', () => {
    one('button[data-layer="photo"]').click();
    one('[data-setting="15"]').click();
  });
  many('[data-setting]').forEach((btn,i,all) => btn.addEventListener('keydown', e => {
    const pos={ArrowLeft:i-1, ArrowRight:i+1, Home:0, End:all.length-1}[e.key];
    if(pos===undefined) return;
    e.preventDefault();
    const next=all[Math.max(0,Math.min(pos,all.length-1))];
    next.focus();
    next.click();
  }));
  // Start in 3D. Preserve the street study for direct links and as the static fallback.
  orbitButton.hidden = false;
  group('layer', async mode => {
    page.dataset.layer = mode;
    orbit.hidden = mode !== 'orbit';
    if (orbit.hidden) return;
    try {
      if (!model) {
        loading ??= import('./massing.js?v=3').then(m => m.mount(page));
        model = await loading;
      }
      if (!orbit.hidden) model.refresh();
    } catch (error) {
      loading = null;
      console.error('West Quay model unavailable', error);
      if (!orbit.hidden) {
        one('button[data-layer="photo"]').click();
        orbitButton.textContent = 'Retry 3D';
      }
    }
  }, location.hash === '#street' ? 'photo' : 'orbit');
  function openOrbit() {
    if (location.hash === '#3d') {
      if (orbit.hidden) orbitButton.click();
      one('.um-case').scrollIntoView();
    }
  }
  one('a[href="#3d"]').addEventListener('click', () => {
    if (location.hash === '#3d') openOrbit();
  });
  openOrbit();
  window.addEventListener('hashchange', openOrbit);

  // Use the same below-frame playback controls as the other portfolio films.
  const dialog = one('#quay-film');
  const link = one('.um-play');
  if (dialog && typeof dialog.showModal === 'function') {
    const film = dialog.querySelector('video');
    let previousHash = '';
    function showFilm() {
      if (dialog.open) return;
      dialog.showModal();
      if (!film.poster) film.poster = film.dataset.poster;
      film.muted = true;
      film.play()?.catch(() => { /* On low-power devices Play remains available. */ });
    }
    link.addEventListener('click', e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey || e.button !== 0) return;
      e.preventDefault();
      previousHash = location.hash === '#film' ? '' : location.hash;
      history.replaceState(history.state, '', '#film');
      showFilm();
    });
    dialog.querySelector('.um-close').addEventListener('click', () => dialog.close());
    dialog.addEventListener('click', e => { if (e.target === dialog) dialog.close(); });
    dialog.addEventListener('close', () => {
      film.pause();
      film.currentTime = 0;
      if (location.hash === '#film') {
        history.replaceState(history.state, '', location.pathname + location.search + previousHash);
        link.focus({preventScroll:true});
      }
    });
    function syncFilm() {
      if (location.hash === '#film') showFilm();
      else if (dialog.open) dialog.close();
    }
    window.addEventListener('hashchange', syncFilm);
    syncFilm();
  }
  many('.um-lens').forEach(box => {
    const slider=box.querySelector('input');
    const buttons=box.querySelectorAll('[data-split]');
    function sync(){
      const value=Number(slider.value);
      box.style.setProperty('--split',value+'%');
      box.dataset.edge=value===0?'left':value===100?'right':'inside';
      slider.setAttribute('aria-valuetext',value+'% model, '+(100-value)+'% visualisation');
      buttons.forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.split)===value)));
    }
    buttons.forEach(b=>b.addEventListener('click',()=>{slider.value=b.dataset.split;sync()}));
    slider.addEventListener('input',sync);
    sync();
  });
  group('camera', key => {
    many('[data-pair]').forEach(box => { box.hidden = box.dataset.pair !== key; });
  });
  // Keep old section links usable even when the heading now lives in a drawer.
  function openSection(){
    const section = document.getElementById(location.hash.slice(1));
    if (!section || !page.contains(section)) return;
    if (section.hasAttribute('data-pair')) one('[data-camera="' + section.dataset.pair + '"]').click();
    const details = section.closest('details.experiments');
    if (!details) return;
    details.open = true;
    section.scrollIntoView();
  }
  one('a[href="#view-graphs"]').addEventListener('click', () => {
    if (location.hash === '#view-graphs') openSection();
  });
  openSection();
  window.addEventListener('hashchange', openSection);

  const pic=one('.um-fixed img');
  const label=one('.um-fixed figcaption');
  const params=one('.um-readout p:last-child');
  const base={src:pic.getAttribute('src'),alt:pic.alt,label:label.textContent,params:params.textContent};
  const swipe=one('.um-swipe');
  const range=one('.um-wipe input');
  function move() {
    swipe.style.setProperty('--pos',range.value+'%');
    range.setAttribute('aria-valuetext',range.value+'% of the left view');
  }
  range.addEventListener('input',move);
  move();
  group('result', key=>{
    const flux=key==='flux_revision', noDepth=key==='sd_no_depth';
    const source=flux?one('.aerial .under'):noDepth?one('[data-panel="sd_revision"] img'):null;
    pic.src=source?source.getAttribute('src'):base.src;
    pic.alt=flux?'Revised model supplied to FLUX.2':noDepth?'Revised view at depth strength 0.92':base.alt;
    label.textContent=flux?'Revision   /   Model input':noDepth?'18 m   /   Depth strength 0.92':base.label;
    params.textContent=flux?'FLUX.2 Klein 4B · Seed 2407 · 4 steps · Euler · 512 × 384':base.params;
    many('[data-panel]').forEach(f=>{
      f.hidden=f.dataset.panel!==key;
      if(!f.hidden) one('#um-analysis').textContent=f.dataset.text;
    });
    const other=one('[data-panel]:not([hidden]) img');
    const left=one('.um-wipe .left'),right=one('.um-wipe .right');
    left.src=pic.getAttribute('src');
    left.alt=pic.alt;
    right.src=other.getAttribute('src');
    right.alt=other.alt;
    one('.um-swipe span:first-child').textContent=flux?'Model input':noDepth?'Depth 0.92':'Original';
    one('.um-swipe span:last-child').textContent=one('[data-result][aria-pressed="true"]').textContent;
    range.setAttribute('aria-label','Slide between '+left.alt+' and '+right.alt);
    swipe.hidden=false;
  });
  group('node', key=>many('[data-graph]').forEach(f=>{f.hidden=f.dataset.graph!==key;}));
})();
