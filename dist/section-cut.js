(() => {
  const main = document.querySelector('main');
  if (!main || !window.CSS?.supports('clip-path', 'inset(0px)') ||
      !CSS.supports('-webkit-text-stroke', '1px white')) return;

  const screen = document.createElement('div');
  screen.className = 'section-cut-screen';
  screen.setAttribute('aria-hidden', 'true');
  screen.innerHTML = '<div class="section-cut-line"></div>';
  document.body.append(screen);

  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'section-cut-toggle';
  toggle.hidden = true;
  const fine = document.querySelector('footer .fine');
  fine?.insertBefore(toggle, fine.lastElementChild);

  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  const visualViewport = window.visualViewport;
  const highContrast = matchMedia('(forced-colors: active)');
  let paused = false;
  try { paused = sessionStorage.getItem('section-cut-paused') === 'true'; } catch {}
  let headings = [], photos = [], visibleHeadings = [], visiblePhotos = [];
  let dirty = true, raf = 0, last = null, elapsed = 0, settleUntil = 0;
  try { elapsed = Number(sessionStorage.getItem('section-cut-clock')) || 0; } catch {}
  let viewportWidth = window.innerWidth, suspended = false;
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  const px = value => value.toFixed(2) + 'px';
  const setStyle = (node, name, value) => {
    if (node.style.getPropertyValue(name) !== value) node.style.setProperty(name, value);
  };

  function refresh() {
    headings = [...main.querySelectorAll('h1, h2')]
      .filter(heading => !heading.closest('.credits'))
      .map(heading => {
        // Keep each real link intact, including its focus ring and hit area.
        const host = heading.children.length === 1 && heading.firstElementChild.tagName === 'A'
          ? heading.firstElementChild : heading;
        if (!host.classList.contains('section-cut-type')) {
          const fill = document.createElement('span');
          fill.className = 'section-cut-fill';
          while (host.firstChild) fill.append(host.firstChild);
          const outline = fill.cloneNode(true);
          outline.className = 'section-cut-outline';
          outline.setAttribute('aria-hidden', 'true');
          outline.querySelectorAll('[id]').forEach(node => node.removeAttribute('id'));
          outline.querySelectorAll('a, button').forEach(node => node.setAttribute('tabindex', '-1'));
          host.classList.add('section-cut-type');
          host.append(fill, outline);
        }
        return host;
      });

    // Local overlays scroll with their photographs. No duplicate image downloads,
    // full-screen tint, video overlays, or changes to the interactive drawing field.
    photos = [...main.querySelectorAll('.portrait img, .cover-frame img, .side-frame img, .tile-image img, .enlarge img')]
      .map(image => {
        const host = image.parentElement;
        let shade = host.querySelector('.section-cut-photo');
        if (!shade) {
          shade = document.createElement('span');
          shade.className = 'section-cut-photo';
          shade.setAttribute('aria-hidden', 'true');
          host.classList.add('section-cut-photo-host');
          host.append(shade);
        }
        return { image, host, shade };
      });
    invalidate();
  }

  function measure() {
    viewportWidth = document.documentElement.clientWidth || window.innerWidth;
    const inView = node => {
      const rect = node.getBoundingClientRect();
      return rect.width > 0 && rect.height > 0 && rect.bottom >= -40 && rect.top <= window.innerHeight + 40;
    };
    visibleHeadings = headings.filter(inView).map(host=>({host,rect:host.getBoundingClientRect()}));
    visiblePhotos = photos.filter(({ host }) => inView(host)).map(photo => {
      const style = getComputedStyle(photo.image);
      const rect=photoGeometry({...photo, fit:style.objectFit,position:style.objectPosition.split(' ')});
      if (photo.shade.hidden === !!rect) photo.shade.hidden=!rect;
      return {photo,rect};
    });
    for (const {photo,rect} of visiblePhotos) {
      if(!rect) continue;
      setStyle(photo.shade,'transform', 'translate(' + px(rect.left) + ',' + px(rect.top) + ')');
      setStyle(photo.shade,'width',px(rect.width));
      setStyle(photo.shade,'height',px(rect.height));
    }
    dirty = false;
  }

  function positionOffset(token, space) {
    if (token === 'left' || token === 'top') return 0;
    if (token === 'right' || token === 'bottom') return space;
    if (token === 'center' || !token) return space / 2;
    return token.endsWith('%') ? space * parseFloat(token) / 100 : parseFloat(token) || 0;
  }

  function photoGeometry(photo) {
    const { image, host, fit, position } = photo;
    if (!image.complete || !image.naturalWidth) return null;
    const box = image.getBoundingClientRect();
    const parent = host.getBoundingClientRect();
    let { left, top, width, height } = box;
    if (fit === 'contain') {
      const scale = Math.min(width / image.naturalWidth, height / image.naturalHeight);
      const actualWidth = image.naturalWidth * scale;
      const actualHeight = image.naturalHeight * scale;
      left += positionOffset(position[0], width - actualWidth);
      top += positionOffset(position[1], height - actualHeight);
      width = actualWidth;
      height = actualHeight;
    }
    // Match visible pixels, including contain letterboxing and cover hover scale.
    // The existing parent clips enlarged covers; captions and margins stay untouched.
    return {
      left: left - parent.left, top: top - parent.top, width, height,
      origin: left
    };
  }

  function render() {
    if (dirty || performance.now()<settleUntil) measure();
    // Constant speed; the two directions meet without a reset or a jump.
    const travel = (0.61 + elapsed / 32000) % 2;
    const progress = travel <= 1 ? travel : 2 - travel;
    const ratio = window.devicePixelRatio || 1;
    const x = Math.round(viewportWidth * (0.04 + 0.92 * progress) * ratio) / ratio;
    // Read geometry before any style writes to avoid layout thrashing.
    const headingFrames = visibleHeadings;
    const photoFrames = visiblePhotos;
    setStyle(screen, '--screen-cut', px(x));
    for (const { host, rect } of headingFrames) {
      setStyle(host, '--heading-cut', px(clamp(x - rect.left, 0, rect.width)));
    }
    for (const { photo, rect } of photoFrames) {
      if (!rect) continue;
      const clip = 'inset(0 ' + px(rect.width-clamp(x-rect.origin,0,rect.width)) + ' 0 0)';
      setStyle(photo.shade, 'clip-path', clip);
      setStyle(photo.shade, '-webkit-clip-path', clip);
    }
  }

  function moving() { return !paused && !reduced.matches && !suspended && !document.hidden; }
  function frame(time) {
    raf = 0;
    if (last !== null && moving()) elapsed += Math.min(time - last, 100);
    last = time;
    if (!suspended && !document.hidden) render();
    if (moving() || (!suspended && !document.hidden && time < settleUntil)) raf = requestAnimationFrame(frame);
  }
  function invalidate() {
    dirty = true;
    if (!raf && !document.hidden) raf = requestAnimationFrame(frame);
  }
  function syncMotion() {
    // Pinch zoom presents ordinary readable text and unfiltered images, avoiding
    // visual-viewport/layout-viewport coordinate differences between phone browsers.
    suspended = Math.abs((visualViewport?.scale || 1) - 1) > 0.02 ||
      reduced.matches || highContrast.matches ||
      !!document.querySelector('dialog[open], .top nav.open');
    if (document.documentElement.classList.contains('section-cut-suspended') !== suspended) {
      document.documentElement.classList.toggle('section-cut-suspended', suspended);
    }
    screen.hidden = suspended;
    cancelAnimationFrame(raf);
    raf = 0;
    last = null;
    toggle.hidden = reduced.matches || highContrast.matches;
    const ru = document.documentElement.lang === 'ru';
    toggle.textContent = ru ? (paused ? 'Запустить линию' : 'Остановить линию') : (paused ? 'Resume line' : 'Pause line');
    toggle.setAttribute('aria-label', ru ? toggle.textContent : paused ? 'Resume the moving section line' : 'Pause the moving section line');

    invalidate();
  }

  toggle.addEventListener('click', () => {
    paused = !paused;
    try { sessionStorage.setItem('section-cut-paused', String(paused)); } catch {}
    syncMotion();
  });
  if (reduced.addEventListener) reduced.addEventListener('change', syncMotion);
  else reduced.addListener?.(syncMotion);
  document.addEventListener('visibilitychange', syncMotion);
  highContrast.addEventListener?.('change', syncMotion);
  window.addEventListener('pagehide', () => {
    try { sessionStorage.setItem('section-cut-clock',String(elapsed % 64000)); } catch {}
  });
  window.addEventListener('pageshow', syncMotion);
  window.addEventListener('scroll', invalidate, { passive: true });
  window.addEventListener('resize', invalidate, { passive: true });
  visualViewport?.addEventListener('resize', syncMotion, { passive: true });
  visualViewport?.addEventListener('scroll', invalidate, { passive: true });
  main.addEventListener('load', invalidate, true);
  main.addEventListener('toggle', invalidate, true);
  // Cover transitions must stay aligned even when the line is paused.
  for (const event of ['pointerover', 'pointerout']) {
    main.addEventListener(event, e => {
      if (e.target.closest('.tile')) {
        settleUntil = performance.now() + 700;
        invalidate();
      }
    }, { passive: true });
  }
  const resize = typeof ResizeObserver === 'function' ? new ResizeObserver(invalidate) : null;
  resize?.observe(main);
  // Routes replace main's children; decoration never retriggers this observer.
  const gallery = main.querySelector('.stage-view');
  if (gallery) new MutationObserver(refresh).observe(gallery,{childList:true});
  main.querySelectorAll('details').forEach(node=>node.addEventListener('toggle',invalidate));
  const overlays = new MutationObserver(syncMotion);
  overlays.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  document.querySelectorAll('dialog, .top nav').forEach(node =>
    overlays.observe(node, { attributes: true, attributeFilter: ['open', 'class'] }));
  document.fonts?.ready.then(invalidate);
  refresh();
  syncMotion();
})();
