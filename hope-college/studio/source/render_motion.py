"""Reproduce the four H.264 proofs, shot sheets, captions and importable edit lists."""
from pathlib import Path
import csv, json, math, os, subprocess
from functools import lru_cache
from xml.etree import ElementTree as ET
from PIL import Image, ImageDraw, ImageFont, ImageColor
from create_art import drawers, theme_styles, NAVY, PAPER, ORANGE

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'motion'
PLATES=OUT/'plates'
PLATES.mkdir(exist_ok=True,parents=True)
cfg=json.loads((ROOT/'source/motion-script.json').read_text())
fps=cfg['fps']
font_dir=Path(os.environ.get('ROOM_FONT_DIR','/usr/share/fonts/truetype/liberation'))
@lru_cache()
def font(face,size):
    names={'serif':'LiberationSerif-Regular.ttf','italic':'LiberationSerif-Italic.ttf','sans':'LiberationSans-Regular.ttf','cap':'LiberationSans-Bold.ttf'}
    return ImageFont.truetype(str(font_dir/names[face]),size)
def ease(t):
    return 1-(1-min(1,max(0,t)))**3
def timecode(t):
    ms=round(t*1000)
    return f'{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
def n(parent,k,v=None):
    e=ET.SubElement(parent,k)
    if v is not None:e.text=str(v)
    return e
def draw_model(f,s):
    w,h=f['w'],f['h']
    bg,ink=(NAVY,PAPER) if s['theme']=='dark' else ((ORANGE,NAVY) if s['theme']=='orange' else (PAPER,NAVY))
    if h>w:
        margin,top,left,baseline,header,leading,bottom,body,figx,figy,figw=56,197,52,369,79,82,1030,29,83,575,554
    elif w>h:
        margin,top,left,baseline,header,leading,bottom,body,figx,figy,figw=64,91,58,281,93,93,523,27,718,180,500
    else:
        margin,top,left,baseline,header,leading,bottom,body,figx,figy,figw=50,86,47,193,70,66,632,23,220,302,315
    if s['object']=='counter':baseline,header=196,68
    model={'bg':bg,'ink':ink,'rules':[[margin,top+17,w-2*margin,2]],'texts':[],'figure':None,'bars':[]}
    def add(st,face,size,x,y,color,delay=0,raise_by=0,maxw=w):
        while font(face,size).getlength(st)>maxw and size>13:size-=1
        model['texts'].append({'text':st,'face':face,'size':size,'x':x,'y':y,'color':color,'delay':delay,'rise':raise_by})
    add(s['over'],'cap',19 if w>900 else 16,margin,top,ink,.05,0,w-2*margin)
    for i,ss in enumerate(s['lines']):
        add(ss,'italic' if i==1 and s['object'] in ('lamp','chair') else 'serif',header,left,baseline+i*leading,ink,.08+i*.11,18, (680 if w>h else w-2*margin))
    for i,ss in enumerate(s['body']):
        add(ss,'sans',body,margin,bottom+i*body*1.35,ink,.35,8,w-2*margin)
    if s['object']=='counter':
        model['counter']={'x':48,'y':395,'size':150,'max':60,'duration':2.6}
        add('of 100','serif',53,251,387,PAPER,.06,0)
        for i in range(10):model['bars'].append([50+63*i,463,52,38,i<6])
    else:
        obj=s['object'];th=s['theme'];name=f'{obj}-{th}'
        artfile=PLATES/(name+'.png')
        if not artfile.exists():
            frag=drawers[obj](*theme_styles[th])
            vector=PLATES/(name+'.svg')
            vector.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="360" height="242" viewBox="0 0 360 242">{frag}</svg>')
            subprocess.run(['inkscape',str(vector),'--export-width=720','--export-filename='+str(artfile)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        model['figure']={'file':name+'.png','x':figx,'y':figy,'w':figw,'travel':25,'delay':.12}
    return model
def render_film(f,models):
    w,h=f['w'],f['h']
    command=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r',str(fps),'-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','20','-profile:v','high','-pix_fmt','yuv420p','-movflags','+faststart','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',str(OUT/(f['slug']+'.mp4'))]
    process=subprocess.Popen(command,stdin=subprocess.PIPE)
    story=[]
    for shot_i,(s,m) in enumerate(zip(f['shots'],models)):
        base=Image.new('RGB',(w,h),m['bg'])
        d=ImageDraw.Draw(base)
        for x,y,ww,hh in m['rules']:d.rectangle((x,y,x+ww,y+hh-1),fill=m['ink'])
        fig=m['figure'];im=None
        if fig:
            pic=Image.open(PLATES/fig['file']).convert('RGBA')
            im=pic.resize((fig['w'],round(fig['w']*pic.height/pic.width)),Image.Resampling.LANCZOS)
        layers=[]
        for t in m['texts']:
            ft=font(t['face'],t['size']);box=ft.getbbox(t['text'],anchor='ls');corner=(box[0]-2,box[1]-2)
            layer=Image.new('RGBA',(box[2]-box[0]+4,box[3]-box[1]+4));ld=ImageDraw.Draw(layer);ld.text((-corner[0],-corner[1]),t['text'],font=ft,anchor='ls',fill=t['color'])
            layers.append((t,layer,round(t['x']+corner[0]),round(t['y']+corner[1])))
        holdbytes=None
        for frame in range(round((s['b']-s['a'])*fps)):
            ts=frame/fps
            final_t=3.2 if 'counter' in m else 1.34
            if holdbytes is not None:
                process.stdin.write(holdbytes)
                continue
            card=base.copy()
            if fig:
                v=ease((ts-fig['delay'])/.78)
                if v>0:
                    part=im if v>=.999 else im.crop((0,0,max(1,int(im.width*v)),im.height))
                    card.paste(part,(int(fig['x']+(1-v)*fig['travel']),int(fig['y'])),part)
            for t,layer,x,y in layers:
                v=ease((ts-t['delay'])/.64)
                if v==0:continue
                if v<.999:
                    mask=layer.getchannel('A').point(lambda a:a*v)
                    card.paste(layer,(x,int(y+t['rise']*(1-v))),mask)
                else:card.paste(layer,(x,y),layer)
            if 'counter' in m:
                c=m['counter'];progress=min(1,max(0,(ts-.28)/c['duration']));value=round(progress*c['max']);dd=ImageDraw.Draw(card)
                dd.text((c['x'],c['y']),str(value),anchor='ls',font=font('serif',c['size']),fill=ORANGE)
                for i,(x,y,ww,hh,active) in enumerate(m['bars']):
                    dd.rectangle((x,y,x+ww,y+hh),outline=PAPER,width=2)
                    ww2=round((ww-6)*max(0,min(1,value/10-i)))
                    if ww2>0:dd.rectangle((x+3,y+3,x+2+ww2,y+hh-3),fill=ORANGE)
            raw=card.tobytes()
            process.stdin.write(raw)
            if ts>=final_t:
                holdbytes=raw
                frame_file=OUT/f"{f['slug']}-shot-{shot_i+1}.webp"
                card.save(frame_file,'WEBP',quality=80,method=6)
                story.append(frame_file)
    process.stdin.close()
    if process.wait():raise RuntimeError('ffmpeg failed')
    return story
def editlist(f):
    root=ET.Element('xmeml',version='5');seq=n(root,'sequence');seq.set('id','sequence-'+f['slug'])
    duration=round(f['shots'][-1]['b']*fps)
    n(seq,'name',f['name']+' — section edit');n(seq,'duration',duration)
    def rate(el):
        r=n(el,'rate');n(r,'timebase',fps);n(r,'ntsc','FALSE')
    def format_(el):
        sc=n(el,'samplecharacteristics');rate(sc);n(sc,'width',f['w']);n(sc,'height',f['h']);n(sc,'anamorphic','FALSE');n(sc,'pixelaspectratio','square');n(sc,'fielddominance','none')
    rate(seq);media=n(seq,'media');v=n(media,'video');format_(n(v,'format'));tr=n(v,'track')
    for i,s in enumerate(f['shots']):
        cl=n(tr,'clipitem');cl.set('id',f'{f["slug"]}-{i+1}')
        n(cl,'name',' '.join(s['lines']));n(cl,'enabled','TRUE');n(cl,'duration',duration);rate(cl)
        for key,value in [('start',s['a']),('end',s['b']),('in',s['a']),('out',s['b'])]:n(cl,key,round(value*fps))
        file=n(cl,'file');file.set('id','master-'+f['slug'])
        if not i:
            n(file,'name',f['slug']+'.mp4');n(file,'pathurl',f'file://localhost/RoomToLearn/motion/{f["slug"]}.mp4');rate(file);n(file,'duration',duration);fm=n(file,'media');format_(n(fm,'video'))
        st=n(cl,'sourcetrack');n(st,'mediatype','video');n(st,'trackindex',1)
    ET.indent(root)
    (OUT/(f['slug']+'-premiere.xml')).write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n'+ET.tostring(root))
def produce():
    ae=[]; rows=[]
    for f in cfg['films']:
        model=[draw_model(f,s) for s in f['shots']]
        render_film(f,model);editlist(f)
        ae.append(dict(slug=f['slug'],name=f['name'],w=f['w'],h=f['h'],fps=fps,shots=[dict(a=s['a'],b=s['b'],**m) for s,m in zip(f['shots'],model)]))
        vtt=['WEBVTT','']
        for s in f['shots']:
            text=' '.join(s['lines']+s['body'])
            if s['object']=='counter':text='The example counter rises from 0 to 60 of 100. '+' '.join(s['body'])
            vtt.extend([timecode(s['a'])+' --> '+timecode(s['b']),text,''])
            rows.append([f['slug'],s['a'],s['b'],s['over'],' '.join(s['lines']),' '.join(s['body']),s['object'],s['theme']])
        (OUT/(f['slug']+'.vtt')).write_text('\n'.join(vtt)+'\n',encoding='utf-8')
    (ROOT/'source/motion-layout.json').write_text(json.dumps(ae,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with (ROOT/'planning/storyboard.csv').open('w',encoding='utf-8',newline='') as stream:
        wr=csv.writer(stream);wr.writerow(['film','in_seconds','out_seconds','overline','kinetic_title','on_screen_copy','illustration','ground']);wr.writerows(rows)
if __name__=='__main__':produce()
