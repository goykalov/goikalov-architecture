// Remove Blender file paths from exported input PNGs. Keep IDAT bytes intact.
const fs=require("fs"),path=require("path"),dir=path.resolve(__dirname,"../input");
for(const f of fs.readdirSync(dir).filter(n=>/^um_(base|revision)_(model|depth|mask)\.png$/.test(n))){
  const file=path.join(dir,f),b=fs.readFileSync(file),chunks=[b.subarray(0,8)];
  for(let i=8;i<b.length;){
    const end=i+12+b.readUInt32BE(i),kind=b.toString('ascii',i+4,i+8);
    if(!['eXIf','tEXt','zTXt','iTXt','tIME'].includes(kind))chunks.push(b.subarray(i,end));
    i=end;
  }
  fs.writeFileSync(file,Buffer.concat(chunks));
}
