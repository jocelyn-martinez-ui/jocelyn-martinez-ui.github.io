// Node 24+, kiwi-schema 0.5.0 and fflate 0.8.2. Read and write actual .fig scene records.
const fs = require('node:fs');
const zlib = require('node:zlib');
const {unzipSync,zipSync,strToU8} = require('fflate');
const kiwi = require('kiwi-schema');
const [mode, source, dest] = process.argv.slice(2);
if (!['seed','finish','inspect'].includes(mode) || !source || (mode!=='inspect'&&!dest)) throw Error('Use seed input.fig seed.fig, finish built.fig final.fig, or inspect input.fig');
const files = unzipSync(new Uint8Array(fs.readFileSync(source)));
const canvas = Buffer.from(files['canvas.fig']);
if (canvas.toString('ascii',0,8)!=='fig-kiwi') throw Error('Expected a Figma canvas.');
const schemaLength=canvas.readUInt32LE(12);
const messageOffset=16+schemaLength;
const schema=kiwi.decodeBinarySchema(zlib.inflateRawSync(canvas.subarray(16,messageOffset)));
const codec=kiwi.compileSchema(schema);
const message=codec.decodeMessage(zlib.zstdDecompressSync(canvas.subarray(messageOffset+4)));
if(mode==='seed') {
  const first=message.nodeChanges.find(n=>n.type==='CANVAS'&&!n.internalOnly);
  message.nodeChanges=message.nodeChanges.filter(n=>n.type==='DOCUMENT'||n===first||(n.type==='CANVAS'&&n.internalOnly));
  message.blobs=[];
  Object.keys(files).filter(p=>p.startsWith('images/')).forEach(key=>delete files[key]);
  const meta=JSON.parse(Buffer.from(files['meta.json']).toString());
  meta.file_name='BRUME – Anatomy of Light · production masters';
  files['meta.json']=strToU8(JSON.stringify(meta));
}
const nodes=message.nodeChanges;
const signature=n=>[n.fontName.family,n.fontName.style,n.fontSize,n.letterSpacing.value].join('|');
if(mode==='finish'){
  const title='BRUME – Anatomy of Light · production masters';
  const meta=JSON.parse(Buffer.from(files['meta.json']).toString());
  meta.file_name=title;
  files['meta.json']=strToU8(JSON.stringify(meta));
  nodes.find(n=>n.type==='DOCUMENT').name=title;
  // OpenPencil 0.17 retains export choices in its own metadata. Also write the standard fields.
  const styles=new Map(nodes.filter(n=>n.styleType==='TEXT').map(n=>[signature(n),n.guid]));
  for(const n of nodes) {
    // Imported SVG wrappers can acquire a default white canvas during serialization.
    if(n.type==='FRAME'&&['Twenty-one registered ribs','Plum light register','Ivory light register'].includes(n.name)) {
      n.fillPaints=[];n.backgroundPaints=[];n.backgroundEnabled=false;
      if(n.backgroundColor) n.backgroundColor.a=0;
    }
    if(n.type==='TEXT'&&!n.styleType) {
      const style=styles.get(signature(n));
      if(!style) throw Error('Missing typography style: '+n.name);
      n.styleIdForText={guid:style};
    }
    const record=n.pluginData?.find(p=>p.pluginID==='open-pencil'&&p.key==='exportSettings');
    if(record) n.exportSettings=JSON.parse(record.value).map(x=>({
      imageType:{jpg:'JPEG',png:'PNG',svg:'SVG'}[x.format],suffix:x.suffix||'',
      constraint:{type:'CONTENT_SCALE',value:x.scale||1},contentsOnly:true,
      ...(x.format==='svg'?{svgOutlineText:false}:{})
    }));
  }
}
if(mode==='inspect') {
  const visible=nodes.filter(n=>n.type==='CANVAS'&&!n.internalOnly);
  const fmt=n=>nodes.filter(x=>x.type===n);
  const masters=fmt('SYMBOL').filter(n=>n.name.startsWith('Display /'));
  console.log(JSON.stringify({
    pages:visible.map(n=>n.name),
    assets:Object.keys(files).filter(n=>n.startsWith('images/')).length,
    masters:masters.map(n=>({name:n.name,size:n.size,presets:n.exportSettings?.map(s=>s.imageType),textProperties:n.componentPropDefs?.filter(p=>p.type==='TEXT').length})),
    sets:nodes.filter(n=>n.isStateGroup).map(n=>n.name),
    autoLayout:fmt('SYMBOL').filter(n=>n.stackMode==='HORIZONTAL').map(n=>n.name),
    variableTypes:fmt('VARIABLE').map(n=>n.variableResolvedType),
    colorBoundLayers:nodes.filter(n=>n.fillPaints?.some(p=>p.colorVar?.value?.alias)).length,
    constraints:nodes.filter(n=>n.horizontalConstraint||n.verticalConstraint).length,
    namedTextStyles:nodes.filter(n=>n.styleType==='TEXT').length,
    textLayers:fmt('TEXT').filter(n=>!n.styleType).length,
    linkedTextLayers:fmt('TEXT').filter(n=>n.styleIdForText).length,
    instances:fmt('INSTANCE').length
  },null,2));process.exit(0);
}
const encoded=zlib.zstdCompressSync(Buffer.from(codec.encodeMessage(message)));
const count=Buffer.alloc(4);count.writeUInt32LE(encoded.length);
files['canvas.fig']=Buffer.concat([canvas.subarray(0,messageOffset),count,encoded]);
fs.writeFileSync(dest,zipSync(files,{level:0}));
