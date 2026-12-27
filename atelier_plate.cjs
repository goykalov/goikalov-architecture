// Build only the analytical plates. The ten photographs are never modified here.
// Project the sketch mesh onto the unrolled wall, cove and ceiling in millimetres.
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
const dest=path.join(__dirname,'dist/work/baroque-atelier');
const scale=0.36,W=8500*scale,H=8000*scale;
async function project(key){
 const bin=fs.readFileSync(key+'.mesh');
 const n=bin.readUInt32LE(0),m=bin.readUInt32LE(4);
 const xyz=new Float32Array(bin.buffer,bin.byteOffset+8,n);
 const faces=new Uint32Array(bin.buffer,bin.byteOffset+8+4*n,m);
 const depth=new Float32Array(W*H),light=new Float32Array(W*H);
 for(let i=0;i<n;i+=3){
   xyz[i]=(xyz[i]+4250)*scale; xyz[i+1]=(6350-xyz[i+1])*scale; xyz[i+2]*=scale;
 }
 for(let i=0;i<m;i+=3){
   const ia=faces[i]*3,ib=faces[i+1]*3,ic=faces[i+2]*3;
   const x=xyz[ia],y=xyz[ia+1],z=xyz[ia+2],x1=xyz[ib],y1=xyz[ib+1],x2=xyz[ic],y2=xyz[ic+1];
   const u=x1-x,v=y1-y,w=xyz[ib+2]-z, a=x2-x,b=y2-y,c=xyz[ic+2]-z;
   const nz=u*b-v*a;
   if(Math.abs(nz)<0.00001)continue;
   const nx=v*c-w*b,ny=w*a-u*c;
   const lum=Math.max(0,(-.52*nx-.57*ny+.635*nz)*Math.sign(nz)/Math.hypot(nz,nx,ny));
   const x0=Math.max(0,Math.ceil(Math.min(x,x1,x2))),endX=Math.min(W-1,Math.floor(Math.max(x,x1,x2)));
   const y0=Math.max(0,Math.ceil(Math.min(y,y1,y2))),endY=Math.min(H-1,Math.floor(Math.max(y,y1,y2)));
   for(let r=y0;r<=endY;r++)for(let q=x0;q<=endX;q++){
     const l=((q-x)*b-(r-y)*a)/nz,h=(u*(r-y)-v*(q-x))/nz;
     if(l< -1e-5||h< -1e-5||l+h>1.00001)continue;
     const j=r*W+q,d=z+l*w+h*c;
     if(d>depth[j]){depth[j]=d;light[j]=lum}
   }
 }
 const rgba=Buffer.alloc(W*H*4);
 for(let j=0;j<W*H;j++)if(depth[j]>0){
   let shadow=1;
   for(let t=2;t<=36;t+=2)if(depth[j-t*W-t]>depth[j]+t*1.35+0.5){shadow=.62;break}
   const value=Math.min(255,(95+145*light[j]+21*Math.min(1,depth[j]/22))*shadow);
   rgba[4*j]=value;rgba[4*j+1]=value*.96;rgba[4*j+2]=value*.87;rgba[4*j+3]=255;
 }
 const result=await sharp(rgba,{raw:{width:W,height:H,channels:4}}).resize(2040).webp({quality:93,alphaQuality:94,effort:5}).toFile(path.join(dest,key+'.webp'));
 console.log(key,result.size)
}
(async()=>{for(const k of ['portal','corners','axis'])await project(k)})().catch(err=>{console.error(err);process.exitCode=1});
