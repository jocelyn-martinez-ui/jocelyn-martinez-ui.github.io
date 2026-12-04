#target illustrator
#include "artboard-data.js"
// This reconstruction opens an unsaved document. Save the resulting AI after checking it.
(function () {
    var mm = 72 / 25.4;
    var doc = app.documents.add(DocumentColorSpace.CMYK);
    var swatches = {};
    var fonts = {sans:"LiberationSans", bold:"LiberationSans-Bold", serif:"LiberationSerif-Italic", mono:"LiberationMono"};
    function globalInk(key, title, c, m, y, k, isSpot) {
        var ink = new CMYKColor(); ink.cyan=c; ink.magenta=m; ink.yellow=y; ink.black=k;
        var spot = doc.spots.add(); spot.name=title;
        spot.colorType=isSpot?ColorModel.SPOT:ColorModel.PROCESS; spot.color=ink;
        var swatch = new SpotColor(); swatch.spot=spot; swatch.tint=100; swatches[key]=swatch;
    }
    globalInk("ink","PROOF / Ink",0,0,0,100,false);
    globalInk("paper","PROOF / Paper knockout",0,0,0,0,false);
    globalInk("orange","PROOF / Vermilion",0,77,86,0,false);
    globalInk("fold-shadow","PROOF / Fold shadow",0,74,74,15,false);
    globalInk("fold-light","PROOF / Fold edge",0,47,53,0,false);
    globalInk("acid","PROOF / Acid",12,0,78,0,false);
    globalInk("grey","PROOF / Caption",0,0,0,65,false);
    globalInk("rule","PROOF / Rule",0,0,0,36,false);
    globalInk("cut","PROOF_Cut",0,100,0,0,true);
    globalInk("score","PROOF_Score",100,14,0,25,true);
    globalInk("kiss","PROOF_KissCut",100,0,60,20,true);
    globalInk("finish","PROOF_BlindFinish",60,100,0,20,true);
    var ox=0, oy=0, columnWidth=0, board, layer, section, clip, last, i, j;
    function point(x,y) { return [(ox+x)*mm,(oy-y)*mm]; }
    function equal(a,b) { return Math.abs(a[0]-b[0])+Math.abs(a[1]-b[1])<0.00001; }
    function draw(parent, commands, fill, stroke, weight) {
        var subs=[], sub, k, v, end, path, p, pt, z;
        for(k=0;k<commands.length;k++) {
            v=commands[k];
            if(v[0]==="M") {
                sub={nodes:[],closed:false};subs.push(sub);
                pt=point(v[1],v[2]);sub.nodes.push([pt,pt,pt]);
            } else if(v[0]==="Z") {
                sub.closed=true;
                if(sub.nodes.length>1 && equal(sub.nodes[0][0],sub.nodes[sub.nodes.length-1][0])) {
                    sub.nodes[0][1]=sub.nodes.pop()[1];
                }
            } else if(v[0]==="L") {
                pt=point(v[1],v[2]);sub.nodes.push([pt,pt,pt]);
            } else if(v[0]==="C") {
                sub.nodes[sub.nodes.length-1][2]=point(v[1],v[2]);
                pt=point(v[5],v[6]);sub.nodes.push([pt,point(v[3],v[4]),pt]);
            }
        }
        var compound=subs.length>1?parent.compoundPathItems.add():null;
        for(k=0;k<subs.length;k++) {
            sub=subs[k];path=(compound||parent).pathItems.add();
            for(z=0;z<sub.nodes.length;z++) {
                p=path.pathPoints.add();p.anchor=sub.nodes[z][0];p.leftDirection=sub.nodes[z][1];p.rightDirection=sub.nodes[z][2];
            }
            path.closed=sub.closed;path.evenodd=true;path.filled=!!fill;path.stroked=!!stroke;
            if(fill)path.fillColor=swatches[fill];
            if(stroke){path.strokeColor=swatches[stroke];path.strokeWidth=weight*mm;path.strokeOverprint=/^(cut|score|kiss|finish)$/.test(stroke);}
        }
        return compound||path;
    }
    function text(parent,op) {
        var t=parent.textFrames.pointText(point(op[2],op[3]));
        t.contents=op[5];var char=t.textRange.characterAttributes;
        char.textFont=app.textFonts.getByName(fonts[op[6]]);char.size=op[4]*mm;char.fillColor=swatches[op[7]];
    }
    try {
        for(var key in fonts) if(fonts.hasOwnProperty(key)) app.textFonts.getByName(fonts[key]);
    } catch(e) { alert("Install Liberation Sans Regular/Bold, Liberation Serif Italic and Liberation Mono Regular, then run again."); doc.close(SaveOptions.DONOTSAVECHANGES); return; }
    for(i=0;i<PROOF_BOARDS.length;i++) {
        board=PROOF_BOARDS[i];
        if(i && i%5===0){ox+=columnWidth+38;oy=0;columnWidth=0;}
        columnWidth=Math.max(columnWidth,board.w);
        var box=[ox*mm,oy*mm,(ox+board.w)*mm,(oy-board.h)*mm];
        var artboard=i===0?doc.artboards[0]:doc.artboards.add(box);artboard.artboardRect=box;artboard.name=board.name;
        layer=i===0?doc.layers[0]:doc.layers.add();layer.name=board.name;clip=null;last=null;
        for(j=0;j<board.ops.length;j++) {
            var op=board.ops[j], kind=op[1];
            if(op[0]!==last && !clip){section=layer.groupItems.add();section.name=op[0];last=op[0];}
            if(kind==="clip"){clip=section.groupItems.add();clip.name="Aperture mask";
                var mask=draw(clip,op[2],null,null,0);mask.clipping=true;
            } else if(kind==="unclip"){mask.zOrder(ZOrderMethod.BRINGTOFRONT);clip.clipped=true;clip=null;}
            else if(kind==="text")text(clip||section,op);
            else draw(clip||section,op[2],op[3],op[4],op[5]);
        }
        oy-=board.h+24;
    }
    doc.artboards.setActiveArtboardIndex(0);app.executeMenuCommand("fitin");
    alert("Reconstruction created. Confirm 3 mm document bleed, font metrics, knockout, spot overprint and folds against the supplied PDF proofs before saving the AI master.");
}());
