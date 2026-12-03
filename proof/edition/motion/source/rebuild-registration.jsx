/* PROOF – editable registration + crop studies. File > Scripts > Run Script File.
   Creates new compositions in the current project. Does not alter existing items. */
(function () {
    app.beginUndoGroup("Build PROOF motion studies");
    try {
        if (!app.project) app.newProject();
        var group = app.project.items.addFolder("PROOF – editable motion studies");
        var ink = [25/255,26/255,23/255], bone = [242/255,238/255,228/255];
        var orange = [1,86/255,53/255];
        var fps = 24, W = 1280, H = 720;
        function comp(name, duration) {
            var item = app.project.items.addComp(name,W,H,1,duration,fps);
            item.parentFolder = group;
            item.motionBlur = true;
            item.shutterAngle = 120;
            return item;
        }
        function field(target,name,col) {
            return target.layers.addSolid(col,name,W,H,1,target.duration);
        }
        function addType(target,name,body,fontName,size,color,position) {
            var layer = target.layers.addText(body);
            layer.name = name;
            var prop = layer.property("ADBE Text Properties").property("ADBE Text Document");
            var doc = prop.value;
            doc.font = fontName;
            doc.fontSize = size;
            doc.applyFill = true;
            doc.fillColor = color;
            prop.setValue(doc);
            layer.property("ADBE Transform Group").property("ADBE Position").setValue(position);
            return layer;
        }
        function ease(prop,n) {
            var inEase=[],outEase=[];
            for (var j=0;j<n;j++) {
                inEase.push(new KeyframeEase(0,66));
                outEase.push(new KeyframeEase(0,66));
            }
            for (var k=1;k<=prop.numKeys;k++) prop.setTemporalEaseAtKey(k,inEase,outEase);
        }
        var reg = comp("01 / Registration – editable plates",5);
        field(reg,"Orange stock",orange);
        var root = reg.layers.addNull(); root.name = "Plate pair / shared origin";
        var under = addType(reg,"Light impression","R","NimbusSans-Bold",482,bone,[109,519]);
        var key = addType(reg,"Key impression","R","NimbusSans-Bold",482,ink,[109,519]);
        under.parent=root; key.parent=root;
        var pos=under.property("ADBE Transform Group").property("ADBE Position");
        var solved=pos.value;
        pos.setValueAtTime(19/fps,[solved[0]+106,solved[1]-10]);
        pos.setValueAtTime(86/fps,solved);
        ease(pos,1); under.motionBlur=true;
        addType(reg,"Opening line","Two plates.","NimbusSans-Bold",48,ink,[716,308]);
        addType(reg,"Closing line","One edge.","P052-Italic",53,ink,[718,375]);
        addType(reg,"Section","PROOF  /  REGISTRATION","NimbusMonoPS-Regular",20,ink,[39,50]);
        var paper=comp("02 / Aperture – editable matte",4.5);
        field(paper,"Bone stock",bone);
        var directory=File($.fileName).parent;
        var image=new File(directory.fsName+"/plates/detail-spread.webp");
        // Adobe applications differ in WebP import support. A standard JPEG plate is supplied in the ZIP.
        var jpeg=new File(directory.fsName+"/plates/detail-spread.jpg");
        if (jpeg.exists) image=jpeg;
        if (image.exists) {
            var footage=app.project.importFile(new ImportOptions(image));
            footage.parentFolder=group;
            var window=paper.layers.add(footage);
            window.name="Artwork / slide behind aperture";
            var xf=window.property("ADBE Transform Group");
            xf.property("ADBE Scale").setValue([108,108]);
            var move=xf.property("ADBE Position");
            move.setValueAtTime(0,[871,362]);move.setValueAtTime(78/fps,[765,381]);
            ease(move,1);window.motionBlur=true;
            var matte=paper.layers.addSolid([1,1,1],"Fixed rectangular aperture",W,H,1,paper.duration);
            var mask=matte.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
            function aperture(right) {
                var shape=new Shape();
                shape.vertices=[[695,112],[right,112],[right,634],[695,634]];
                shape.inTangents=[[0,0],[0,0],[0,0],[0,0]];shape.outTangents=shape.inTangents;
                shape.closed=true;return shape;
            }
            var path=mask.property("ADBE Mask Shape");
            path.setValueAtTime(0,aperture(706));
            path.setValueAtTime(16/fps,aperture(1112));
            window.trackMatteType=TrackMatteType.ALPHA;
        }
        addType(paper,"Lead","The frame","NimbusSans-Bold",85,ink,[38,285]);
        addType(paper,"Turn","selects.","P052-Italic",91,ink,[42,395]);
        var master=comp("03 / Registration and aperture – assembly",9.5);
        var r=master.layers.add(reg);r.startTime=0;
        var p=master.layers.add(paper);p.startTime=5;
        master.openInViewer();
    } finally {app.endUndoGroup();}
}());
