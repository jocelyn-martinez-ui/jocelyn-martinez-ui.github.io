/* Assemble a standard, uncompressed ZIP from the actual published deliverables. */
const crcTable=Uint32Array.from({length:256},(_,i)=>{let value=i;for(let bit=0;bit<8;bit++)value=(value>>>1)^((value&1)?0xedb88320:0);return value>>>0});
function checksum(bytes){let value=0xffffffff;for(const byte of bytes)value=(value>>>8)^crcTable[(value^byte)&255];return (value^0xffffffff)>>>0}
function header(size,fields){const bytes=new Uint8Array(size),view=new DataView(bytes.buffer);for(const [pos,width,n] of fields)view[width===4?'setUint32':'setUint16'](pos,n,true);return bytes}
function pack(items){const contents=[],directory=[];let offset=0,directorySize=0;
 for(const [path,data] of items){const name=new TextEncoder().encode(path),crc=checksum(data),len=data.length;
 const local=header(30,[[0,4,0x04034b50],[4,2,20],[6,2,2048],[12,2,0x5c81],[14,4,crc],[18,4,len],[22,4,len],[26,2,name.length]]);
 const central=header(46,[[0,4,0x02014b50],[4,2,20],[6,2,20],[8,2,2048],[14,2,0x5c81],[16,4,crc],[20,4,len],[24,4,len],[28,2,name.length],[42,4,offset]]);
 contents.push(local,name,data);directory.push(central,name);offset+=30+name.length+len;directorySize+=46+name.length}
 const end=header(22,[[0,4,0x06054b50],[8,2,items.length],[10,2,items.length],[12,4,directorySize],[16,4,offset]]);
 return new Blob([...contents,...directory,end],{type:'application/zip'})
}
const button=document.querySelector('#build-edition'),statusNode=document.querySelector('#bundle-status'),download=document.querySelector('#save-edition');
button.addEventListener('click',async()=>{button.disabled=true;download.hidden=true;try{const index=await fetch('asset-inventory.csv');if(!index.ok)throw Error();const raw=await index.text();const paths=raw.trimEnd().split(/\r?\n/).slice(1).map(line=>line.split(',')[0]);const items=[];let completed=0,next=0;
 await Promise.all(Array.from({length:4},async()=>{while(next<paths.length){let i=next++;let response=await fetch(new URL('../../'+paths[i],document.baseURI));if(!response.ok)throw Error();items[i]=[paths[i],new Uint8Array(await response.arrayBuffer())];statusNode.textContent='Preparing '+(++completed)+' of '+paths.length+' files.'}}));
 const encode=s=>new TextEncoder().encode(s);items.push(['hope-college/handoff/asset-inventory.csv',encode(raw)],['START-HERE.txt',encode('Open hope-college/index.html from a local static server. Portfolio-wide navigation uses the published site. The inventory identifies the files in this edition. The source desk ZIP is distributed separately at https://jocelyn-martinez-ui.github.io/hope-college/downloads/room-to-learn-campaign.zip')]);
 if(download.href.startsWith('blob:'))URL.revokeObjectURL(download.href);download.href=URL.createObjectURL(pack(items));download.hidden=false;download.focus();statusNode.textContent='The complete campaign ZIP is ready.'}catch{statusNode.textContent='The download could not be assembled. Retry, or use a discipline download above.'}finally{button.disabled=false}});
