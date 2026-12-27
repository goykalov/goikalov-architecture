'use strict';
(() => {
  const page = document.querySelector('.ba');
  if (!page) return;

  // Without JavaScript, the paired details and all three drawings remain on the page.
  const choices = (selector, select) => {
    const buttons = [...page.querySelectorAll(selector)];
    function activate(active) {
      buttons.forEach(b => b.setAttribute('aria-pressed',String(b===active)));
      select(active);
    }
    for (const b of buttons) b.addEventListener('click',()=>activate(b));
    activate(buttons.find(b=>b.getAttribute('aria-pressed')==='true'));
  };
  const views = page.querySelectorAll('.ba-feature figure');
  choices('[data-finish]', b=>{
    views.forEach(v=>v.hidden=v.dataset.plate!==b.dataset.finish);
  });
  page.querySelector('.ba-options').hidden=false;

  const experiment = page.querySelector('.ba-experiment');
  const sheets = [...experiment.querySelectorAll('.ba-sheet')];
  const routes = [...experiment.querySelectorAll('[data-route]')];
  choices('[data-choice]', b=>{
    routes.forEach(r=>r.hidden=r.dataset.route!==b.dataset.choice);
  });
  experiment.setAttribute('aria-live','polite');
  experiment.setAttribute('aria-atomic','true');
  for(const control of page.querySelectorAll('[data-toggle]')){
    control.addEventListener('click',()=>{
      const on=control.getAttribute('aria-pressed')!=='true';
      control.setAttribute('aria-pressed',String(on));
      if(control.dataset.toggle==='guides'){
        experiment.classList.toggle('ba-hide-guides',!on);
        return;
      }
      experiment.classList.toggle('ba-detail',on);
      for(const sheet of sheets){
        sheet.setAttribute('viewBox',on?sheet.dataset.detail:'0 0 850 800');
      }
    });
  }
  page.querySelector('.ba-control').hidden=false;
})();
