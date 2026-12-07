"""Render print proofs on procedural cast concrete and an open, folded stock.
Run after edition.py from interval/ with Pillow, NumPy and SciPy.
"""
from PIL import Image,ImageDraw,ImageFilter
from scipy.ndimage import map_coordinates,gaussian_filter
import numpy as np
rng=np.random.default_rng(125)
def noise(w,h,step=1,y_step=None):
    dims=(max(2,int(h/(y_step or step))),max(2,int(w/step)))
    a=rng.standard_normal(dims,dtype=np.float32)
    return np.asarray(Image.fromarray(a).resize((w,h),Image.Resampling.BICUBIC))
def coordinates(w,h):
    return np.meshgrid(np.arange(w,dtype='f'),np.arange(h,dtype='f'))
def rgb(a): return np.clip(a,0,255).astype('uint8')
def render(a):return Image.fromarray(rgb(a))
def wall(w,h):
    v=152+sum(noise(w,h,f)*q for f,q in [(1,10),(2,6),(4,5),(9,4),(17,4),(43,4),(95,5),(280,7)])
    v+=noise(w,h,9,166)*3+noise(w,h,3,45)*2
    # Entrained air pockets, formwork seams and anchor recesses.
    holes=Image.new('L',(w,h),128);d=ImageDraw.Draw(holes)
    for i in range(w*h//340):
        x,y=rng.integers(0,w),rng.integers(0,h);r=1+min(12,rng.exponential(1.45))
        b=int(rng.integers(15,75))
        d.ellipse((x-r,y-r*.7,x+r,y+r*.7+1),fill=128+b//2)
        d.ellipse((x-r,y-r*.7-1,x+r,y+r*.7-1),fill=128-b)
    for x in range(167,w,1034):
        d.line((x,0,x,h),fill=87,width=4);d.line((x+3,0,x+3,h),fill=154,width=2)
    for y in (96,1188):
        d.line((0,y,w,y),fill=79,width=3);d.line((0,y+3,w,y+3),fill=155,width=2)
    for x in [94,998,1408,w-99]:
        for y in (265,h-235):
            for off,r,col in [(2,22,171),(0,22,95),(-1,19,57),(3,16,100),(4,14,114)]:
                d.ellipse((x-r,y-r+off,x+r,y+r+off),fill=col)
    x,y=coordinates(w,h);j=noise(w,h,6)*.68+noise(w,h,1)*.47
    v+=map_coordinates(np.array(holes,dtype='f'),(y+j,x+j),order=1,mode='nearest')-128
    return render(v[:,:,None]*[1.029,1.008,.961])
def place(scene,img,x,y,angle,shadow,blur):
    img=img.convert('RGBA').rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    mask=img.getchannel('A')
    shade=Image.new('L',scene.size);shade.paste(mask,(x+shadow[0],y+shadow[1]))
    scene.paste((9,8,6),(0,0,*scene.size),shade.filter(ImageFilter.GaussianBlur(blur)).point(lambda a:int(a*.50)))
    scene.paste(img,(x,y),mask)
def sheet(i,w):
    art=Image.open('assets/print/poster-%d.webp'%i)
    h=round(w*art.height/art.width);x,y=coordinates(w,h)
    # Height variation from paste, grain and small buckles near free edges.
    edge=np.minimum.reduce([x,y,w-x,h-y])
    field=noise(w,h,60,120)*.75+noise(w,h,10,88)*.09
    field+=np.exp(-edge/42)*(noise(w,h,11,33)*1.4+noise(w,h,59)*1.3)
    for k in range(28):
        u,v=rng.uniform(0,w),rng.uniform(0,h);a=rng.uniform(-1.45,1.45)
        r=(x-u)*np.cos(a)+(y-v)*np.sin(a);t=(x-u)*np.sin(a)-(y-v)*np.cos(a)
        field+=rng.uniform(.1,.84)*np.exp(-abs(r)/rng.uniform(1.5,6)-(t/rng.uniform(25,140))**2)
    for y0 in (h*.5,):
        field+=.44*np.exp(-abs(y-y0+noise(w,h,160)*1.35)/2)
    dy,dx=np.gradient(field)
    factor=1+np.clip((dx*.5+dy)*.82,-.25,.21)+noise(w,h)*.019+noise(w,h,3)*.009
    a=np.array(art.resize((w,h),Image.Resampling.LANCZOS),dtype='f')
    a=(a+5)*factor[:,:,None]+noise(w,h)[:,:,None]*2.7
    return render(a)
def light(scene):
    w,h=scene.size;x,y=coordinates(w,h)
    def cut(t):return .5+.5*np.tanh(t)
    shade=1.01-.29*cut((y-1.26*x-240)/39)-.22*cut((y-1.26*x-431)/37)-.26*cut((x-.60*y-1920)/76)
    shade-=.08*(y/h)+.08*((x-w*.49)/w)**2
    return render(np.array(scene)*shade[:,:,None]+noise(w,h)[:,:,None]*2)
scene=wall(2400,1280)
for i,x in enumerate([191,876,1560]):
    place(scene,sheet(i+1,648),x,[174,175,170][i],[.38,-.14,.24][i],(3,6),4)
scene=light(scene)
scene.save('assets/wall.webp',quality=88)
scene.resize((1440,768),Image.Resampling.LANCZOS).save('assets/wall-small.webp',quality=86)
# Open signatures. The fold is a change in surface normal and page scale.
def book(left,right,w):
    h=round(w*210/148);x,y=coordinates(w,h)
    book=Image.new('RGBA',(2*w,h+56))
    for index,num in enumerate([left,right]):
        art=np.asarray(Image.open('assets/print/guide-%02d.webp'%num),dtype='f')
        u=(x if index else w-1-x)/w
        height=(np.sin(np.pi*u**.56)*34+10*(1-np.exp(-u*20)))
        illum=1-.33*np.exp(-u*45)-.055*np.exp(-u*7)+(.17 if index else -.19)*np.gradient(height,axis=1)
        illum+=noise(w,h)*.014
        sx=(x/(w-1)+(1 if index else -1)*.014*np.sin(u*np.pi))* (art.shape[1]-1)
        sy=y/(h-1)*(art.shape[0]-1)
        a=np.stack([map_coordinates(art[:,:,k],(sy,sx),order=1,mode='nearest') for k in range(3)],axis=-1)
        side=render(a*illum[:,:,None])
        for j in range(w):
            py=round(45-height[0,j]); px=w*index+j
            for z in range(3,0,-1):
                colour=int(180+z*14-35*(1-u[0,j]))
                ImageDraw.Draw(book).line((px,py+z*3,px,py+h+z*3),fill=(colour,colour-2,colour-10,255))
            book.paste(side.crop((j,0,j+1,h)),(px,py))
    return book
def table(w,h):
    a=166+noise(w,h)*4+noise(w,h,18)*1.1+noise(w,h,100)*1.5
    return render(a[:,:,None]*[1.035,1.01,.973])
scene=table(2100,1320)
place(scene,book(4,5,679),360,66,-6,(10,21),18)
cover=Image.open('assets/print/guide-01.webp').resize((529,751))
place(scene,cover,-238,347,10,(5,12),11)
place(scene,Image.open('assets/print/card-1.webp').resize((414,584)),1781,592,-13,(4,8),6)
light(scene).save('assets/edition.webp',quality=90)
