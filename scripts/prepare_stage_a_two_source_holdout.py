#!/usr/bin/env python3
"""Explicit local preparation of the frozen November 9 two-source holdout."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path('/Volumes/T7/aegis-360-items')
MEDIA = ROOT / 'media/stage-a-two-source-nov09'
BUILD = ROOT / 'build/stage-a-two-source-nov09'
EXPECTED = {'nbl': 'd5b019a65fcb69b89d83b6a1a47b0d9e08582e70',
            'anitkabir': '518315ce6bb69420ac8fd13fa26c50bd595abda5'}
OFFSETS = [(-15,'early_far'),(-5,'early_near'),(-.25,'before'),(.25,'after'),(5,'late_near'),(15,'late_far')]


def digest(p, algorithm='sha256'):
    h = hashlib.new(algorithm)
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(4*1024*1024), b''): h.update(chunk)
    return h.hexdigest()


def render(source, time, dest):
    filters = ['[0:v:0]split=4[a][b][c][d]']
    for i,(tag,yaw) in enumerate(zip('abcd',(0,90,180,-90))):
        filters.append(f'[{tag}]v360=input=equirect:output=flat:w=480:h=270:yaw={yaw}:pitch=0:h_fov=110:interp=linear[v{i}]')
    filters += ['[v0][v1]hstack=inputs=2[top]','[v2][v3]hstack=inputs=2[bottom]','[top][bottom]vstack=inputs=2[out]']
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-ss',str(time),'-i',str(source),'-filter_complex',';'.join(filters),'-map','[out]','-frames:v','1',str(dest)],check=True,timeout=90)


def main():
    name, phase = sys.argv[1:]
    if name not in EXPECTED or phase not in ('projection','timeline','packets'): raise SystemExit('invalid phase/source')
    source = MEDIA / f'{name}.webm'
    meta = json.loads((MEDIA / f'{name}-manifest.json').read_text())
    if digest(source,'sha1') != EXPECTED[name] or digest(source) != meta['sha256']: raise SystemExit('source mismatch')
    duration = float(meta['probe']['format']['duration'])
    out = BUILD / name / phase
    if phase == 'packets' and not (BUILD/name/'scene-events.json').is_file():
        raise SystemExit('prerequisite scan missing')
    if out.exists() and any(out.iterdir()):
        raise SystemExit('output already populated')
    out.mkdir(parents=True,exist_ok=True)
    if phase == 'projection':
        for n,fraction in enumerate((.1,.5,.9)):
            render(source,round(duration*fraction,3),out/f'{n}-cardinal.png')
            subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-ss',str(duration*fraction),'-i',str(source),'-vf','scale=960:-1','-frames:v','1',str(out/f'{n}-raw.png')],check=True,timeout=90)
    elif phase == 'timeline':
        proc = subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-threads','2','-i',str(source),'-vf','fps=1,scale=160:80:flags=area,format=rgb24','-an','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        count = 0
        while True:
            frame = proc.stdout.read(160*80*3)
            if not frame: break
            if len(frame)!=160*80*3: proc.kill(); raise SystemExit('short frame')
            slot = count % 50
            if slot == 0: sheet=Image.new('RGB',(1600,500),'white'); draw=ImageDraw.Draw(sheet)
            x,y=slot%10*160,slot//10*100
            sheet.paste(Image.frombytes('RGB',(160,80),frame),(x,y));draw.text((x+5,y+80),str(count),fill='black')
            count+=1
            if slot==49:sheet.save(out/f'{(count-1)//50:02d}.png')
        if count%50:sheet.save(out/f'{count//50:02d}.png')
        error=proc.stderr.read()
        if proc.wait(timeout=30) or error:raise SystemExit('decode error')
        (out/'result.json').write_text(json.dumps({'frames':count,'source_sha256':meta['sha256']}))
    else:
        events=json.loads((BUILD/name/'scene-events.json').read_text())
        if events['source_sha256']!=meta['sha256']:raise SystemExit('scan source mismatch')
        peaks=sorted((e for e in events['events'] if 15<=e['timestamp_seconds']<=duration-15),key=lambda e:(-e['scene_score'],e['timestamp_seconds']))
        selected=[]
        for e in peaks:
            t=e['timestamp_seconds']
            if all(abs(t-x['center'])>=2 for x in selected):selected.append({'center':t,'role':'peak'})
            if len(selected)==5:break
        for f in (.25,.6):
            t=round(duration*f,1)
            if all(abs(t-x['center'])>=2 for x in selected):selected.append({'center':t,'role':'control'})
        (out/'key.json').write_text(json.dumps({'source':name,'source_sha256':meta['sha256'],'selected':selected},indent=2))
        files=[]
        for n,item in enumerate(selected,1):
            sheet=Image.new('RGB',(1920,1620)); draw=ImageDraw.Draw(sheet)
            for j,(offset,label) in enumerate(OFFSETS):
                p=out/f'case-{n:02d}-{label}.png';render(source,round(item['center']+offset,3),p)
                with Image.open(p) as im:
                    if im.size!=(960,540) or im.mode!='RGB':raise SystemExit('image shape')
                    sheet.paste(im,((j%2)*960,(j//2)*540))
                draw.text(((j%2)*960+5,(j//2)*540+5),label,fill='yellow',stroke_fill='black',stroke_width=2)
                files.append({'name':p.name,'bytes':p.stat().st_size,'sha256':digest(p)})
                p.chmod(0o444)
            sheet.save(out/f'case-{n:02d}-qa.png')
        (out/'manifest.json').write_text(json.dumps({'files':files},indent=2))
        print(name,selected,flush=True)
    if digest(source)!=meta['sha256']:raise SystemExit('source changed')
    print(name,phase,'complete',flush=True)


if __name__ == '__main__':main()
