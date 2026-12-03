"""Write an FCP 7 XML sequence for Premiere Pro import using renders from render.py --shots."""
from pathlib import Path
import xml.etree.ElementTree as E
from render import SEQUENCES,FPS,ROOT

size, clips = SEQUENCES["release-film"]
def leaf(node,key,value):
    e=E.SubElement(node,key);e.text=str(value);return e
def rate(node):
    r=E.SubElement(node,"rate");leaf(r,"timebase",FPS);leaf(r,"ntsc","FALSE")
def video_format(node):
    rate(node);leaf(node,"width",size[0]);leaf(node,"height",size[1])
    leaf(node,"anamorphic","FALSE");leaf(node,"pixelaspectratio","square");leaf(node,"fielddominance","none")
def audio_format(node):
    leaf(node,"depth",16);leaf(node,"samplerate",48000)
def timing(node,duration,start,end):
    leaf(node,"duration",duration);rate(node)
    for label,value in (("start",start),("end",end),("in",0),("out",end-start)):leaf(node,label,value)
def media_file(node,name,n,kind):
    f=E.SubElement(node,"file",id="file-"+name);leaf(f,"name",name)
    leaf(f,"pathurl",(ROOT/"edit-media"/name).as_uri());rate(f);leaf(f,"duration",n)
    media=E.SubElement(f,"media");k=E.SubElement(media,kind)
    detail=E.SubElement(k,"samplecharacteristics")
    if kind=="video":video_format(detail)
    else:audio_format(detail);leaf(k,"channelcount",2)
def write():
    root=E.Element("xmeml",version="4");seq=E.SubElement(root,"sequence",id="PROOF-film")
    total=sum(n for _,n in clips);leaf(seq,"name","A margin of error – picture edit")
    leaf(seq,"duration",total);rate(seq)
    time=E.SubElement(seq,"timecode");rate(time);leaf(time,"string","00:00:00:00");leaf(time,"frame",0);leaf(time,"displayformat","NDF")
    media=E.SubElement(seq,"media");vid=E.SubElement(media,"video");fmt=E.SubElement(vid,"format");video_format(E.SubElement(fmt,"samplecharacteristics"))
    vt=E.SubElement(vid,"track");cursor=0
    for name,n in clips:
        clip=E.SubElement(vt,"clipitem",id="clip-"+name);leaf(clip,"name",name.capitalize())
        timing(clip,n,cursor,cursor+n);media_file(clip,name+".mp4",n,"video");cursor+=n
    a=E.SubElement(media,"audio");leaf(a,"numOutputChannels",2)
    af=E.SubElement(a,"format");audio_format(E.SubElement(af,"samplecharacteristics"))
    for channel in (1,2):
        at=E.SubElement(a,"track");clip=E.SubElement(at,"clipitem",id="original-mix-"+str(channel))
        leaf(clip,"name","Original sound design");timing(clip,total,0,total)
        if channel==1:media_file(clip,"original-mix.wav",total,"audio")
        else:E.SubElement(clip,"file",id="file-original-mix.wav")
        src=E.SubElement(clip,"sourcetrack");leaf(src,"mediatype","audio");leaf(src,"trackindex",channel)
        leaf(at,"outputchannelindex",channel)
    path=ROOT/"edit-media"/"picture-edit.xml";path.parent.mkdir(exist_ok=True)
    E.indent(root);E.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
    print(path)
if __name__=="__main__":write()
