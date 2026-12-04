#target aftereffects
/* Room to Learn. Run from the expanded kit. Each film opens as an editable composition. */
(function () {
    var base = File($.fileName).parent.parent;
    var cuefile = File(base + "/source/motion-layout.json");
    if (!cuefile.open("r")) throw new Error("Extract the full kit before running the script.");
    cuefile.encoding = "UTF-8";
    var films = eval("(" + cuefile.read() + ")"); cuefile.close();
    if (!app.project) app.newProject();
    var folders = app.project.items.addFolder("Room to Learn — portfolio motion");
    var cache = {}, fonts = {serif:"LiberationSerif", italic:"LiberationSerif-Italic", cap:"LiberationSans-Bold", sans:"LiberationSans"};
    function color(hex) {
        return [parseInt(hex.substr(1,2),16)/255,parseInt(hex.substr(3,2),16)/255,parseInt(hex.substr(5,2),16)/255];
    }
    function timing(layer, a, b) { layer.inPoint = a; layer.outPoint = b; }
    function pos(layer, x, y) {
        var tr = layer.property("ADBE Transform Group");
        tr.property("ADBE Anchor Point").setValue([0,0]);
        tr.property("ADBE Position").setValue([x,y]);
        return tr;
    }
    function solid(comp, name, fill, w, h, x, y, a, b) {
        var l = comp.layers.addSolid(color(fill), name, Math.max(1,Math.round(w)), Math.max(1,Math.round(h)), 1, comp.duration);
        pos(l,x,y); timing(l,a,b); return l;
    }
    function textLayer(comp, item, a, b) {
        var layer = comp.layers.addText(item.text); timing(layer,a,b);
        var source = layer.property("ADBE Text Properties").property("ADBE Text Document");
        var doc = source.value; doc.font = fonts[item.face]; doc.fontSize = item.size;
        doc.applyFill = true; doc.fillColor = color(item.color); doc.applyStroke = false;
        source.setValue(doc);
        var tr = pos(layer,item.x,item.y);
        var start = a + item.delay;
        var opacity = tr.property("ADBE Opacity");
        opacity.setValueAtTime(a,0);
        opacity.setValueAtTime(start,0);
        opacity.setValueAtTime(start+.64,100);
        if (item.rise) {
            tr.property("ADBE Position").setValueAtTime(start,[item.x,item.y+item.rise]);
            tr.property("ADBE Position").setValueAtTime(start+.64,[item.x,item.y]);
        }
        return layer;
    }
    function footage(name) {
        if (!cache[name]) {
            var f = File(base + "/motion/plates/" + name);
            if (!f.exists) throw new Error("Missing plate " + name);
            var io = new ImportOptions(f); cache[name] = app.project.importFile(io);
            cache[name].parentFolder = folders;
        }
        return cache[name];
    }
    function maskShape(w,h) {
        var s = new Shape(); s.vertices = [[0,0],[w,0],[w,h],[0,h]];
        s.inTangents = [[0,0],[0,0],[0,0],[0,0]];
        s.outTangents = [[0,0],[0,0],[0,0],[0,0]];
        s.closed = true; return s;
    }
    app.beginUndoGroup("Rebuild Room to Learn");
    try {
        for (var i=0; i<films.length; i++) {
            var f=films[i], dur=f.shots[f.shots.length-1].b;
            var comp=app.project.items.addComp(f.name,f.w,f.h,1,dur,f.fps);
            comp.parentFolder=folders;
            for (var j=0; j<f.shots.length; j++) {
                var s=f.shots[j], p, t;
                solid(comp,"Paper / shot "+(j+1),s.bg,f.w,f.h,0,0,s.a,s.b);
                for (var k=0;k<s.rules.length;k++) {
                    p=s.rules[k]; solid(comp,"Folio rule",s.ink,p[2],p[3],p[0],p[1],s.a,s.b);
                }
                if(s.figure) {
                    p=s.figure; var im=footage(p.file), l=comp.layers.add(im); timing(l,s.a+p.delay,s.b);
                    var tr=pos(l,p.x,p.y); var factor=p.w/im.width*100;
                    tr.property("ADBE Scale").setValue([factor,factor]);
                    tr.property("ADBE Position").setValueAtTime(s.a+p.delay,[p.x+p.travel,p.y]);
                    tr.property("ADBE Position").setValueAtTime(s.a+p.delay+.78,[p.x,p.y]);
                    var mask=l.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
                    var shape=mask.property("ADBE Mask Shape");
                    shape.setValueAtTime(s.a+p.delay,maskShape(1,im.height));
                    shape.setValueAtTime(s.a+p.delay+.78,maskShape(im.width,im.height));
                }
                for (var n=0;n<s.texts.length;n++) textLayer(comp,s.texts[n],s.a,s.b);
                if(s.counter) {
                    p=s.counter;
                    var ct=textLayer(comp,{text:"0",face:"serif",x:p.x,y:p.y,color:"#F46A1F",size:p.size,rise:0,delay:0},s.a,s.b);
                    var st=ct.property("ADBE Text Properties").property("ADBE Text Document");
                    st.expression="Math.round(clamp((time-"+(s.a+.28)+")/"+p.duration+",0,1)*"+p.max+").toString();";
                    for (var bi=0;bi<s.bars.length;bi++) {
                        var b=s.bars[bi];
                        solid(comp,"Folio "+(bi+1),s.ink,b[2],b[3],b[0],b[1],s.a,s.b);
                        solid(comp,"Folio interior",s.bg,b[2]-4,b[3]-4,b[0]+2,b[1]+2,s.a,s.b);
                        if(b[4]){
                            var fill=solid(comp,"Ten example gifts","#F46A1F",b[2]-6,b[3]-6,b[0]+3,b[1]+3,s.a,s.b);
                            var scale=fill.property("ADBE Transform Group").property("ADBE Scale");
                            var begin=s.a+.28+bi*p.duration/6;
                            scale.setValueAtTime(begin,[0,100]); scale.setValueAtTime(begin+p.duration/6,[100,100]);
                        }
                    }
                }
            }
        }
    } finally {app.endUndoGroup();}
})();
