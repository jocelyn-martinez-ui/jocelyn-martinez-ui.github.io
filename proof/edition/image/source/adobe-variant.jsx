#target photoshop
// Run on a copy of one of the three supplied PSDs. Leaves the master open.
(function () {
    if (!app.documents.length) { throw Error("Open one of the Image Desk PSD masters first."); }
    var original = app.activeDocument;
    var source = null;
    for (var i = 0; i < original.artLayers.length; i++) {
        if (original.artLayers[i].name.indexOf("Source -") === 0) { source = original.artLayers[i].name; }
    }
    if (!source) { throw Error("This script expects a PROOF Image Desk master with a named source layer."); }
    var doc = original.duplicate(original.name.replace(/\.psd$/i, "") + "-live-variant");
    doc.activeLayer = doc.artLayers.getByName(source);
    var originalVisibility = doc.activeLayer.visible;
    doc.activeLayer.visible = true;
    executeAction(stringIDToTypeID("newPlacedLayer"), undefined, DialogModes.NO);
    doc.activeLayer.name = "Embedded source | double-click to edit";
    doc.activeLayer.visible = originalVisibility;
    doc.activeLayer = doc.layers[0];

    // This is an optional editable proofing look for darker displays.
    var charID = charIDToTypeID;
    var make = new ActionDescriptor();
    var newLayer = new ActionReference();
    newLayer.putClass(charID("AdjL"));
    make.putReference(charID("null"), newLayer);
    var adjustmentLayer = new ActionDescriptor();
    adjustmentLayer.putString(charID("Nm  "), "Shadow separation | alternate proof");
    var curves = new ActionDescriptor();
    var adjustments = new ActionList();
    var composite = new ActionDescriptor();
    var channel = new ActionReference();
    channel.putEnumerated(charID("Chnl"), charID("Chnl"), charID("Cmps"));
    composite.putReference(charID("Chnl"), channel);
    var pointList = new ActionList();
    var points = [[0,0], [40,48], [128,131], [220,220], [255,255]];
    for (var p = 0; p < points.length; p++) {
        var point = new ActionDescriptor();
        point.putDouble(charID("Hrzn"), points[p][0]);
        point.putDouble(charID("Vrtc"), points[p][1]);
        pointList.putObject(charID("Pnt "), point);
    }
    composite.putList(charID("Crv "), pointList);
    adjustments.putObject(charID("CrvA"), composite);
    curves.putList(charID("Adjs"), adjustments);
    adjustmentLayer.putObject(charID("Type"), charID("Crvs"), curves);
    make.putObject(charID("Usng"), charID("AdjL"), adjustmentLayer);
    executeAction(charID("Mk  "), make, DialogModes.NO);
    doc.activeLayer.visible = false;
})();
