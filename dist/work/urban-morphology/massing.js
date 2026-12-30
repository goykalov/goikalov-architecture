// Orthographic model. Local x follows the quay, y runs inland and z is up. Units are metres.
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
  const context = get('.context');
  let wide = false;
  function setContext(on) {
    wide=on;
    context.setAttribute('aria-pressed',String(on));
    orbit(on ? 4 : 20,on ? 55 : 42);
  }
  context.addEventListener('click',()=>setContext(!wide));

  function paint() {
    frame = 0;
    if (!study || scene.hidden || !canvas.clientWidth) return;
    const px = Math.min(2.5, Math.max(1.5, window.devicePixelRatio || 1), 2200 / canvas.clientWidth);
    const w = Math.round(canvas.clientWidth * px), h = Math.round(canvas.clientHeight * px);
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
    }
    draw(ctx, study.blocks, angle * radians, tilt * radians, trees, px, geometry, wide);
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
    tilt = clamp(pitch, wide ? 43 : 23, 80);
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
    setContext(false);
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
    if (e.key === 'Home') setContext(false);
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
const gardens=[[-43,25,11],[-39,-21,9],[43,25,11],[28,-34,6]];
function makeTrees() {
  const rand = random(7707), list = [];
  function tree(x,y) {
    const radius = 1.65 + rand() * .88;
    list.push({x:x + rand() * .64 - .32, y:y + rand() * .64 - .32,
      z:radius * 1.85 + rand(), radius, seed:Math.floor(rand()*10000)+1});
  }
  for (const [x,y,half] of gardens)
    for (const dx of (half<8?[-3,3]:[3-half,0,half-3])) for (const dy of [-5.4,0,5.4]) tree(x+dx,y+dy);
  for (let x=-83;x<=28;x+=6) if (Math.abs(x)>=15) tree(x,-72);
  for (const y of [-45,-37,-29,36,44,52]) tree(-79,y);
  for (let y=6;y<56;y+=8) tree(79,y);
  return list;
}

function draw(g, blocks, yaw, pitch, trees, px, site, wide=false) {
  const w = g.canvas.width, h = g.canvas.height;
  const c = Math.cos(yaw), s = Math.sin(yaw);
  const u = Math.sin(pitch), v = Math.cos(pitch);
  const cx = Math.abs(c), sx = Math.abs(s);
  const near = Math.min(w/(164*cx + 146*sx + 46), h/((164*sx + 146*cx)*u + 34*v + 20));
  const k = wide ? Math.max(w/510,(w*cx+h*sx/u)/640,(w*sx+h*cx/u)/548) : near;
  const centre = wide ? 45 : -10;
  const originX = w/2 - centre*s*k, originY = h/2 + ((wide ? 3 : 9)*v+centre*c*u)*k;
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
  // Context from the same clipped OSM extract as the plan and Rhino site model.
  function path(points) {
    g.moveTo(...points[0]);
    for (let j=1;j<points.length;j++) g.lineTo(...points[j]);
  }
  function fill(rings,color,stroke,width=.16) {
    g.beginPath();
    for(const ring of rings) path(ring);
    g.fillStyle=color; g.fill('evenodd');
    if(stroke) {g.strokeStyle=stroke;g.lineWidth=width;g.stroke();}
  }
  function road(points,width,color) {
    g.beginPath();path(points);g.strokeStyle=color;g.lineWidth=width;g.stroke();
  }
  ground();
  rect(-600,-600,1200,1200,'#e9e6de');
  for(const area of site.green) fill(area,'#c7cdbc');
  g.save();
  g.lineJoin='round';g.lineCap='round';
  for(const [width,points] of site.roads) {
    if(width>3) road(points,width+1.5,'#fbf8ee');
    road(points,width,width>3?'#c9c8c0':'#faf7ed');
  }
  g.restore();
  fill(site.water,'#94adb2');
  g.save();
  g.clip('evenodd');
  const wave = random(43);
  g.lineWidth=.11; g.strokeStyle='#e7e8dfab'; g.beginPath();
  const spacing=wide?2.45:.9;
  for(let y=-74;y>-320;y-=spacing) {
    for(let x=-320;x<164;x+=6+wave()*9) {
      const b=y+wave()*.3;
      g.moveTo(x,b); g.lineTo(x+2+wave()*7,b);
    }
  }
  g.stroke();g.restore();
  for(const quay of site.quay) road(quay,1.35,'#597578');
  for(const pier of site.piers) fill(pier,'#dfdcd0','#766d5d');
  // Keep the existing service lane and give the promenade its own crossing.
  fill([site.plot],'#f4f0e6');
  rect(-89,-79.4,119,12,'#f1ede4');
  for(let x=-88;x<=30;x+=2) line(x,-79.4,x,-67.4,'#c7c3bb',.075);
  for(let y=-79.4;y<=-67;y+=2) line(-89,y,30,y,'#c0beb8',.08);
  rect(-13,-85,26,5.7,'#e8e4d8');
  for(let i=0;i<6;i++) line(-13,-85+i,13,-85+i,'#867e70',.21);
  rect(-52,-3.7,134,7.4,'#cac9c1');
  for(let x=-50;x<81;x+=6) rect(x,-.08,3,.16,'#fffdf3');
  road(site.route,9,'#ede3ce');
  for(let i=-4;i<=4;i+=2) line(i,-79.4,i,86,'#b4a991',.09);
  for(const x of [-7,7]) for(let y=-3;y<3.6;y+=1.1) rect(x-1.5,y,3,.5,'#fffdf3');
  for(const y of [-61,0,63]) for(let x=-4;x<4;x+=1.15) rect(x,y-2.25,.5,4.5,'#fffcf5');
  for(const [x,y,half] of gardens) {
    rect(x-half,y-9,half*2,18,'#c2c7af');
    edge(x-half+2,y-6,half*2-4,12,'#e2dfd2',1.55);
  }
  for(const t of trees) if(t.y < -50) rect(t.x-2.25,t.y-2,4.5,4,'#c1c6b1');
  g.setLineDash([1.25,1.2]);road(site.plot,.26,'#807864');g.setLineDash([]);

  // Depth-sort the retained mapped buildings around the four detailed courts.
  const context=[];
  for(const [height,rings,replaced] of site.buildings) {
    if (replaced) continue;
    const ring=rings[0];
    const x=ring.reduce((a,p)=>a+p[0],0)/ring.length;
    const y=ring.reduce((a,p)=>a+p[1],0)/ring.length;
    if(!wide && Math.hypot(x,y)>246) continue;
    const depth=x*s-y*c;
    context.push({rings,height,depth});
    g.save();g.translate(height*.62,height*.41);
    fill(rings,'#504f4928');g.restore();
  }
  context.sort((a,b)=>a.depth-b.depth);
  function city({height,rings}) {
    g.setTransform(1,0,0,1,0,0);
    for(const ring of rings) for(let j=1;j<ring.length;j++){
      const [x,y]=ring[j-1], [X,Y]=ring[j];
      // The exterior runs counterclockwise, holes clockwise.
      if ((Y-y)*s+(X-x)*c <= 0) continue;
      const tone=(X-x)*.41-(Y-y)*.62;
      fill([[screen(x,y),screen(X,Y),screen(X,Y,height),screen(x,y,height),screen(x,y)]],
           tone>0?'#cbc7bd':'#b8b4ad','#948e85',.11*k);
    }
    ground(height);
    fill(rings,'#e1ded5','#878379',.24);
  }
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
  // S1 and the angular opening to the harbour, clipped by the two quay corners.
  const left=blocks.B[0].X, right=blocks.D[0].x;
  g.beginPath();g.moveTo(0,5);g.lineTo(left*85/53,-80);g.lineTo(right*85/53,-80);g.closePath();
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
  for(const b of context) if(b.depth<=0) city(b);
  if(c<0) bank();
  verge(s>0?-1:1);
  if(c>0) {north();south();} else {south();north();}
  verge(s>0?1:-1);
  if(c>=0) bank();
  for(const b of context) if(b.depth>0) city(b);

  g.setTransform(px,0,0,px,0,0);
  const size=clamp(w/px/56,10,14);
  const [mx,my]=screen((left+right)/2,-55);
  const label=(right-left)+' m';
  g.font='500 '+size+'px Manrope,Arial,sans-serif';
  g.textAlign='center';g.textBaseline='middle';
  const lw=g.measureText(label).width+14;
  // Keep the dimension off the roofs when the quay is behind a block.
  const visible = !wide && (c > .44 || u > .91);
  const x = visible ? mx/px : 9+lw/2, y = visible ? my/px : h/px-25;
  if (visible && y>h/px-62 && x+lw/2>w/px-242) {
    g.translate(0,h/px-62-y);
  }
  rect(x-lw/2,y-11,lw,22,'#202321ed');
  g.fillStyle='#fffcef';g.fillText(label,x,y);
  g.setTransform(px,0,0,px,0,0);
  // North follows the projected orientation of the plan.
  const bearing=yaw+site.angle*radians;
  const northAngle=Math.atan2(Math.sin(bearing),Math.cos(bearing)*u);
  dot(24,30,19,'#fffdf0bf');
  g.fillStyle='#35362d';
  g.save();
  g.translate(24,26);g.rotate(northAngle);
  g.beginPath();g.moveTo(0,-12);g.lineTo(4,8);g.lineTo(0,5);g.lineTo(-4,8);g.closePath();
  g.fill();g.restore();
  g.font='11px Manrope,Arial,sans-serif';g.fillText('N',24,41);
}
