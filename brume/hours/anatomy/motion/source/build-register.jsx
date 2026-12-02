/*
  BRUME / The anatomy of light — After Effects register reconstruction.
  File > Scripts > Run Script File. Creates one new composition in the current
  project. The authored vector layers, middle-band offset, light keys and live
  chapter titles can be edited independently. No media is imported or saved.
*/
(function () {
    app.beginUndoGroup("Build BRUME light register");
    try {
        if (!app.project) app.newProject();
        var comp = app.project.items.addComp("BRUME • Register motion study", 1280, 720, 1, 24, 24);
        comp.bgColor = [0.066, 0.059, 0.088];
        var xs = [5,12,19,26,34,42,50,58,66,74,82,91,101,112,123,135,148,161,175,190,205];
        var tops = [32.3,25,20.7,17.5,14.6,12.3,10.4,8.8,7.6,6.6,5.9,5.3,5,5.1,5.5,6.5,8.2,10.6,14.3,20.2,32.3];
        var times = [0,3.55,4.45,8.55,9.45,13.55,14.45,18.55,19.45,24];
        var phase = [0,0,1,1,2,2,3,3,0,0];
        var colours = [[.82,.61,.70],[.82,.80,.70],[.79,.50,.26],[.69,.38,.46]];
        var holder = comp.layers.addNull();
        holder.name = "Register / angle and placement";
        holder.property("ADBE Transform Group").property("ADBE Position").setValue([927,352]);
        holder.property("ADBE Transform Group").property("ADBE Anchor Point").setValue([106,50]);
        holder.property("ADBE Transform Group").property("ADBE Scale").setValue([305,305]);
        holder.property("ADBE Transform Group").property("ADBE Rotate Z").setValue(-11.75);

        function rect(layer, title, x, y, width, height) {
            var group=layer.property("ADBE Root Vectors Group").addProperty("ADBE Vector Group");
            group.name=title;
            var parts=group.property("ADBE Vectors Group");
            var box=parts.addProperty("ADBE Vector Shape - Rect");
            box.property("ADBE Vector Rect Size").setValue([width,height]);
            box.property("ADBE Vector Rect Position").setValue([x+width/2,y+height/2]);
            var fill=parts.addProperty("ADBE Vector Graphic - Fill");
            var colour=fill.property("ADBE Vector Fill Color");
            var k;
            for (k=0;k<times.length;k++) colour.setValueAtTime(times[k],colours[phase[k]]);
            return group;
        }
        for(var i=0;i<xs.length;i++) {
            var rib=comp.layers.addShape();
            rib.name="Rib "+("0"+(i+1)).slice(-2);
            rib.parent=holder;
            var transform=rib.property("ADBE Transform Group");
            transform.property("ADBE Position").setValue([0,0]);
            transform.property("ADBE Anchor Point").setValue([0,0]);
            var width=.78*(i===20 ? 14 : xs[i+1]-xs[i]);
            rect(rib,"Upper face",xs[i],tops[i],width,45-tops[i]);
            var middle=rect(rib,"Refracted band",xs[i]+6,45,width,12);
            middle.property("ADBE Vector Transform Group").property("ADBE Vector Position").expression=
                "[1.65*Math.sin(4*Math.PI*time/24),0]";
            rect(rib,"Lower face",xs[i],57,width,100-tops[i]-57);
            transform.property("ADBE Opacity").expression=
                "var beam=102+93*Math.sin(2*Math.PI*time/24); 37+63*Math.exp(-Math.pow(("+xs[i]+"-beam)/52,2));";
        }
        function makeText(title,text,x,y,size,font,inPoint,outPoint,colour) {
            var layer=comp.layers.addText(text);
            layer.name=title;
            var textProp=layer.property("ADBE Text Properties").property("ADBE Text Document");
            var doc=textProp.value; doc.fontSize=size;
            try { doc.font=font; } catch (err) {}
            doc.fillColor=colour||[.96,.95,.92]; textProp.setValue(doc);
            layer.property("ADBE Transform Group").property("ADBE Position").setValue([x,y]);
            layer.inPoint=inPoint; layer.outPoint=outPoint;
            return layer;
        }
        makeText("Wordmark","BRUME",59,82,40,"DMSans-Bold",0,24);
        var chapters=[
            [0,4,"The anatomy","of light.","BORROWED HOURS"],
            [4,9,"Ivory","diffuses.","IVORY  /  07:10"],
            [9,14,"Amber","transmits.","AMBER  /  16:40"],
            [14,19,"Plum","holds.","PLUM  /  20:15"],
            [19,24,"The anatomy","of light.","BORROWED HOURS"]
        ];
        for (var c=0;c<chapters.length;c++) {
            var e=chapters[c];
            makeText("Title / "+e[2],e[2],59,320,106,"BarlowCondensed-ExtraBold",e[0],e[1]);
            makeText("Italic / "+e[3],e[3],63,425,103,"Newsreader-Italic",e[0],e[1]);
            makeText("Caption / "+e[4],e[4],59,184,19,"IBMPlexMono-Regular",e[0],e[1],[.84,.95,.42]);
        }
        holder.moveToEnd();
        comp.openInViewer();
    } finally {
        app.endUndoGroup();
    }
}());
