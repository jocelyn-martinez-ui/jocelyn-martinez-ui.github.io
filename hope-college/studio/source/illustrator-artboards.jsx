#target illustrator
/*
  Reconstruct campaign artboards from editable SVGs. Run File > Scripts > Other Script.
  The independent SVGs remain the source of truth. Test the resulting document in
  your installed Illustrator version and save a local .ai copy after inspection.
*/
(function () {
    var base = File($.fileName).parent.parent;
    function readLocal(relative) {
        var file = File(base + "/" + relative);
        if (!file.open("r")) throw new Error("Missing " + relative);
        file.encoding = "UTF-8";
        var result = file.read();
        file.close();
        return result;
    }
    function rgb(red, green, blue) {
        var c = new RGBColor();
        c.red = red; c.green = green; c.blue = blue;
        return c;
    }
    var swatchValues = [
        ["Hope Blue", 0, 34, 68], ["Hope Orange", 244, 106, 31],
        ["Specimen Paper", 247, 244, 235], ["White", 255, 255, 255],
        ["Graves Hall Gray", 77, 79, 83], ["Macatawa Mist", 187, 231, 230]
    ];
    var art = eval("(" + readLocal("planning/artboards.json") + ")");
    var dest = app.documents.add(DocumentColorSpace.RGB, art[0].w, art[0].h);
    var globalColors = [];
    for (var k = 0; k < swatchValues.length; k++) {
        var info = swatchValues[k], spot = dest.spots.add();
        spot.name = "RTL " + info[0]; spot.colorType = ColorModel.PROCESS;
        spot.color = rgb(info[1], info[2], info[3]);
        var linked = new SpotColor(); linked.spot = spot; linked.tint = 100;
        globalColors.push(linked);
    }
    function relinkColor(color) {
        if (!color || color.typename !== "RGBColor") return color;
        for (var i = 0; i < swatchValues.length; i++) {
            var palette = swatchValues[i];
            if (Math.abs(color.red - palette[1]) <= 1 &&
                Math.abs(color.green - palette[2]) <= 1 &&
                Math.abs(color.blue - palette[3]) <= 1) return globalColors[i];
        }
        return color;
    }
    function relink(item) {
        var j;
        if (item.typename === "PathItem") {
            if (item.filled) item.fillColor = relinkColor(item.fillColor);
            if (item.stroked) item.strokeColor = relinkColor(item.strokeColor);
        } else if (item.typename === "TextFrame") {
            var at = item.textRange.characterAttributes;
            if (at.fillColor) at.fillColor = relinkColor(at.fillColor);
        } else if (item.typename === "GroupItem") {
            for (j = 0; j < item.pageItems.length; j++) {
                if (item.pageItems[j].parent === item) relink(item.pageItems[j]);
            }
        } else if (item.typename === "CompoundPathItem") {
            for (j = 0; j < item.pathItems.length; j++) relink(item.pathItems[j]);
        }
    }
    function copyLayers(from, to, dx, dy) {
        var layerIndex, subIndex;
        for (layerIndex = from.layers.length - 1; layerIndex >= 0; layerIndex--) {
            var original = from.layers[layerIndex];
            var layer = to.layers.add();
            layer.name = original.name;
            for (subIndex = original.pageItems.length - 1; subIndex >= 0; subIndex--) {
                var p = original.pageItems[subIndex];
                if (p.parent !== original) continue;
                var copy = p.duplicate(layer, ElementPlacement.PLACEATBEGINNING);
                copy.translate(dx, dy); relink(copy);
            }
            if (original.layers.length) copyLayers(original, layer, dx, dy);
        }
    }
    var oldUI = app.userInteractionLevel;
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
    try {
        for (var i = 0; i < art.length; i++) {
            var a = art[i];
            var x = (i % 4) * 2080, y = -Math.floor(i / 4) * 2070;
            var bounds = [x, y, x + a.w, y - a.h];
            var board = i === 0 ? dest.artboards[0] : dest.artboards.add(bounds);
            board.artboardRect = bounds; board.name = a.slug;
            var parent = dest.layers.add(); parent.name = a.slug;
            var src = app.open(File(base + "/art/" + a.slug + ".svg"));
            var fromRect = src.artboards[0].artboardRect;
            copyLayers(src, parent, x - fromRect[0], y - fromRect[1]);
            src.close(SaveOptions.DONOTSAVECHANGES); dest.activate();
        }
        var symbolNames = ["book","notebook","chair","lamp","pencil"];
        for (var m = 0; m < symbolNames.length; m++) {
            var from = app.open(File(base + "/art/symbols/" + symbolNames[m] + ".svg"));
            var graphic = from.pageItems[0].duplicate(dest.layers[0], ElementPlacement.PLACEATBEGINNING);
            from.close(SaveOptions.DONOTSAVECHANGES); dest.activate();
            var sym = dest.symbols.add(graphic); sym.name = "RTL " + symbolNames[m];
            graphic.remove();
        }
        dest.artboards.setActiveArtboardIndex(0);
    } finally { app.userInteractionLevel = oldUI; }
})();
