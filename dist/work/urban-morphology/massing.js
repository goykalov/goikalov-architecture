// Orthographic model. World coordinates are metres east, north and up.
// The same set of rectangles drives the elevations, the plan and the area schedule.
const radians = Math.PI / 180;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const areaFormat = new Intl.NumberFormat('en-US');

export function variant(geometry, width, extra) {
  const blocks = {};
  let footprint = 0, floors = 0;
  for (const [name, parts] of Object.entries(geometry.wings[width])) {
    blocks[name] = parts.map(([x, y, X, Y, n]) => {
      const levels = n + (name === 'B' ? extra : 0);
      const base = (X - x) * (Y - y);
      footprint += base;
      floors += base * levels;
      return {x, y, X, Y, levels, top: levels * geometry.rise, brick: name === 'B'};
    });
  }
  return {blocks, floors, far: floors / geometry.area, coverage: 100 * footprint / geometry.area};
}

export function mount(page) {
  const get = q => page.querySelector(q);
  const scene = get('.um-orbit');
  const canvas = scene.querySelector('canvas');
  const ctx = canvas.getContext('2d', {alpha:false});
  if (!ctx) throw Error('A drawing surface is required');
  const geometry = JSON.parse(get('#quay-geometry').textContent);
  const steps = [...page.querySelectorAll('[data-floor]')];
  let extra = 0, angle = 20, tilt = 42, study, drag, frame;
  const trees = makeTrees();

  function paint() {
    frame = 0;
    if (!study || scene.hidden || !canvas.clientWidth) return;
    const px = Math.min(2.5, Math.max(1.5, window.devicePixelRatio || 1), 2200 / canvas.clientWidth);
    const w = Math.round(canvas.clientWidth * px), h = Math.round(canvas.clientHeight * px);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    draw(ctx, study.blocks, angle * radians, tilt * radians, trees, px);
  }
  function queue() {
    if (!frame && !scene.hidden) frame = requestAnimationFrame(paint);
  }
  function refresh() {
    const width = Number(page.dataset.width);
    study = variant(geometry, width, extra);
    const levels = study.blocks.B.map(b => b.levels);
    const label = Math.min(...levels) + '–' + Math.max(...levels) + ' storeys';
    get('#um-storeys').textContent = label;
    get('#um-area').textContent = areaFormat.format(study.floors) + ' m²';
    get('#um-far').textContent = study.far.toFixed(2);
    get('#um-coverage').textContent = study.coverage.toFixed(1) + '%';
    steps[0].disabled = extra === -2;
    steps[1].disabled = extra === 2;
    canvas.setAttribute('aria-label', 'West Quay, ' + width + ' m passage. Block B, ' + label +
      '. Drag or use arrow keys to orbit. Home resets the view.');
    queue();
  }
  function orbit(yaw, pitch) {
    angle = yaw % 360;
    tilt = clamp(pitch, 23, 80);
    queue();
  }
  for (const b of steps) b.addEventListener('click', () => {
    extra = clamp(extra + Number(b.dataset.floor), -2, 2);
    refresh();
  });
  for (const b of scene.querySelectorAll('[data-turn]')) {
    b.addEventListener('click', () => orbit(angle + 30 * Number(b.dataset.turn), tilt));
  }
  scene.querySelector('.reset').addEventListener('click', () => {
    extra = 0;
    orbit(20, 42);
    get('[data-setting="18"]').click();
  });
  canvas.addEventListener('pointerdown', e => {
    if (e.button !== 0 || drag) return;
    canvas.setPointerCapture(e.pointerId);
    drag = {id:e.pointerId, x:e.clientX, y:e.clientY, angle, tilt};
  });
  canvas.addEventListener('pointermove', e => {
    if (e.pointerId !== drag?.id) return;
    orbit(drag.angle - (e.clientX - drag.x) * 210 / canvas.clientWidth,
          drag.tilt + (e.clientY - drag.y) * 80 / canvas.clientHeight);
  });
  canvas.addEventListener('lostpointercapture', () => {drag = null;});
  canvas.addEventListener('keydown', e => {
    const move = {ArrowLeft:[-15,0],ArrowRight:[15,0],ArrowUp:[0,6],ArrowDown:[0,-6]}[e.key];
    if (e.key === 'Home') orbit(20,42);
    else if (move) orbit(angle + move[0], tilt + move[1]);
    else return;
    e.preventDefault();
  });
  if (typeof ResizeObserver === 'function') new ResizeObserver(queue).observe(canvas);
  else window.addEventListener('resize', queue);
  return {refresh};
}

// Stable details across all seven positions. Nothing is re-sampled during orbit.
function random(seed) {
  return () => (seed = seed * 16807 % 2147483647) / 2147483647;
}
function makeTrees() {
  const rand = random(7707), list = [];
  function tree(x,y) {
    const radius = 1.65 + rand() * .88;
    list.push({x:x + rand() * .64 - .32, y:y + rand() * .64 - .32,
      z:radius * 1.85 + rand(), radius, seed:Math.floor(rand()*10000)+1});
  }
  for (const [x, y] of [[-43,25],[-39,-21],[43,25],[39,-35]])
    for (const dx of [-8,0,8]) for (const dy of [-5.4,0,5.4]) tree(x+dx,y+dy);
  for (let x=-78;x<=78;x+=6) if (Math.abs(x)>=15) tree(x,-55);
  for (const x of [-79,79]) for (let y=-43;y<=55;y+=8) if (Math.abs(y)>5) tree(x,y);
  return list;
}

function draw(g, blocks, yaw, pitch, trees, px) {
  const w = g.canvas.width, h = g.canvas.height;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const u = Math.sin(pitch), v = Math.cos(pitch);
  const cx = Math.abs(c), sx = Math.abs(s);
  const k = Math.min(w/(164*cx + 130*sx + 23), h/((164*sx + 130*cx)*u + 32*v + 21));
  const originX = w/2 + 5*s*k, originY = h/2 + (9*v-5*c*u)*k;
  const screen = (x,y,z=0) => [originX + (x*c+y*s)*k, originY + ((x*s-y*c)*u-z*v)*k];
  const ground = (z=0) => g.setTransform(c*k,s*u*k,s*k,-c*u*k,originX,originY-z*v*k);
  const ink = '#514f47';
  function rect(x,y,dx,dy,color) {
    g.fillStyle=color;
    g.fillRect(x,y,dx,dy);
  }
  function edge(x,y,dx,dy,color,width=.15) {
    g.lineWidth=width; g.strokeStyle=color;
    g.strokeRect(x,y,dx,dy);
  }
  function line(a,b,X,Y,color,width=.15) {
    g.strokeStyle=color; g.lineWidth=width;
    g.beginPath(); g.moveTo(a,b); g.lineTo(X,Y); g.stroke();
  }
  function dot(x,y,r,color) {
    g.fillStyle=color;
    g.beginPath(); g.arc(x,y,r,0,2*Math.PI); g.fill();
  }
  ground();
  rect(-450,-450,900,900,'#e9e6de');
  // The Neva, promenade, granite steps and timber landings.
  rect(-420,-370,840,304,'#90a6a8');
  const wave = random(43);
  g.lineWidth=.11; g.strokeStyle='#e7e8dfab'; g.beginPath();
  for(let y=-66.6;y>-232;y-=.8) {
    for(let x=-218;x<220;x+=6+wave()*9) {
      const b=y+wave()*.3;
      g.moveTo(x,b); g.lineTo(x+2+wave()*7,b);
    }
  }
  g.stroke();
  rect(-220,-67.3,440,1.3,'#566766');
  rect(-220,-66,440,16,'#f1ede4');
  for(let x=-186;x<186;x+=2) line(x,-66,x,-50,'#c7c3bb',.075);
  for(let y=-66;y<=-50;y+=2) line(-186,y,186,y,'#c0beb8',.08);
  for(const x of [-30,22]) {
    rect(x-.5,-78,3,12,'#63777a'); rect(x-5,-80,15,3.8,'#63777a');
    rect(x-1.5,-77,3,11,'#e9e2d4'); rect(x-6,-79,15,3,'#c0a184');
    for(let j=0;j<15;j+=.65) line(x-6+j,-79,x-6+j,-76,'#826952',.11);
    for(const d of [-5,8]) dot(x+d,-78,.4,ink);
  }
  rect(-14,-72,26,6,'#e8e4d8');
  for(let i=0;i<6;i++) line(-14,-72+i,12,-72+i,'#867e70',.21);
  // Footways and roads are schematic, as in the Blender model.
  for(const x of [-88.5,88.5]) rect(x-4.8,-50,9.6,260,'#cac9c1');
  for(const y of [0,62]) {
    rect(-220,y-3.7,440,7.4,'#cac9c1');
    for(let x=-204;x<=204;x+=6) rect(x,y-.08,3,.16,'#fffdf3');
  }
  for(const x of [-8,8]) for(let y=-3;y<3.6;y+=1.1) rect(x-1.5,y,3,.5,'#fffdf3');
  for(const [x,y] of [[-43,25],[-39,-21],[43,25],[39,-35]]) {
    rect(x-12,y-9,24,18,'#c2c7af');
    edge(x-9,y-6,18,12,'#e2dfd2',1.55);
  }
  for(const t of trees) if(t.y < -50) rect(t.x-2.25,-57,4.5,4,'#c1c6b1');
  g.setLineDash([1.25,1.2]);edge(-82,-60,164,120,'#807864',.22);g.setLineDash([]);

  // A single shadow silhouette per building keeps the three wings joined.
  const buildings=Object.values(blocks).flat();
  g.beginPath();
  for (const {x,y,X,Y,top} of buildings) {
    const dx=.62*top, dy=.41*top;
    g.moveTo(x,y); g.lineTo(X,y); g.lineTo(X+dx,y+dy); g.lineTo(X+dx,Y+dy);
    g.lineTo(x+dx,Y+dy); g.lineTo(x,Y); g.closePath();
  }
  g.fillStyle='rgba(77,78,79,.24)'; g.fill();
  for (const {x,y,X,Y} of buildings) {
    for(let i=1;i<=5;i++) edge(x,y,X-x,Y-y,'rgba(63,55,48,.045)',i*.93);
  }
  for (const t of trees) {
    dot(t.x+t.z*.62,t.y+t.z*.41,t.radius*1.1,'#64655345');
    line(t.x,t.y,t.x+t.z*.62,t.y+t.z*.41,'#78755b77',.23);
  }
  // S1 and the angular opening to the river, clipped by the two quay corners.
  const left=blocks.B[0].X, right=blocks.D[0].x;
  g.beginPath();g.moveTo(0,5);g.lineTo(left*71/53,-66);g.lineTo(right*71/53,-66);g.closePath();
  g.fillStyle='#448da945';g.fill();g.strokeStyle='#497b87';g.lineWidth=.25;g.stroke();
  dot(0,5,1.25,'#fffdf5');dot(0,5,.82,'#36535d');

  // Draw only the two visible elevations. Each façade has its own local (bay, height) plane.
  function wall(part, axis) {
    const {x,y,X,Y,top,brick,levels}=part;
    const cosine=axis?c:s;
    if (Math.abs(cosine)<.001) return;
    const start=screen(axis?x:(s>0?X:x),axis?(c>0?y:Y):y);
    g.setTransform(cosine*k, (axis?s:-c)*u*k, 0,-v*k,...start);
    const side=axis?X-x:Y-y, bright=axis?c>0:s<0;
    const band=brick?(bright?'#cc7951':'#965539'):(bright?'#eee8da':'#beb9ac');
    const pier=brick?(bright?'#e59264':'#af6542'):(bright?'#fbf8ee':'#d7d2c4');
    const n=Math.max(1,Math.round(side/3.2)), bay=side/n, rise=top/levels;
    const rand=random((side+7)*(axis?17:11)+(brick?7:0));
    rect(0,0,side,top,bright?'#777875':'#565a59');
    for(let j=0;j<levels;j++) {
      const z=rise*j;
      for(let i=0;i<n;i++) {
        const a=i*bay;
        const t=rand();
        if(t<.47) rect(a,z,bay,rise,t<.12?'#c7b397':'#ffffff21');
        rect(a+bay*.5,z,.1,rise,'#302f2c99');
      }
      rect(0,z+rise-.96,side,.5,'#25272a65');
      rect(0,z+rise-.57,side,.57,band);
    }
    for(let i=0;i<=n;i++) {
      const a=i*bay;
      if(i<n) rect(a+.22,0,.24,top,'#2b2c2d66');
      rect(Math.max(a-.22,0),0,(i===0||i===n) ? .22 : .44,top,pier);
    }
    for(let j=0;j<levels;j++) rect(0,rise*j,side,.12,pier);
    edge(0,0,side,top,'#52483b',.13);
  }
  function wing(p) {
    wall(p,true);wall(p,false);
    const {x,y,X,Y,top,brick}=p;
    const dx=X-x,dy=Y-y;
    ground(top);
    rect(x,y,dx,dy,brick?'#efba92':'#fcf9ef');
    edge(x,y,dx,dy,brick?'#813f23':'#666155',.16);
    rect(x+.55,y+.55,dx-1.1,dy-1.1,brick?'#d9976f':'#e0dbd0');
    edge(x+.55,y+.55,dx-1.1,dy-1.1,'#63564685',.15);
    rect(x+4.4,y+4.35,5.4,3.3,'#52473c65');
    rect(x+4,y+4,5,3,brick?'#ffcdab':'#fffdf4');
    edge(x+4,y+4,5,3,'#514f4780');
    for (let j=0;j<5;j++) line(x+4.5+j*.47,y+4.5,x+4.5+j*.47,y+6.5,'#635646aa');
  }
  function tree(t) {
    const [x,y]=screen(t.x,t.y,t.z);
    const r=t.radius, rand=random(t.seed);
    g.setTransform(k,0,0,k,x,y);
    line(0,0,0,t.z*v,'#665a49',.28);
    dot(0,0,r*.91,'#747d60');
    for(let j=0;j<15;j++) {
      const a=j*2.4, d=(j<8 ? .73 : .41)*r, dx=d*Math.cos(a), dy=d*Math.sin(a);
      const tone=dx*(c*.6+s*.4)+dy;
      dot(dx,dy,r*(.27+.16*rand()),tone<-.4?'#b1b591':tone<.4?'#949d76':'#778261');
    }
    for(let j=0;j<10;j++) dot((rand()-.5)*r*1.6,(rand()-.6)*r*1.45,.14,'#ebe9bb99');
  }

  // Painter order for disjoint, axis-aligned volumes. For a given camera
  // quadrant the projected depth of adjacent wings is fixed by their shared edge.
  const farFirst=(a,b)=>(a.x-b.x)*s-(a.y-b.y)*c;
  function court(name) {
    const [bar,a,b]=blocks[name];
    const row=trees.filter(t=>Math.abs(t.x)<70 && t.y>-50 &&
      (t.x<0)===(name==='A'||name==='B') && (t.y>0)===(name==='A'||name==='C'));
    const garden=()=>row.sort(farFirst).forEach(tree);
    const sides=()=>{wing(s>0?a:b);garden();wing(s>0?b:a);};
    if(name==='D') {
      // The western wing runs the entire depth of D.
      if(s>0) wing(bar);
      if(c>0) wing(a);
      if(s>0) {garden();wing(b);} else {wing(b);garden();}
      if(c<=0) wing(a);
      if(s<=0) wing(bar);
    } else if((name==='B') === (c>0)) { sides();wing(bar); }
    else { wing(bar);sides(); }
  }
  const bank=()=>trees.filter(t=>t.y < -50).sort(farFirst).forEach(tree);
  const verge=sign=>trees.filter(t=>t.x*sign>78.5&&t.y>-50).sort(farFirst).forEach(tree);
  const north=()=>{court(s>0?'A':'C');court(s>0?'C':'A');};
  const south=()=>{court(s>0?'B':'D');court(s>0?'D':'B');};
  if(c<0) bank();
  verge(s>0?-1:1);
  if(c>0) {north();south();} else {south();north();}
  verge(s>0?1:-1);
  if(c>=0) bank();

  g.setTransform(px,0,0,px,0,0);
  const size=clamp(w/px/56,10,14);
  const [mx,my]=screen((left+right)/2,-55);
  const label=(right-left)+' m';
  g.font='500 '+size+'px Manrope,Arial,sans-serif';
  g.textAlign='center';g.textBaseline='middle';
  const lw=g.measureText(label).width+14;
  // Keep the dimension off the roofs when the quay is behind a block.
  const visible = c > .44 || u > .91;
  const x = visible ? mx/px : 12+lw/2, y = visible ? my/px : h/px-23;
  rect(x-lw/2,y-11,lw,22,'#202321ed');
  g.fillStyle='#fffcef';g.fillText(label,x,y);
  // North follows the projected orientation of the plan.
  const northAngle=Math.atan2(s,c*u);
  g.fillStyle='#35362d';
  g.save();
  g.translate(24,26);g.rotate(northAngle);
  g.beginPath();g.moveTo(0,-12);g.lineTo(4,8);g.lineTo(0,5);g.lineTo(-4,8);g.closePath();
  g.fill();g.restore();
  g.font='11px Manrope,Arial,sans-serif';g.fillText('N',24,47);
}
