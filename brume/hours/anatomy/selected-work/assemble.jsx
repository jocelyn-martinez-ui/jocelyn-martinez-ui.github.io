#target "InDesign"
// Run in InDesign from the unpacked assembly kit. Creates a new, unsaved document.
(function () {
    var folder = File($.fileName).parent;
    var source = File(folder + "/layout.json");
    if (!source.exists || !Folder(folder + "/Links").exists) {
        alert("Run the script from the complete extracted InDesign assembly kit.");
        return;
    }
    source.encoding = "UTF-8";
    if (!source.open("r")) throw Error("Could not open layout.json");
    var raw = source.read();
    source.close();
    // JSON is present in modern ExtendScript hosts; the local data file can also be read by older engines.
    var layout = typeof JSON !== "undefined" && JSON.parse ? JSON.parse(raw) : parseDocumentData(raw);

    function parseDocumentData(value) {
        // Parse JSON locally with a small recursive reader, never execute the file as script.
        var i = 0;
        function white() { while (i < value.length && /\s/.test(value.charAt(i))) i++; }
        function read() {
            white();
            var ch = value.charAt(i++), result, key;
            if (ch === '"') {
                result = "";
                while (i < value.length) {
                    ch = value.charAt(i++);
                    if (ch === '"') return result;
                    if (ch === "\\") {
                        ch = value.charAt(i++);
                        if (ch === "u") { result += String.fromCharCode(parseInt(value.substr(i,4),16)); i+=4; }
                        else result += ({n:"\n",r:"\r",t:"\t",b:"\b",f:"\f"})[ch] || ch;
                    } else result += ch;
                }
            } else if (ch === "[" || ch === "{") {
                var array = ch === "[", stop = array ? "]" : "}";
                result = array ? [] : {};
                white();
                if (value.charAt(i) === stop) { i++; return result; }
                do {
                    if (array) result.push(read());
                    else { key=read(); white(); if (value.charAt(i++) !== ":") throw Error("Invalid JSON key"); result[key]=read(); }
                    white(); ch=value.charAt(i++);
                } while (ch === ",");
                if (ch === stop) return result;
            } else {
                var start = i-1;
                while (i < value.length && /[\w.+-]/.test(value.charAt(i))) i++;
                var token = value.substring(start,i);
                if (/^-?\d/.test(token)) return Number(token);
                if (token === "true") return true;
                if (token === "false") return false;
                if (token === "null") return null;
            }
            throw Error("Invalid JSON at character "+i);
        }
        return read();
    }

    var prev = app.scriptPreferences.measurementUnit;
    app.scriptPreferences.measurementUnit = MeasurementUnits.POINTS;
    try {
        var d = app.documents.add();
        d.documentPreferences.facingPages = false;
        d.documentPreferences.pageWidth = layout.size[0];
        d.documentPreferences.pageHeight = layout.size[1];
        d.viewPreferences.rulerOrigin = RulerOrigin.PAGE_ORIGIN;
        d.viewPreferences.horizontalMeasurementUnits = MeasurementUnits.POINTS;
        d.viewPreferences.verticalMeasurementUnits = MeasurementUnits.POINTS;
        d.zeroPoint = [0, 0];
        var art = d.layers[0]; art.name="Artwork and rules";
        var photos = d.layers.add({name:"Linked imagery"});
        var words = d.layers.add({name:"Live typography"});
        var styles = {}, inks = {}, warnings = [], i, j, page;
        function swatch(hex) {
            if (inks[hex]) return inks[hex];
            return inks[hex] = d.colors.add({name:"BRUME "+hex,model:ColorModel.PROCESS,space:ColorSpace.RGB,
                colorValue:[parseInt(hex.substr(1,2),16),parseInt(hex.substr(3,2),16),parseInt(hex.substr(5,2),16)]});
        }
        function style(e) {
            var name=e.face+" "+e.size+" "+e.ink, face=layout.faces[e.face];
            if (styles[name]) return styles[name];
            var s = d.paragraphStyles.add({name:name,pointSize:e.size,leading:e.size*1.1,
                spaceBefore:0,spaceAfter:0,fillColor:swatch(e.ink),hyphenation:false});
            var f=app.fonts.itemByName(face[1]+"\t"+face[2]);
            if (!f.isValid && e.face==="Sans") f=app.fonts.itemByName("DM Sans 9pt\tRegular");
            if (f.isValid) s.appliedFont=f;
            else if (warnings.join("|").indexOf(face[1]+" "+face[2])<0) warnings.push(face[1]+" "+face[2]);
            return styles[name]=s;
        }
        for (i=0; i<layout.pages.length; i++) {
            page=i===0?d.pages[0]:d.pages.add();
            for(j=0;j<layout.pages[i].length;j++) {
                var e=layout.pages[i][j], o;
                if(e.type==="text") {
                    var top=e.y-e.size, bottom=e.y+e.size*.6;
                    o=page.textFrames.add(words); o.geometricBounds=[top,e.x,bottom,e.x+e.width+7];
                    o.textFramePreferences.insetSpacing=[0,0,0,0];
                    o.textFramePreferences.firstBaselineOffset=FirstBaseline.FIXED_HEIGHT;
                    o.textFramePreferences.minimumFirstBaselineOffset=e.size;
                    o.contents=e.value;
                    o.parentStory.paragraphs.everyItem().appliedParagraphStyle=style(e);
                } else {
                    o=page.rectangles.add(e.type==="image"?photos:art);
                    o.geometricBounds=[e.y,e.x,e.y+e.h,e.x+e.w];
                    o.strokeWeight=0;
                    if(e.type==="image") {
                        o.place(File(folder+"/Links/"+e.file));
                        o.fit(FitOptions.FILL_PROPORTIONALLY); o.fit(FitOptions.CENTER_CONTENT);
                        o.label=e.description;
                    } else { o.fillColor=swatch(e.ink); }
                }
            }
        }
        if(warnings.length) alert("Proof these missing font styles before export:\n"+warnings.join("\n"));
    } finally { app.scriptPreferences.measurementUnit=prev; }
}());
