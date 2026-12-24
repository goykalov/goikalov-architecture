(() => {
  const page = document.getElementById('um');
  if (!page) return;
  const one = q => page.querySelector(q);
  const many = q => Array.from(page.querySelectorAll(q));
  function group(attr, update) {
    const buttons = many('[data-'+attr+']');
    function choose(key) {
      buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset[attr] === key)));
      update(key);
    }
    buttons.forEach(b => b.addEventListener('click', () => choose(b.dataset[attr])));
    choose(buttons.find(b => b.getAttribute('aria-pressed') === 'true').dataset[attr]);
  }
  const brief=one('.um-brief > p');
  const question=brief.textContent;
  group('setting', key => {
    brief.textContent=key==='2'?'FLUX.2 Klein 4B used the revised model as an image reference. The piers remain visible, but the trees and facades change. Dimensions below refer to the model.':question;
    page.dataset.phase=key;
    many('figure[data-phase]').forEach(f=>{
      f.classList.toggle('um-show',f.dataset.phase===key);
      f.setAttribute('aria-hidden',String(f.dataset.phase!==key));
    });
    one('#um-dim').textContent=key!=='0'?'18 m':'12 m';
    one('.um-plan svg').setAttribute('aria-label',key!=='0'?
      'Revision. Block B shifts west, leaving 18 metres at the quay.':
      'Original plan with 12 metres between blocks B and D.');
  });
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
    const source=flux?one('figure[data-phase="1"] img'):noDepth?one('[data-panel="sd_revision"] img'):null;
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
