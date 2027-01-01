(() => {
  const main = document.querySelector('body.home > main');
  if (!main || !window.CSS?.supports('clip-path', 'inset(0px)') ||
      !document.createElement('canvas').getContext('2d')) return;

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
  let photos = [], visibleHeadings = [], visiblePhotos = [];
  let dirty = true, raf = 0, last = null, elapsed = 0;
  try { elapsed = Number(sessionStorage.getItem('section-cut-clock')) || 0; } catch {}
  let viewportWidth = window.innerWidth, suspended = false;
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
  const px = value => value.toFixed(2) + 'px';
  const setStyle = (node, name, value) => {
    if (node.style.getPropertyValue(name) !== value) node.style.setProperty(name, value);
  };

  // Use the browser's own spacing and baseline. The original, selectable text
  // stays in the heading, including when motion or canvas is unavailable.
  const sparks = [];
  let sparkCount = 0;
  const contrast = matchMedia('(prefers-contrast: more)');
  function prepare(host) {
    const text = host.firstChild;
    const mark = document.createElement('span');
    mark.className = 'section-cut-baseline';
    mark.setAttribute('aria-hidden', 'true');
    const fill = document.createElement('canvas');
    const outline = document.createElement('canvas');
    fill.className = 'section-cut-fill';
    outline.className = 'section-cut-outline';
    for (const canvas of [fill, outline]) canvas.setAttribute('aria-hidden', 'true');
    const words = document.createElement('span');
    words.className = 'section-cut-words';
    words.append(text);
    host.classList.add('section-cut-type');
    host.append(words, mark, fill, outline);
    return {host, text, mark, fill, outline};
  }

  function paint(face, box) {
    const {host, text, mark, fill, outline} = face;
    const style = getComputedStyle(host);
    const em = parseFloat(style.fontSize);
    const scale = em < 64 ? 3 : clamp(Math.ceil(window.devicePixelRatio || 1), 2, 3);
    const key = [style.fontFamily, em, style.letterSpacing, style.wordSpacing,
      style.color, box.width, scale, contrast.matches].join('|');
    if (face.key === key) return;
    face.key = key;
    const range = document.createRange();
    const base = mark.getBoundingClientRect().top - box.top;
    const pad = Math.ceil(em * .12);
    const chars = [];
    let right = 0;
    for (let i = 0; i < text.length; i++) {
      if (text.data[i] === ' ') continue;
      range.setStart(text, i);
      range.setEnd(text, i + 1);
      const rect = range.getBoundingClientRect();
      chars.push([text.data[i], rect.left - box.left + pad]);
      right = rect.right - box.left;
    }
    const width = Math.ceil(right + 2 * pad);
    const height = Math.ceil(base + em * .36 + pad);
    const ink = fill.getContext('2d', {willReadFrequently:true});
    const edge = outline.getContext('2d');
    if (!ink || !edge || width <= 0 || !height) return;
    for (const ctx of [ink, edge]) {
      const canvas = ctx.canvas;
      canvas.width = width * scale;
      canvas.height = height * scale;
      canvas.style.width = px(width);
      canvas.style.height = px(height);
      canvas.style.left = canvas.style.top = px(-pad);
      ctx.scale(scale, scale);
      ctx.font = style.fontWeight + ' ' + style.fontSize + ' ' + style.fontFamily;
      ctx.fillStyle = ctx.strokeStyle = style.color;
      ctx.lineJoin = 'round';
    }
    edge.lineWidth = contrast.matches ? 1.35 : em < 55 ? .84 : 1.04;
    for (const [char, x] of chars) {
      ink.fillText(char, x, base + pad);
      edge.strokeText(char, x, base + pad);
    }
    // Keep a centred contour. Erase only the interior of the combined ink
    // mask, so construction seams inside overlapping strokes disappear but
    // the outer edge doesn't expand into the gaps between neighbouring letters.
    const core = document.createElement('canvas');
    core.width = fill.width;
    core.height = fill.height;
    const mask = core.getContext('2d');
    if (!mask) { host.classList.remove('section-cut-ready'); return; }
    const inset = Math.ceil(edge.lineWidth * scale * .65);
    mask.drawImage(fill, 0, 0);
    mask.globalCompositeOperation = 'destination-in';
    for (const [dx, dy] of [[-inset,0], [inset,0], [0,-inset], [0,inset]]) {
      mask.drawImage(fill, dx, dy);
    }
    edge.resetTransform();
    edge.globalCompositeOperation = 'destination-out';
    edge.drawImage(core, 0, 0);
    core.width = core.height = 0;
    face.scale = scale;
    face.pad = pad;
    face.width = width;
    // Read the mask once after typesetting, never in the animation loop.
    try { face.alpha = ink.getImageData(0, 0, fill.width, fill.height).data; }
    catch { face.alpha = null; }
    host.classList.add('section-cut-ready');
  }

  function glint(y, size, pulse) {
    if (!sparks[sparkCount]) {
      const dot = document.createElement('i');
      dot.className = 'section-cut-glint';
      screen.firstElementChild.append(dot);
      sparks.push(dot);
    }
    const dot = sparks[sparkCount++];
    const glow = pulse * (.94 + .06 * Math.sin(elapsed / 47 + sparkCount));
    if (dot.hidden) dot.hidden = false;
    dot.style.transform = 'translateY(' + px(y) + ') scale(' + (size * (.86 + .23 * glow)).toFixed(2) + ')';
    dot.style.opacity = (.51 + .46 * glow).toFixed(2);
  }

  // The cut through an o yields two bands. Light the outside of each,
  // not both edges of every thin stroke. Leave empty columns untouched.
  function contacts(face, offset, top) {
    const {alpha, scale, pad, fill} = face;
    if (!alpha || offset < 0 || offset >= face.width) return;
    const col = Math.floor(offset * scale), stride = fill.width * 4;
    const runs = [];
    let from = -1;
    for (let y = 0, k = col * 4 + 3; y < fill.height; y++, k += stride) {
      if (alpha[k] >= 128) {
        if (from < 0) from = y;
      } else if (from >= 0) {
        if (y - from >= scale) runs.push([from / scale, y / scale]);
        from = -1;
      }
    }
    if (!runs.length) { face.bands = 0; return; }
    if (face.bands !== runs.length) face.contactStart = elapsed;
    face.bands = runs.length;
    const age = elapsed - face.contactStart;
    const wave = .5 + .5 * Math.cos(age / 118);
    const pulse = Math.max(0, 1 - age / 165, .86 * wave ** 5);
    const origin = top - pad;
    const size = face.host.tagName === 'H1' ? 1 : .79;
    for (let i = 0; i < runs.length; i++) {
      const [a, b] = runs[i];
      if (runs.length === 1 && b - a > 9) {
        glint(origin + a, size, pulse);
        glint(origin + b, size, pulse);
      } else {
        const pos = runs.length === 1 ? (a+b)/2 : !i ? a : i === runs.length-1 ? b : (a+b)/2;
        glint(origin + pos, size, pulse);
      }
    }
  }

  const headings = [...main.querySelectorAll('h1, h2')].filter(h =>
    h.childNodes.length === 1 && h.firstChild.nodeType === Node.TEXT_NODE
  ).map(prepare);

  function refresh() {
    // Local overlays scroll with their photographs. No duplicate image downloads,
    // full-screen tint, video overlays, or changes to the interactive drawing field.
    photos = [...main.querySelectorAll('.cover-frame img, .side-frame img')]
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
    visibleHeadings = [];
    for (const face of headings) {
      const rect = face.host.getBoundingClientRect();
      if (!rect.width || rect.bottom < -40 || rect.top > window.innerHeight + 40) continue;
      paint(face, rect);
      if (face.width) visibleHeadings.push({face, rect});
    }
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
    if (dirty) measure();
    // Constant speed; the two directions meet without a reset or a jump.
    const travel = (0.61 + elapsed / 32000) % 2;
    const progress = travel <= 1 ? travel : 2 - travel;
    const ratio = window.devicePixelRatio || 1;
    const x = Math.round(viewportWidth * (0.04 + 0.92 * progress) * ratio) / ratio;
    // Read geometry before any style writes to avoid layout thrashing.
    const headingFrames = visibleHeadings;
    const photoFrames = visiblePhotos;
    setStyle(screen, '--screen-cut', px(x));
    sparkCount = 0;
    for (const { face, rect } of headingFrames) {
      const offset = x - rect.left + face.pad;
      setStyle(face.host, '--heading-cut', px(clamp(offset, 0, face.width)));
      if (!paused) contacts(face, offset + .5, rect.top);
    }
    for (let i = sparkCount; i < sparks.length; i++) sparks[i].hidden = true;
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
    if (moving()) raf = requestAnimationFrame(frame);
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
    toggle.textContent = paused ? 'Resume line' : 'Pause line';
    toggle.setAttribute('aria-label', paused ? 'Resume the moving section line' : 'Pause the moving section line');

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
  const resize = typeof ResizeObserver === 'function' ? new ResizeObserver(invalidate) : null;
  resize?.observe(main);
  // The slideshow replaces the cover whenever a new project is selected.
  const gallery = main.querySelector('.stage-view');
  if (gallery) new MutationObserver(refresh).observe(gallery,{childList:true});
  const overlays = new MutationObserver(syncMotion);
  overlays.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
  document.querySelectorAll('dialog, .top nav').forEach(node =>
    overlays.observe(node, { attributes: true, attributeFilter: ['open', 'class'] }));
  function retype() {
    for (const face of headings) face.key = null;
    invalidate();
  }
  document.fonts?.ready.then(retype);
  document.fonts?.addEventListener('loadingdone', retype);
  contrast.addEventListener?.('change', retype);
  refresh();
  syncMotion();
})();
