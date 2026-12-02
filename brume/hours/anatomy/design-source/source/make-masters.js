// Run against an empty staging document. prepare.py embeds production crops and vector paths above.
const page = figma.currentPage;
page.name = "Anatomy of Light · production masters";
for (const node of [...page.children]) node.remove();
const rgb = hex => {
  const n = Number.parseInt(hex.slice(1), 16);
  return {r: (n >> 16 & 255)/255, g: (n >> 8 & 255)/255, b: (n & 255)/255};
};
const collection = figma.variables.createVariableCollection("BRUME · Anatomy of Light");
const mode = collection.defaultModeId;
const colors = {
  "#151523":"Type/Ink", "#F5F4EE":"Surface/Chalk", "#D8F36A":"Action/Signal",
  "#392536":"Surface/Mulberry", "#E5B3BA":"Mark/Plum", "#54584F":"Mark/Ivory",
  "#253528":"Ink/Ivory", "#33291C":"Ink/Amber", "#FFE9DA":"Ink/Plum"
};
const swatches = {};
for (const [hex, name] of Object.entries(colors)) {
  const variable = figma.variables.createVariable(name, collection, "COLOR");
  variable.setValueForMode(mode, rgb(hex));
  swatches[hex] = variable;
}
function paint(hex) {
  const solid = {type:"SOLID", color:rgb(hex)};
  const token = swatches[hex.toUpperCase()];
  return token ? figma.variables.setBoundVariableForPaint(solid,"color",token) : solid;
}
const padTokens = {};
const insets = Object.values(INPUT.masters).map(layers =>
  layers.find(l => l.name === "Action label").x - layers.find(l => l.name === "Action ground").x
);
for (const num of new Set(insets)) {
  const token = figma.variables.createVariable("Inset/" + num, collection, "FLOAT");
  token.setValueForMode(mode, num);
  padTokens[num] = token;
}
const styles = {};
async function label(layer, parent) {
  const key = layer.font + "/" + layer.size + "/" + (layer.tracking || 0);
  let style = styles[key];
  if (!style) {
    await figma.loadFontAsync(layer.face);
    style = figma.createTextStyle();
    style.name = "BRUME/" + layer.font + "/" + layer.size;
    style.fontName = layer.face;
    style.fontSize = layer.size;
    style.lineHeight = {unit:"PERCENT", value:100};
    style.letterSpacing = {unit:"PIXELS", value:layer.tracking || 0};
    styles[key] = style;
  }
  const node = figma.createText();
  parent.appendChild(node);
  node.name = layer.name;
  await node.setTextStyleIdAsync(style.id);
  node.fontName = layer.face; node.fontSize = layer.size;
  node.lineHeight = {unit:"PERCENT", value:100};
  node.letterSpacing = {unit:"PIXELS", value:layer.tracking || 0};
  node.characters = layer.text;
  node.textAutoResize = "WIDTH_AND_HEIGHT";
  node.fills = [paint(layer.color)];
  node.x = layer.x; node.y = layer.top;
  return node;
}
function move(node,x,y,w,h) {
  node.resize(w,h);
  node.x=x; node.y=y;
}
const transparent = node => { node.fills=[]; node.strokes=[]; };
const buttons = {};
const buttonComponents = [];
let bx=0;
for (const [size,layers] of Object.entries(INPUT.masters)) {
  const ground=layers.find(l=>l.name==="Action ground");
  const type=layers.find(l=>l.name==="Action label");
  const node=figma.createComponent();
  node.name="Size="+size;
  node.description="Live label and color-bound background; the ad's full canvas is the delivery click target.";
  node.fills=[paint(ground.color)];
  node.layoutMode="HORIZONTAL"; node.primaryAxisSizingMode="FIXED";
  node.counterAxisSizingMode="FIXED"; node.primaryAxisAlignItems="MIN";
  node.counterAxisAlignItems="CENTER";
  const inset=type.x-ground.x;
  node.paddingLeft=inset; node.paddingRight=inset;
  if (padTokens[inset]) {
    node.setBoundVariable("paddingLeft", padTokens[inset]);
    node.setBoundVariable("paddingRight", padTokens[inset]);
  }
  const txt=await label({...type,x:0,top:0}, node);
  const property=node.addComponentProperty("Label","TEXT",type.text);
  txt.componentPropertyReferences={characters:property};
  move(node,bx,0,ground.w,ground.h);
  bx+=ground.w+28;
  buttons[size]=node;buttonComponents.push(node);
}
const ctas=figma.combineAsVariants(buttonComponents,page);
ctas.name="Compare finishes · CTA";
ctas.x=0; ctas.y=390;
ctas.description="Placement-specific insets and native-size text share one label.";
const markComponents=[];
let mx=0;
for (const [finish,markup] of Object.entries(INPUT.registers)) {
  const shape=figma.createNodeFromSvg(markup.replace('viewBox=', 'width="216" height="100" viewBox='));
  const component=figma.createComponent();
  component.name="Finish="+finish[0].toUpperCase()+finish.slice(1);
  component.fills=[paint(finish==="plum"?"#392536":"#F5F4EE")];
  component.appendChild(shape); transparent(shape);
  shape.x=0;shape.y=0;shape.name="Twenty-one registered ribs";
  const ink={ivory:"#253528",amber:"#33291C",plum:"#FFE9DA"}[finish];
  for (const path of shape.findAll(n=>n.type==="VECTOR")) {
    if (path.strokes.length) path.strokes=[paint(ink)];
  }
  shape.constraints={horizontal:"SCALE",vertical:"SCALE"};
  move(component,mx,0,216,100); mx+=240;markComponents.push(component);
}
const marks=figma.combineAsVariants(markComponents,page);
marks.name="Ribbed register · finish";marks.x=0;marks.y=510;
marks.description="The proof chip carries the finish ink and surface. The editable vector inside is the exportable artwork.";
for(const m of markComponents) {
  m.children[0].exportSettings=[{format:"SVG",suffix:"-register",svgOutlineText:false}];
}
const map={"300x250":[0,0],"728x90":[356,0],"320x50":[356,150]};
const masters=[];
for(const [size,layers] of Object.entries(INPUT.masters)) {
  const [w,h]=size.split("x").map(Number);
  const master=figma.createComponent();
  master.name="Display / "+size;
  master.description="Native-size A master. Duplicate as an instance to edit the headline and return to the canonical campaign export for release.";
  master.clipsContent=true;
  const [left,top]=map[size];
  move(master,left,top,w,h); transparent(master);
  for(const layer of layers) {
    if(layer.name==="Action label") continue;
    if(layer.name==="Action ground") {
      const cta=buttons[size].createInstance(); master.appendChild(cta);
      cta.name="Compare finishes";cta.x=layer.x;cta.y=layer.y;
      cta.constraints={horizontal:"MAX",vertical:size==="320x50"?"STRETCH":"MAX"};
    } else if(layer.kind==="text") {
      const text=await label(layer,master);
      const prop=master.addComponentProperty(layer.name,"TEXT",layer.text);
      text.componentPropertyReferences={characters:prop};
    } else if(layer.kind==="register") {
      const mark=figma.createNodeFromSvg(layer.svg);master.appendChild(mark);transparent(mark);
      mark.name=layer.name;mark.x=layer.x;mark.y=layer.y;
      const path=mark.findOne(n=>n.type==="VECTOR");
      if(path&&path.strokes.length)path.strokes=[paint(layer.color)];
    } else {
      const rect=figma.createRectangle();master.appendChild(rect);
      rect.name=layer.name;move(rect,layer.x,layer.y,layer.w,layer.h);
      if(layer.kind==="photo") {
        const image=figma.createImage(figma.base64Decode(layer.image));
        rect.fills=[{type:"IMAGE",imageHash:image.hash,scaleMode:"FILL"}];
      } else {
        rect.fills=[paint(layer.color)];
        if(layer.w===w&&layer.h===h) rect.constraints={horizontal:"STRETCH",vertical:"STRETCH"};
      }
    }
  }
  master.exportSettings=[{format:"PNG",suffix:"-proof",constraint:{type:"SCALE",value:1}},
                         {format:"JPG",suffix:"-delivery",constraint:{type:"SCALE",value:1}}];
  masters.push({id:master.id,size});
}
return {masters,cta:ctas.id,marks:marks.id,variables:Object.keys(swatches).length+Object.keys(padTokens).length,styles:Object.keys(styles).length};
