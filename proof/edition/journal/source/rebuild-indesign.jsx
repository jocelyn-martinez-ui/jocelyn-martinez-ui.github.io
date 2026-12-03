// Run from InDesign's Scripts panel after extracting the complete journal source.
#target "indesign"
(function () {
    var folder = File($.fileName).parent;
    var raw = File(folder + "/layout.json");
    var plate = File(folder + "/links/artwork.pdf");
    if (!raw.exists || !plate.exists) throw Error("Keep the script beside layout.json and links/artwork.pdf.");
    raw.encoding = "UTF-8"; raw.open("r");
    // layout.json is the bundled local composition created by build.py.
    var issue = eval("(" + raw.read() + ")"); raw.close();
    var beforeUnit = app.scriptPreferences.measurementUnit;
    var beforePage = app.pdfPlacePreferences.pageNumber;
    var beforeCrop = app.pdfPlacePreferences.pdfCrop;
    var MM = 72 / 25.4, doc, issues = [];
    var family = {Display:"Liberation Sans\tBold",Text:"Liberation Serif\tRegular",Italic:"Liberation Serif\tItalic",Caption:"Liberation Mono\tRegular"};
    function pp(mm) { return mm * MM; }
    function grouped(items) {
        var groups = [], current, i, run, previous, gap;
        for (i = 0; i < items.length; i++) {
            run = items[i]; previous = current ? current[current.length - 1] : null;
            gap = previous ? run.base - previous.base : 0;
            if (run.style === "Body" && previous && previous.style === "Body" &&
                run.pt === previous.pt && run.ink === previous.ink && Math.abs(run.x-previous.x)<0.01 &&
                gap>3.9 && gap<7) {
                current.push(run);
            } else { current = [run]; groups.push(current); }
        }
        return groups;
    }
    function master(name, columns) {
        var parent = doc.masterSpreads.add({baseName:name});
        for (var i=0; i<parent.pages.length; i++) {
            parent.pages[i].marginPreferences.properties =
                {top:pp(18),bottom:pp(16),left:pp(12),right:pp(12),columnCount:columns,columnGutter:pp(4)};
        }
        return parent;
    }
    try {
        app.scriptPreferences.measurementUnit = MeasurementUnits.POINTS;
        for (var key in family) if (!app.fonts.itemByName(family[key]).isValid)
            throw Error("Install the supplied Liberation fonts, restart InDesign and try again. Missing " + family[key]);
        doc = app.documents.add();
        doc.documentPreferences.properties = {facingPages:true,pageWidth:pp(148),pageHeight:pp(210),
            documentBleedUniformSize:true,documentBleedTopOffset:pp(3),pagesPerDocument:24};
        doc.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN;
        doc.gridPreferences.baselineDivision = pp(5.35);
        doc.gridPreferences.baselineStart = pp(12);
        var readParent=master("Reading", 4), plateParent=master("Plate", 2), coverParent=master("Cover", 1);
        var back = doc.layers[0]; back.name = "Linked process plates";
        var live = doc.layers.add({name:"Editorial type"});
        var colors = {}, name, nums;
        for (name in issue.colors) {
            nums = issue.colors[name][1];
            colors[name] = doc.colors.add({name:"PROOF "+name,model:ColorModel.PROCESS,space:ColorSpace.CMYK,
                colorValue:[nums[0]*100,nums[1]*100,nums[2]*100,nums[3]*100]});
        }
        var paragraphs={}, roles=["Body","Display","Italic","Caption","Text","Folio"], role;
        for (i=0; i<roles.length; i++) {
            role=roles[i];
            var fontKey=role==="Body"?"Text":role==="Folio"?"Caption":role;
            paragraphs[role]=doc.paragraphStyles.add({name:"PROOF "+role,appliedFont:app.fonts.itemByName(family[fontKey]),hyphenation:false,spaceBefore:0,spaceAfter:0});
        }
        var accent=doc.characterStyles.add({name:"Editorial italic",appliedFont:app.fonts.itemByName(family.Italic)});
        var artStyle=doc.objectStyles.add({name:"Full bleed linked plate"});
        var textStyle=doc.objectStyles.add({name:"Baseline aligned text block"});
        app.pdfPlacePreferences.pdfCrop = PDFCrop.CROP_MEDIA;
        for (var i=0;i<issue.pages.length;i++) {
            var p=issue.pages[i], page=doc.pages[i];
            page.appliedMaster = (p.n===1||p.n===24)?coverParent:
                ([8,9,10,11,12,14,15,16,17,18,19].join(",").match(new RegExp("(^|,)"+p.n+"(,|$)"))?plateParent:readParent);
            var box=page.rectangles.add(back);
            box.appliedObjectStyle=artStyle;
            box.geometricBounds=[-pp(3),-pp(3),pp(213),pp(151)];
            box.strokeWeight=0;
            app.pdfPlacePreferences.pageNumber=p.n;
            box.place(plate); box.fit(FitOptions.CONTENT_TO_FRAME);
            var runs=grouped(p.items);
            for (var j=0;j<runs.length;j++) {
                var run=runs[j], a=run[0], z=run[run.length-1];
                var top=pp(a.base)-a.pt, first=a.pt;
                var f=page.textFrames.add(live);
                f.appliedObjectStyle=textStyle;
                f.geometricBounds=[top,pp(a.x),pp(z.base)+a.pt*.45+2,pp(148)];
                f.textFramePreferences.insetSpacing=[0,0,0,0];
                f.textFramePreferences.firstBaselineOffset=FirstBaseline.FIXED_HEIGHT;
                f.textFramePreferences.minimumFirstBaselineOffset=first;
                var story=f.parentStory;
                if(a.style==="Folio") {
                    if(p.n<10)story.insertionPoints[-1].contents="0";
                    story.insertionPoints[-1].contents=SpecialCharacters.AUTO_PAGE_NUMBER;
                } else {
                    for(var r=0;r<run.length;r++) {
                        if(r)story.insertionPoints[-1].contents=SpecialCharacters.FORCED_LINE_BREAK;
                        story.insertionPoints[-1].contents=run[r].value;
                    }
                }
                story.paragraphs.everyItem().appliedParagraphStyle=paragraphs[a.style];
                if(a.font==="Italic")story.texts[0].appliedCharacterStyle=accent;
                story.texts[0].properties={pointSize:a.pt,fillColor:colors[a.ink],leading:run.length>1?pp(run[1].base-a.base):a.pt*1.15};
                if(f.overflows)issues.push("Page "+p.n+" / "+a.value);
            }
        }
        back.locked=true;
        var destination=File.saveDialog("Save reconstructed journal as an InDesign document","*.indd");
        if(destination)doc.save(destination);
        alert("Reconstruction finished. Compare the spreads against issue-01-screen.pdf.\rOverset frames: "+issues.length+(issues.length?"\r"+issues.join("\r"):""));
    } finally {
        app.pdfPlacePreferences.pageNumber=beforePage;
        app.pdfPlacePreferences.pdfCrop=beforeCrop;
        app.scriptPreferences.measurementUnit=beforeUnit;
    }
}());
