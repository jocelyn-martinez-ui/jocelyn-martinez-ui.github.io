#!/usr/bin/env python3
"""Render exact SVG artwork to optimized site WebP previews.

Requires Inkscape, Pillow, fontTools and Brotli. Temporary PNGs/font conversions
stay in the explicitly supplied QA directory, outside the site source.
"""
from pathlib import Path
import argparse
import os
import subprocess
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

PROJECT=Path(__file__).resolve().parents[1]
ASSETS=PROJECT/'assets'
FONT_ROOT=PROJECT.parent/'assets'/'fonts'
if not (FONT_ROOT/'0aa0ffe3a23ad8fb.woff2').exists():FONT_ROOT=PROJECT/'fonts'
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--qa-dir',type=Path,required=True);args=parser.parse_args()
    qa=args.qa_dir.resolve();fonts=qa/'fonts';fonts.mkdir(parents=True,exist_ok=True)
    specs=[('0aa0ffe3a23ad8fb.woff2','Newsreader-Regular',400),('38d7d7c69927c40b.woff2','Newsreader-Italic',400),('713ca32c3c8b2ada.woff2','DMSans-Regular',400),('713ca32c3c8b2ada.woff2','DMSans-Medium',500)]
    for source,name,weight in specs:
        font=TTFont(FONT_ROOT/source)
        if 'fvar' in font:
            axis={a.axisTag:weight if a.axisTag=='wght' else a.defaultValue for a in font['fvar'].axes}
            font=instantiateVariableFont(font,axis,inplace=False)
        family='Newsreader' if name.startswith('Newsreader') else 'DM Sans'
        style='Italic' if 'Italic' in name else 'Medium' if 'Medium' in name else 'Regular'
        # FontTools preserves optical-size names (e.g. Newsreader 16pt) when
        # instancing. Match the exact family aliases used by the editable SVG.
        names={1:family,2:style,4:family+' '+style,6:name,16:family,17:style}
        for key,value in names.items():
            for platform,encoding,language in [(3,1,0x409),(1,0,0)]:
                font['name'].setName(value,key,platform,encoding,language)
        font.flavor=None;font.save(fonts/(name+'.ttf'))
    config=qa/'fonts.conf'
    config.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "urn:fontconfig:fonts.dtd"><fontconfig><include ignore_missing="yes">/etc/fonts/fonts.conf</include><dir>'+str(fonts)+'</dir></fontconfig>')
    env=os.environ.copy();env['FONTCONFIG_FILE']=str(config)
    names=['hero','brand-board','packaging-family','ritual-guide','system-detail','product-dawn','product-noon','product-dusk','label-dawn','label-noon','label-dusk','ritual-guide-flat','ritual-panel-prepare','ritual-panel-pour','ritual-panel-notice','wordmark','mark','wordmark-reversed','mark-reversed']
    def render(name):
        out=qa/(name+'.png')
        result=subprocess.run(['inkscape',str(ASSETS/(name+'.svg')),'--export-filename='+str(out)],env=env,capture_output=True,text=True)
        if result.returncode:raise RuntimeError(name+': '+result.stderr[-1000:])
        with Image.open(out) as im:
            im.save(ASSETS/(name+'.webp'),'WEBP',quality=88,method=6)
        return name
    for name in ThreadPoolExecutor(max_workers=3).map(render,names):print(name)
if __name__=='__main__':main()
