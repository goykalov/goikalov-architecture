'use strict';
(() => {
  const siteRoot = new URL("./", document.currentScript.src);
  // Retain links shared before the project pages had permanent URLs.
  const legacy = location.hash.match(/^#project\/(nalichnik|chamya|hemiun|garnet|koporye)$/);
  if (legacy) return location.replace(new URL('work/' + legacy[1] + '/', siteRoot));
  if (['#projects','#compare','#drawings'].includes(location.hash)) {
    return location.replace(new URL(location.hash === '#drawings' ? 'drawings/' : 'work/', siteRoot));
  }
  const header = document.querySelector('.top');
  const menu = document.getElementById('menu');
  const toggle = document.getElementById('menu-switch');
  const ru = document.documentElement.lang === 'ru';
  const setMenu = open => {
    toggle.setAttribute('aria-expanded', String(open));
    toggle.firstChild.textContent = ru ? (open ? 'Закрыть ' : 'Меню ') : (open ? 'Close ' : 'Menu ');
    menu.classList.toggle('open',open);
  };
  header.classList.add('menu-ready');
  toggle.hidden = false;
  toggle.addEventListener('click', () => {
    const open = !menu.classList.contains('open');
    setMenu(open);
    if (open) menu.querySelector('a').focus({preventScroll:true});
  });
  document.addEventListener('click', e => {
    if (!toggle.contains(e.target) && menu.classList.contains('open')) setMenu(false);
  });
  document.addEventListener('focusin', e => {
    if (!header.contains(e.target) && menu.classList.contains('open')) setMenu(false);
  });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.classList.contains('open')) {
      setMenu(false);
      toggle.focus({preventScroll:true});
    }
  });
  matchMedia('(max-width: 700px)').addEventListener?.('change',()=>setMenu(false));
  const touchNavigation = (target,step) => {
    let point=null, blockUntil=0;
    target.addEventListener('touchstart', e => {
      point=e.touches.length===1 && !e.target.closest('video') ? e.touches[0] : null;
    },{passive:true});
    target.addEventListener('touchcancel',()=>point=null,{passive:true});
    target.addEventListener('touchend', e=>{
      if(!point || e.touches.length) return;
      const dx=e.changedTouches[0].clientX-point.clientX;
      const dy=e.changedTouches[0].clientY-point.clientY;
      point=null;
      if(Math.abs(dx)>45 && Math.abs(dx)>Math.abs(dy)*1.6){
        blockUntil=performance.now()+400;
        step(dx>0?-1:1);
      }
    },{passive:true});
    target.addEventListener('click', e=>{
      if(performance.now()<blockUntil) e.preventDefault();
    }, true);
  };
  const viewport=document.querySelector('.stage-view');
  if (viewport) {
    const selectors=[...document.querySelectorAll('.thumb')];
    const slides=[viewport.firstElementChild, ...Array.from(document.querySelectorAll('.stage template'),t=>t.content.firstElementChild)];
    // The looping print film belongs to the first spread only.
    const film=document.getElementById('hero-video');
    const reduced=matchMedia('(prefers-reduced-motion: reduce)');
    let autoPlay=!reduced.matches && !navigator.connection?.saveData;
    let inFrame=false, userPaused=false, programPause=false;
    const syncFilm=()=>{
      if (!film) return;
      if (!film.isConnected || !inFrame || document.hidden || menu.classList.contains('open')) {
        if (!film.paused) {programPause=true;film.pause()}
      } else if (autoPlay && !userPaused && film.paused) {
        film.muted=true;
        const start=film.play();
        if(start)start.catch(()=>{});
      }
    };
    if(film){
      film.addEventListener('pause',()=>{
        if(!programPause && film.isConnected && !document.hidden && inFrame)userPaused=true;
        programPause=false;
      });
      film.addEventListener('play',()=>{userPaused=false});
      reduced.addEventListener?.('change',()=>{
        autoPlay=!reduced.matches && !navigator.connection?.saveData;
        if(!autoPlay && !film.paused){programPause=true;film.pause()}
        syncFilm();
      });
      document.addEventListener('visibilitychange',syncFilm);
      new MutationObserver(syncFilm).observe(menu,{attributes:true,attributeFilter:['class']});
      if('IntersectionObserver' in window){
        new IntersectionObserver(([entry])=>{inFrame=entry.isIntersecting;syncFilm()},{threshold:.03}).observe(film);
      }else{inFrame=true;syncFilm()}
    }
    let active=0, turn=0;
    async function show(index,moveFocus=false) {
      const currentTurn=++turn;
      const next = (index+slides.length)%slides.length;
      const control = selectors[next];
      if(moveFocus)control.focus({preventScroll:true});
      if(next===active) return;
      const slide=slides[next];
      // Move the node into this document before decoding it.
      if(slide.ownerDocument!==document) document.adoptNode(slide);
      const photos=[...slide.querySelectorAll('img')];
      const shown=matchMedia('(max-width:700px)').matches ? photos.slice(0,1) : photos;
      for(const img of shown) img.loading='eager';
      await Promise.all(shown.map(img=>img.decode?.().catch(()=>{})));
      if(turn!==currentTurn) return;
      const focused=viewport.contains(document.activeElement);
      selectors[active].setAttribute('aria-current','false');
      control.setAttribute('aria-current','true');
      viewport.replaceChildren(slide);
      syncFilm();
      slide.classList.add('is-new');
      if(focused)slide.querySelector('.cover-frame').focus({preventScroll:true});
      active=next;
      history.replaceState({...history.state, featured:active},'');
    }
    selectors.forEach((a,i)=>{
      a.setAttribute('role','button');
      a.addEventListener('click',e=>{
        if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey) return;
        e.preventDefault();
        if (i===active && selectors[i].getAttribute('aria-current')==='true') {
          turn++;
          location.assign(a.href);
        } else show(i);
      });
      a.addEventListener('keydown',e=>{if(e.key===' '){e.preventDefault();a.click()}});
    });
    document.querySelector('.stage').addEventListener('keydown',e=>{
      if(e.altKey||e.metaKey||e.ctrlKey||e.target.closest('video')) return;
      const offset= {ArrowRight:1,ArrowLeft:-1,Home:-active,End:slides.length-1-active}[e.key];
      if(typeof offset==='number'){
        e.preventDefault();
        show(active+offset,!!e.target.closest('.reel'));
      }
    });
    touchNavigation(viewport,d=>show(active+d));
    if(Number.isInteger(history.state?.featured)&&slides[history.state.featured])show(history.state.featured);
  }
  const definition=document.getElementById('definition');
  if (definition && location.hash==='#definition') definition.open=true;
  const level=document.getElementById('level');
  if(level){
    const graphic=level.closest('.branch-study');
    const levels=graphic.querySelectorAll('[data-level]');
    const count=graphic.querySelector('.branch-count');
    const n=graphic.querySelector('output');
    const update=()=>{
      const generation=level.valueAsNumber;
      const endpoints=3**generation;
      levels.forEach(s=>s.classList.toggle('dormant',Number(s.dataset.level)>generation));
      n.textContent=String(generation);
      count.textContent=endpoints===1?'1 stem':endpoints+' tips';
      level.setAttribute('aria-valuetext',generation+' iterations, '+count.textContent);
    };
    level.parentNode.hidden=false;
    level.addEventListener('input',update);
    update();
  }
  const pictures=[...document.querySelectorAll('.enlarge')];
  if (!pictures.length || typeof HTMLDialogElement==='undefined') return;
  const dialog=document.createElement('dialog');
  dialog.className='lightbox';
  dialog.setAttribute('aria-label','Image viewer');
  dialog.innerHTML='<div class="viewerbar"><div><button type="button" class="prev">Previous</button><button type="button" class="nextpic">Next</button><span class="counter"></span></div><button class="close" type="button" autofocus>Close</button></div><img alt=""><p aria-live="polite"></p>';
  document.body.append(dialog);
  const large=dialog.querySelector('img');
  let n=0;
  function showImage(i){
    n=(i+pictures.length)%pictures.length;
    const link=pictures[n];
    large.alt=link.dataset.title;
    large.src=link.href;
    dialog.querySelector('p').textContent=link.dataset.title;
    dialog.querySelector('.counter').textContent=(n+1)+' / '+pictures.length;
    if(!dialog.open)dialog.showModal();
  }
  pictures.forEach((link,i)=>link.addEventListener('click',e=>{
    if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||typeof dialog.showModal!=='function')return;
    e.preventDefault();
    showImage(i);
  }));
  dialog.querySelector('.prev').onclick=()=>showImage(n-1);
  dialog.querySelector('.nextpic').onclick=()=>showImage(n+1);
  dialog.querySelector('.close').onclick=()=>dialog.close();
  dialog.addEventListener('click',e=>{if(e.target===dialog)dialog.close()});
  dialog.addEventListener('keydown',e=>{
    if(e.key==='ArrowRight')showImage(n+1);
    if(e.key==='ArrowLeft')showImage(n-1);
  });
  dialog.addEventListener('close',()=>large.removeAttribute('src'));
  touchNavigation(large,d=>showImage(n+d));
})();
