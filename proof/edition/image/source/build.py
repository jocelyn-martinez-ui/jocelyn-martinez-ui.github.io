"""Rebuild the PROOF digital image plates and layered RGB PSD masters.
Python 3.10+, Pillow, NumPy. See README.md for inputs, fonts and destinations.
"""
from __future__ import annotations
import argparse
import os
import struct
import zlib
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent
LANCZOS = Image.Resampling.LANCZOS
BICUBIC = Image.Resampling.BICUBIC
INK = (30,32,29)
PAPER = (238,236,226)
DEFAULT_FONTS = HERE / "fonts" if (HERE / "fonts").is_dir() else Path("/usr/share/fonts/truetype/liberation")
FONTS = Path(os.environ.get("PROOF_FONTS", DEFAULT_FONTS))
PROFILE = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()


def font(name, size):
    return ImageFont.truetype(str(FONTS / (name + ".ttf")), size)


def byte_image(data):
    return Image.fromarray(np.uint8(np.clip(np.rint(data), 0, 255)))


def curve(image, points):
    lut = np.rint(np.interp(np.arange(256), *zip(*points))).astype(np.uint8)
    return Image.fromarray(lut[np.array(image)])


def flat(size, color):
    return Image.new("RGB", size, color)


def transparent_mask(size):
    return Image.new("L", size, 0)


def polygon(size, points):
    scale = 3
    mask = transparent_mask((size[0] * scale, size[1] * scale))
    ImageDraw.Draw(mask).polygon([(round(x*scale), round(y*scale)) for x,y in points], fill=255)
    return mask.resize(size, LANCZOS)


def warp(image, source_quad, target_quad, size):
    """Solve destination to source (inverse homography for Pillow)."""
    rows, values = [], []
    for (u,v),(x,y) in zip(source_quad, target_quad):
        rows.extend([[x,y,1,0,0,0,-u*x,-u*y], [0,0,0,x,y,1,-v*x,-v*y]])
        values.extend([u,v])
    return image.transform(size, Image.Transform.PERSPECTIVE, np.linalg.solve(rows, values),
                           resample=BICUBIC, fillcolor=0)


@dataclass
class Layer:
    name: str
    pixels: Image.Image
    mask: Image.Image | None = None
    visible: bool = True


def preview(layers):
    out = flat(layers[0].pixels.size, (0,0,0))
    for layer in layers:
        if layer.visible:
            out.paste(layer.pixels, (0,0), layer.mask)
    return out


def pack(fmt, *values):
    return struct.pack(">" + fmt, *values)


def block(data):
    return pack("I", len(data)) + data


def psd(layers, destination):
    """PSD v1. ZIP layer channels, per-layer editable user masks, raw RGB composite."""
    merged = preview(layers)
    width, height = merged.size
    records, image_data = [], []
    for layer in layers:
        # Keep full raster behind each user mask so masking stays non-destructive.
        channels = list(zip([0,1,2], layer.pixels.split()))
        mask_record = b""
        if layer.mask is not None:
            channels.append((-2, layer.mask))
            mask_record = pack("4i2B2x", 0,0,height,width,0,0)
        data = [(index, pack("H",2) + zlib.compress(plane.tobytes(),7)) for index,plane in channels]
        channel_table = b"".join(pack("hI",index,len(blob)) for index,blob in data)
        name = layer.name.encode("ascii")
        name = bytes([len(name)]) + name
        name += bytes(-len(name) % 4)
        extra = block(mask_record) + block(b"") + name
        flags = 0 if layer.visible else 2
        records.append(pack("4iH",0,0,height,width,len(data)) + channel_table +
                       b"8BIMnorm" + bytes([255,0,flags,0]) + block(extra))
        image_data.extend(blob for _,blob in data)
    layer_info = pack("h",len(layers)) + b"".join(records + image_data)
    if len(layer_info) % 2:
        layer_info += b"\x00"
    resources = b"8BIM" + pack("H",1039) + b"\0\0" + block(PROFILE)
    if len(PROFILE) % 2:
        resources += b"\x00"
    header = b"8BPS" + pack("H6xHIIHH", 1,3,height,width,8,3)
    composite = b"".join(c.tobytes() for c in merged.split())
    destination.write_bytes(header + block(b"") + block(resources) +
                            block(block(layer_info) + block(b"")) + pack("H",0) + composite)


def save_study(slug, layers, stages, paths):
    previews, masters = paths
    for label, image in stages.items():
        image.save(previews / (slug + "-" + label + ".webp"), quality=86, method=6, icc_profile=PROFILE)
    for idx, layer in enumerate(layers):
        if layer.mask is not None:
            name = slug + "-" + str(idx+1).zfill(2) + "-mask.png"
            layer.mask.save(masters / name, optimize=True)
    master = masters / (slug + ".psd")
    psd(layers, master)
    with Image.open(master) as check:
        assert check.convert("RGB").tobytes() == preview(layers).tobytes()


def fold(source, paths):
    size = (960,640)
    base = source.resize(size,LANCZOS)
    rgb = np.asarray(base,dtype=float)
    # A cooler, open paper grade retains more warmth in the film itself.
    neutral = np.array(curve(base, [(0,5),(42,37),(125,136),(215,226),(255,249)]), dtype=float)
    luma = neutral @ [0.2126,0.7152,0.0722]
    film = np.clip((rgb[:,:,0]-rgb[:,:,1]-35)/85,0,1)
    saturation = (0.34+0.66*film)[:,:,None]
    grade = byte_image(luma[:,:,None] + (neutral-luma[:,:,None])*saturation)
    layout = transparent_mask((680,570))
    d = ImageDraw.Draw(layout)
    d.text((10,48),"Fold",font=font("LiberationSerif-Italic",284),fill=255,anchor="lt")
    d.line((19,367,637,367),fill=255,width=3)
    d.text((20,400),"MATERIAL STUDIES",font=font("LiberationSans-Bold",31),fill=255,anchor="lt")
    d.text((20,446),"Paper and acetate",font=font("LiberationSerif-Regular",40),fill=255,anchor="lt")
    original = [(0,0),(680,0),(680,570),(0,570)]
    target = [(298,102),(611,174),(384,468),(95,401)]
    ink_mask = warp(layout,original,target,size)
    face = polygon(size,[(388,0),(699,0),(362,501),(39,421)])
    ink_mask = byte_image(np.array(ink_mask,dtype=float)*np.array(face)/255)
    # A dark pigment on paper picks up the plate's texture. The color of
    # light transmitted through acetate changes the apparent ink density.
    value = np.asarray(grade).mean(axis=2)/255
    ink = byte_image(np.array([12,14,12])[None,None,:] + value[:,:,None]*np.array([27,29,23]) +
                     film[:,:,None]*np.array([77,19,3]))
    layers = [Layer("Source - acetate and paper",base), Layer("Paper grade - signal retained",grade),
              Layer("Ink on paper - perspective and face mask",ink,ink_mask)]
    save_study("fold",layers,{"grade":grade,"final":preview(layers),"mask":ink_mask},paths)


def index_study(source,paths):
    size = source.size
    # Four corners taken from the unaltered 900 x 507 studio WebP.
    src_quad = [(184,216),(269,190),(360,446),(261,475)]
    tgt_quad = [(585,72),(703,49),(780,422),(665,450)]
    moved = warp(source,src_quad,tgt_quad,size)
    mask = polygon(size,tgt_quad)
    # Opposing west-side source lighting places both shadows down and right.
    near = mask.transform(size,Image.Transform.AFFINE,(1,0,-3,0,1,-4)).filter(ImageFilter.GaussianBlur(2.2))
    near = near.point(lambda x: round(0.32*x))
    far = mask.transform(size,Image.Transform.AFFINE,(1,0,-11,0,1,-15)).filter(ImageFilter.GaussianBlur(9.5))
    far = far.point(lambda x: round(0.27*x))
    rng = np.random.default_rng(226)
    noise = rng.normal(0,1.5,(size[1],size[0],1))
    stock = byte_image(np.array(PAPER)[None,None,:]+noise)
    type_mask = transparent_mask(size)
    d = ImageDraw.Draw(type_mask)
    d.text((42,35),"PROOF   /   IMAGE ARCHIVE",font=font("LiberationMono-Regular",14),fill=255,anchor="lt")
    d.line((44,66,464,66), fill=255,width=1)
    d.text((28,154),"Index",font=font("LiberationSerif-Italic",177),fill=255,anchor="lt")
    d.text((47,342),"FIVE FRAMES OF ARCHITECTURE",font=font("LiberationSans-Bold",19),fill=255,anchor="lt")
    d.text((47,375),"A contact strip from the studio table.",font=font("LiberationSerif-Regular",22),fill=255,anchor="lt")
    d.text((46,457),"ISSUE 01",font=font("LiberationMono-Regular",14),fill=255,anchor="lt")
    layers = [Layer("Source - full studio reference",source,visible=False),Layer("Paper - seeded surface grain",stock),
              Layer("Cast shadow - long",flat(size,INK),far),Layer("Contact shadow - near",flat(size,INK),near),
              Layer("Strip - perspective and silhouette",moved,mask),Layer("Title and caption - ink",flat(size,INK),type_mask)]
    isolated = preview([layers[1],layers[4]])
    save_study("index",layers,{"isolate":isolated,"final":preview(layers),"mask":mask},paths)


def signal(source,paths):
    points = [(0,8),(32,24),(85,67),(153,153),(221,232),(255,249)]
    mono = curve(ImageOps.grayscale(source),points)
    base = ImageOps.colorize(mono, (15,18,16),(245,242,231))
    rgb = np.asarray(source,dtype=float)
    color = np.minimum(rgb[:,:,0],rgb[:,:,1])-rgb[:,:,2]
    chroma = np.clip((color-12)/45,0,1)
    region = polygon(source.size,[(623,145),(660,140),(778,356),(741,371)])
    mask = byte_image(chroma*np.asarray(region))
    sharpen=source.filter(ImageFilter.UnsharpMask(radius=.7,percent=65,threshold=4))
    layers = [Layer("Source - full studio reference",source),Layer("Paper and ink - tonal proof",base),
              Layer("Signal film - local color and sharpening",sharpen,mask)]
    save_study("signal",layers,{"tone":base,"final":preview(layers),"mask":mask},paths)


def main():
    p=argparse.ArgumentParser()
    p.add_argument("--studio",type=Path,default=HERE/"hero-studio.webp")
    p.add_argument("--acetate",type=Path,default=HERE/"acetate-source.jpg")
    p.add_argument("--output",type=Path,default=HERE/"build")
    args=p.parse_args()
    paths = args.output/"previews",args.output/"masters"
    for q in paths:
        q.mkdir(parents=True,exist_ok=True)
    with Image.open(args.acetate) as im:
        fold(im.convert("RGB"),paths)
    with Image.open(args.studio) as im:
        source = im.convert("RGB")
        assert source.size==(900,507), "Perspective coordinates assume the 900 x 507 portfolio source."
        index_study(source,paths)
        signal(source,paths)


if __name__ == "__main__":
    main()
