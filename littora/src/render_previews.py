#!/usr/bin/env python3
"""Render supplied SVG masters to optimized WebP using exact local fonts.

Optional production tool, not needed by the static website.
Requires Python fonttools + brotli, Node with sharp, and Fontconfig (Linux).
Usage: python3 render_previews.py [--qa-dir /an/external/path] [--only hero.svg]
"""
from pathlib import Path
import argparse
import json
import os
import subprocess
import tempfile
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

BASE=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--qa-dir',type=Path)
parser.add_argument('--only',nargs='+',default=[],help='Render only these SVG filenames.')
args=parser.parse_args()
if args.qa_dir:args.qa_dir.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='littora-fonts-') as temporary:
    tmp=Path(temporary)
    for file,family,style in [('d9ec821052ff94a7.woff2','Littora Serif','Regular'),('5128fdadd428a9c2.woff2','Littora Serif','Italic'),('713ca32c3c8b2ada.woff2','Littora Sans','Regular')]:
        font=TTFont(BASE/'assets'/'fonts'/file)
        if 'fvar' in font:font=instantiateVariableFont(font,{'wght':400},inplace=False)
        for record in font['name'].names:
            if record.nameID in [1,2,4,6,16,17]:
                value={1:family,2:style,4:family+' '+style,6:family.replace(' ','')+'-'+style,16:family,17:style}[record.nameID]
                record.string=value.encode(record.getEncoding())
        font.flavor=None
        font.save(tmp/(family.replace(' ','')+'-'+style+'.ttf'))
    config=tmp/'fonts.conf'
    config.write_text('<?xml version="1.0"?><!DOCTYPE fontconfig SYSTEM "fonts.dtd"><fontconfig><include>/etc/fonts/fonts.conf</include><dir>'+str(tmp)+'</dir><cachedir>'+str(tmp/'cache')+'</cachedir></fontconfig>')
    env=dict(os.environ,FONTCONFIG_FILE=str(config))
    subprocess.run(['fc-cache','-f',str(tmp)],env=env,check=True)
    js='''const sharp=require('sharp'),fs=require('fs'),path=require('path');
    const args=JSON.parse(process.argv[1]);
    (async()=>{for(const file of fs.readdirSync(args.assets).filter(x=>x.endsWith('.svg')&&(!args.only.length||args.only.includes(x)))){
      const src=path.join(args.assets,file), stem=file.slice(0,-4);
      const output=path.join(args.assets,stem+'.webp');
      await sharp(src).webp({quality:88,effort:6}).toFile(output+'.tmp');
      fs.renameSync(output+'.tmp',output);
      if(args.qa) await sharp(src).resize({width:1200}).png().toFile(path.join(args.qa,stem+'.png'));
      console.log(stem+'.webp');
    }})().catch(e=>{console.error(e);process.exit(1)});'''
    subprocess.run(['node','-e',js,json.dumps({'assets':str(BASE/'assets'),'qa':str(args.qa_dir) if args.qa_dir else None,'only':args.only})],env=env,check=True)
