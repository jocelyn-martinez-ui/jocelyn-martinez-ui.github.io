"""Build the three editable PSD specimens (psd-tools 1.27.0, Pillow, NumPy, SciPy).
The studies use real embedded JPEG objects and native Curves adjustment records.
"""
from io import BytesIO
from uuid import NAMESPACE_URL, uuid5
from xml.sax.saxutils import escape
from PIL import Image, ImageOps
from psd_tools import PSDImage
from psd_tools.api.adjustments import Curves as CurvesLayer
from psd_tools.api.layers import PixelLayer
from psd_tools.constants import ChannelID, Compression, LinkedLayerType, Resource, Tag
from psd_tools.psd.adjustments import CurvesExtraItem, CurvesExtraMarker
from psd_tools.psd.descriptor import Descriptor, DescriptorBlock, Double, Enumerated, Integer, List, String, UnitFloat
from psd_tools.psd.image_resources import ImageResource
from psd_tools.psd.layer_and_mask import ChannelData, ChannelDataList, ChannelInfo, LayerRecord
from psd_tools.psd.linked_layer import LinkedLayer
from render import ASSETS, CAMPUS_CREDIT, GRADES, HERE, PROFILE, STUDIO_CREDIT, mask_image, source, write_specifications


def metadata(doc, credit):
    xmp = ('<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
           '<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:description>'
           '<rdf:Alt><rdf:li xml:lang="x-default">'+escape(credit)+'</rdf:li></rdf:Alt></dc:description>'
           '</rdf:Description></rdf:RDF></x:xmpmeta>').encode()
    for key, payload in [(Resource.ICC_PROFILE, PROFILE),(Resource.XMP_METADATA, xmp)]:
        doc.image_resources[key] = ImageResource(key=key, data=payload)


def embed(doc, im, name, slug, top=0, left=0):
    """Place a local JPEG as an 8-bit RGB smart object with its raster preview."""
    embedded = BytesIO()
    im.save(embedded,format='JPEG',quality=96,subsampling=0,icc_profile=PROFILE,optimize=True)
    data = embedded.getvalue()
    preview = Image.open(BytesIO(data)).convert('RGB')
    layer = PixelLayer.frompil(preview,doc,name=name,top=top,left=left,compression=Compression.ZIP)
    uid = str(uuid5(NAMESPACE_URL, 'room-to-learn/image/'+slug))
    placed_id = str(uuid5(NAMESPACE_URL, 'room-to-learn/placement/'+slug))
    w,h = im.size
    transform = (left,top,left+w,top,left+w,top+h,left,top+h)
    warp = Descriptor({b'warpStyle':Enumerated(b'warpStyle',b'warpNone'),b'warpValue':Double(0),
        b'warpPerspective':Double(0),b'warpPerspectiveOther':Double(0), b'warpRotate':Enumerated(b'Ornt',b'Hrzn'),
        b'bounds':Descriptor({k:UnitFloat(v,b'#Pxl') for k,v in [(b'Top ',0),(b'Left',0),(b'Btom',h),(b'Rght',w)]},classID=b'Rctn'),
        b'uOrder':Integer(4),b'vOrder':Integer(4)},classID=b'warp')
    time = Descriptor({b'numerator':Integer(0),b'denominator':Integer(600)})
    pose = DescriptorBlock({b'Idnt':String(uid+'\0'), b'placed':String(placed_id+'\0'),
        b'PgNm':Integer(1),b'totalPages':Integer(1),b'frameStep':time,b'duration':time,
        b'frameCount':Integer(1), b'Annt':Integer(16),b'Type':Integer(2),
        b'Trnf':List([Double(v) for v in transform]),b'nonAffineTransform':List([Double(v) for v in transform]),
        b'warp':warp,b'Sz  ':Descriptor({b'Wdth':Double(w),b'Hght':Double(h)},classID=b'Pnt '),
        b'Rslt':UnitFloat(72,b'#Rsl'),b'comp':Integer(-1)},name='\0')
    layer.tagged_blocks.set_data(Tag.SMART_OBJECT_LAYER_DATA2,kind=b'soLD',version=4,data=pose)
    record = LinkedLayer(kind=LinkedLayerType.DATA,version=2,uuid=uid,filename=slug+'.jpg\0',filetype=b'JPEG',creator=b'8BIM',data=data)
    bundle = doc.tagged_blocks.get_data(Tag.LINKED_LAYER2)
    if bundle is None:
        doc.tagged_blocks.set_data(Tag.LINKED_LAYER2,[record])
    else:
        bundle.append(record)
    return layer


def add_curve(doc, name, channels, mask=None):
    # Photoshop uses empty pixel planes for adjustments; the user mask has its own bounds.
    ids = [ChannelID.TRANSPARENCY_MASK,ChannelID.CHANNEL_0,ChannelID.CHANNEL_1,ChannelID.CHANNEL_2]
    record = LayerRecord(name=name, channel_info=[ChannelInfo(id=i,length=2) for i in ids]);record.flags.pixel_data_irrelevant=True
    ordered = [(i,[(y,x) for x,y in pts]) for i,pts in sorted(channels.items())]
    extra = CurvesExtraMarker([CurvesExtraItem(channel_id=i,points=p) for i,p in ordered])
    record.tagged_blocks.set_data(Tag.CURVES, is_map=False,version=1,count_map=sum(1<<i for i,_ in ordered),data=[p for _,p in ordered],extra=extra)
    layer = CurvesLayer(doc,record,ChannelDataList([ChannelData() for _ in ids]));doc.append(layer)
    layer.name=name
    if mask is not None: layer.create_mask(mask,top=0,left=0,compression=Compression.ZIP)
    return layer


def study(key, filename, credit):
    original = source(filename);original.thumbnail((900,900),Image.Resampling.LANCZOS)
    doc = PSDImage.new('RGB',original.size,color=(255,255,255));metadata(doc,credit)
    embed(doc,original,'Source | '+('Graves Hall | MSwierenga' if key=='graves' else 'Studio | fictional AI illustration'),key+'-ungraded')
    grade = GRADES[key]
    add_curve(doc,'Color | red and blue channels',{1:grade['red'],3:grade['blue']})
    add_curve(doc,'Tone | global midtones',{0:grade['tone']})
    add_curve(doc,'Local lift | entrance' if key=='graves' else 'Local lift | hands and face',{0:grade['local']},mask_image(original.size,grade['center'],grade['radii']))
    doc.save(HERE/(key+'-study.psd'))


def diptych():
    doc=PSDImage.new('RGB',(1080,600),color=(251,250,246));metadata(doc,CAMPUS_CREDIT+' | '+STUDIO_CREDIT)
    PixelLayer.frompil(Image.new('RGB',doc.size,'#fbfaf6'),doc,name='Paper | warm white',compression=Compression.ZIP)
    campus=ImageOps.fit(Image.open(ASSETS/'campus-wide.jpg'),(645,540),Image.Resampling.LANCZOS,centering=(.53,.5))
    studio=ImageOps.fit(Image.open(ASSETS/'studio-wide.jpg'),(367,500),Image.Resampling.LANCZOS,centering=(.68,.50))
    embed(doc,campus,'Graves Hall | MSwierenga, CC BY-SA 4.0','diptych-campus',top=20,left=15)
    embed(doc,studio,'Studio | fictional AI illustration','diptych-studio',top=64,left=692)
    PixelLayer.frompil(Image.new('RGB',(4,544),'#f46a1f'),doc,name='Spine | Hope Orange',top=32,left=673,compression=Compression.ZIP)
    doc.save(HERE/'editorial-diptych.psd')
    merged = PSDImage.open(HERE/'editorial-diptych.psd').topil().convert('RGB')
    merged.thumbnail((920,520),Image.Resampling.LANCZOS)
    merged.save(ASSETS/'diptych.webp',quality=81,method=6,icc_profile=PROFILE)

if __name__=='__main__':
    study('graves','graves-original.jpg',CAMPUS_CREDIT)
    study('studio','studio-source.jpg',STUDIO_CREDIT)
    diptych()
    write_specifications()
