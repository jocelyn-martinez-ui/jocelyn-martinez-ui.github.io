/* PROOF Issue 01. Run this JSX from the extracted motion handoff in After Effects.
   The three studies expose the masks, type impressions and shared page hinge. */
(function () {
    var fps = 24, w = 1280, h = 720;
    var ink = [25/255, 26/255, 23/255], bone = [242/255, 238/255, 228/255];
    var vermilion = [1, 86/255, 53/255];
    var directory = new Folder(File($.fileName).parent.fsName + "/plates");
    var sourceNames = ["acetate.jpg", "spread-material.jpg", "issue-cover.jpg"];
    var sources = [], i;
    for (i = 0; i < sourceNames.length; i++) {
        sources[i] = new File(directory.fsName + "/" + sourceNames[i]);
        if (!sources[i].exists) {
            alert("Extract the complete motion handoff ZIP before running this script. Missing " + sources[i].fsName);
            return;
        }
    }

    app.beginUndoGroup("Create the three PROOF motion studies");
    try {
        if (!app.project) app.newProject();
        var group = app.project.items.addFolder("PROOF / The Turning Edge");
        function importPlate(file) {
            var item = app.project.importFile(new ImportOptions(file));
            item.parentFolder = group;
            return item;
        }
        function comp(name, width, height, frames) {
            var item = app.project.items.addComp(name, width, height, 1, frames/fps, fps);
            item.parentFolder = group;
            return item;
        }
        function transform(layer, key) {
            return layer.property("ADBE Transform Group").property(key);
        }
        function solid(target, name, rgb) {
            return target.layers.addSolid(rgb, name, w, h, 1, target.duration);
        }
        function text(target, name, body, size, rgb, xy) {
            var layer = target.layers.addText(body);
            layer.name = name;
            var prop = layer.property("ADBE Text Properties").property("ADBE Text Document");
            var style = prop.value;
            style.font = "NimbusSans-Bold";
            style.fontSize = size; style.fillColor = rgb; style.applyFill = true;
            prop.setValue(style);
            transform(layer, "ADBE Position").setValue(xy);
            return layer;
        }
        function animate(prop, keys) {
            // Temporal speed for a spatial property is a single scalar.
            var dimensions = prop.propertyValueType === PropertyValueType.TwoD ? 2 :
                (prop.propertyValueType === PropertyValueType.ThreeD ? 3 : 1);
            var curves = [], j;
            for (j = 0; j < dimensions; j++) curves.push(new KeyframeEase(0, 65));
            for (j = 0; j < keys.length; j++) prop.setValueAtTime(keys[j][0]/fps, keys[j][1]);
            for (j = 1; j <= keys.length; j++) prop.setTemporalEaseAtKey(j, curves, curves);
        }
        function rectangle(x0, y0, x1, y1) {
            var path = new Shape();
            path.vertices = [[x0,y0],[x1,y0],[x1,y1],[x0,y1]];
            path.inTangents = [[0,0],[0,0],[0,0],[0,0]];
            path.outTangents = [[0,0],[0,0],[0,0],[0,0]];
            path.closed = true;
            return path;
        }
        function note(target, frame, label) {
            target.markerProperty.setValueAtTime(frame/fps, new MarkerValue(label));
        }
        var acetate = importPlate(sources[0]), spread = importPlate(sources[1]), cover = importPlate(sources[2]);

        // The slit and the leg share the same mask. Widening the cut exposes
        // material already held inside a real editable letter R.
        var crop = comp("01 / Slit to letter", w, h, 120);
        solid(crop, "Unprinted stock", bone);
        var material = crop.layers.add(acetate);
        material.name = "Acetate / crop inside R";
        transform(material, "ADBE Scale").setValue([89,89]);
        animate(transform(material, "ADBE Position"), [[0,[651,369]],[92,[610,361]]]);
        var matte = text(crop, "R / live letter matte", "R", 662, ink, [362,594]);
        material.trackMatteType = TrackMatteType.ALPHA;
        // A comp-space crop on a precomposition keeps the edge independent of
        // the text layer's font-space origin.
        var letter = crop.layers.precompose([matte.index, material.index], "Ink and acetate / letter plate", true);
        letter.parentFolder = group;
        var plateLayer = crop.layer(1);
        var mask = plateLayer.property("ADBE Mask Parade").addProperty("ADBE Mask Atom");
        mask.name = "Chosen slit / opening edge";
        var aperture = mask.property("ADBE Mask Shape");
        aperture.setValueAtTime(15/fps, rectangle(393,0,433,h));
        aperture.setValueAtTime(93/fps, rectangle(260,0,1028,h));
        note(crop, 15, "Start opening the selected edge");
        note(crop, 93, "Letter reaches its full silhouette");

        var reg = comp("02 / Two impressions, one edge", w, h, 144);
        solid(reg, "Unprinted stock", bone);
        var anchor = [362,594];
        var under = text(reg, "Vermilion impression / moving", "R", 662, vermilion, anchor);
        text(reg, "Key impression / stationary", "R", 662, ink, anchor);
        animate(transform(under, "ADBE Position"), [
            [0,[458,566]], [36,[458,566]], [82,[370,592]], [98,anchor]
        ]);
        note(reg, 98, "Contact / feature frame 386");

        var turn = comp("03 / Turning the bound sheet", w, h, 144);
        solid(turn, "Unprinted stock", bone);
        var pw = Math.round(spread.width/2), ph = spread.height;
        function spreadLeaf(name, leftHalf) {
            var part = comp(name, pw, ph, 144);
            var image = part.layers.add(spread);
            transform(image, "ADBE Position").setValue([leftHalf ? pw : 0, ph/2]);
            return part;
        }
        var leftPage = spreadLeaf("Page 10 / standing leaf", true);
        var rightPage = spreadLeaf("Page 11 / turning recto", false);
        var outside = comp("Front cover / reverse of turning leaf", pw, ph, 144);
        var coverImage = outside.layers.add(cover);
        // The second face is back-printed. Its type reads normally after the turn.
        transform(coverImage, "ADBE Scale").setValue([-100*pw/cover.width, 100*ph/cover.height]);
        var height = 570, k = height/ph*100, x = w/2, y = h/2;
        var left = turn.layers.add(leftPage);
        transform(left, "ADBE Anchor Point").setValue([pw,ph/2]);
        transform(left, "ADBE Position").setValue([x,y]);
        transform(left, "ADBE Scale").setValue([k,k]);

        function hinged(item, name, start, end) {
            var l = turn.layers.add(item);
            l.name = name; l.threeDLayer = true;
            transform(l, "ADBE Anchor Point").setValue([0,ph/2,0]);
            transform(l, "ADBE Position").setValue([x,y,0]);
            transform(l, "ADBE Scale").setValue([k,k,100]);
            animate(transform(l, "ADBE Rotate Y"), [[34,0],[73,-90],[111,-180]]);
            l.inPoint = start/fps; l.outPoint = end/fps;
            return l;
        }
        hinged(rightPage, "Page 11 / face to the hinge", 0, 73);
        hinged(outside, "Cover / hinge to rest", 73, 144);
        note(turn, 34, "Turn begins");
        note(turn, 73, "The paper crosses the spine");
        note(turn, 111, "The cover lies flat");
        turn.openInViewer();
    } finally {
        app.endUndoGroup();
    }
}());
