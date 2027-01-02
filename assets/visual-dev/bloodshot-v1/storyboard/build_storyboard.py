from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import argparse
import subprocess
import shutil
asset_root=Path(__file__).resolve().parent.parent
parser=argparse.ArgumentParser(description="Rebuild seven-shot Bloodshot storyboard from archived stills")
parser.add_argument("--output",type=Path,required=True,help="fresh output directory")
parser.add_argument("--title-font",required=True,help="path to Playfair Display Regular or equivalent TTF")
parser.add_argument("--text-font",required=True,help="path to DejaVu Sans Regular or equivalent TTF")
args=parser.parse_args()
out=args.output.resolve()
if out.exists() and any(out.iterdir()):
    raise SystemExit("choose a fresh output directory")
out.mkdir(parents=True,exist_ok=True)
world=asset_root/'surface'/'frames'
dungeon=asset_root/'dungeon'/'frames'
dungeon_frames=sorted(dungeon.glob('f*.png'),key=lambda x:int(x.stem[1:]))
assert len(dungeon_frames)==3,dungeon_frames
shots=[
(world/'f0.png','01  |  Refuge','Establish the isolated settlement from above.'),
(world/'f60.png','02  |  Crossing','Warm windows mark the way to the ward.'),
(world/'f120.png','03  |  The ward','The ruby relic and sealed threshold reveal the next goal.'),
(world/'f180.png','04  |  Blue hour','Same bridge camera: compare cooler light and stronger practicals.'),
(dungeon_frames[0],'05  |  The descent','The traveler enters the old sanctuary.'),
(dungeon_frames[1],'06  |  Lantern bearer','Character, tailored coat, scarf, and amber light.'),
(dungeon_frames[2],'07  |  The pilgrim','Closer view of the white-haired protagonist.')
]
titlefont=args.title_font
sansfont=args.text_font
title=ImageFont.truetype(titlefont,42); label=ImageFont.truetype(sansfont,23); desc=ImageFont.truetype(sansfont,16); kicker=ImageFont.truetype(sansfont,15)
BG=(16,22,25); PAPER=(227,215,191); MUTED=(155,167,164); RULE=(58,76,79)
def board(rows,file,subtitle,detail=None):
    W=1600; gap=24; M=20; h=538; H=120+2*h+20
    canvas=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(canvas)
    d.text((M,15),'N O   O R I G I N',font=title,fill=PAPER)
    d.text((M,76),subtitle,font=kicker,fill=MUTED)
    d.line((M,105,W-M,105),fill=RULE,width=1)
    for i,(path,heading,sub) in enumerate(rows):
        x=M+(i%2)*(768+gap); y=125+(i//2)*h
        im=Image.open(path).convert('RGB')
        assert im.size==(768,432),(path,im.size)
        canvas.paste(im,(x,y))
        d.text((x,y+443),heading,font=label,fill=PAPER)
        d.text((x,y+476),sub,font=desc,fill=MUTED)
    if detail:
        x=M+768+gap;y=125+h
        d.rectangle((x,y,x+768,y+432),outline=RULE,width=1)
        d.text((x+28,y+26),'Look development',font=title,fill=PAPER)
        for i,line in enumerate(detail):
            d.text((x+28,y+111+i*35),line,font=desc,fill=MUTED)
    canvas.save(out/file,optimize=True)
board(shots[:4],'no-origin-surface-board.png','SURFACE / VILLAGE • 4 native Bloodshot stills • 768×432')
board(shots[4:],'no-origin-character-board.png','CHARACTER / DUNGEON • 3 native Bloodshot stills • 768×432',
      ['The player character and crypt are procedural Blood meshes.','The village is a custom GLB asset set lit in Bloodshot.','These are cinematic prototypes, not finished game models.','96–112 samples per pixel; five denoise passes.','The key next step is authored meshes and real cel materials,','not simply raising resolution or sample count.'])
# A 1 fps storyboard with 2s holds. Encode as normal 12fps H.264 for broad device support.
for i,(path,heading,sub) in enumerate(shots):
    c=Image.new('RGB',(768,500),BG);d=ImageDraw.Draw(c)
    c.paste(Image.open(path).convert('RGB'),(0,0))
    d.text((14,441),heading,font=label,fill=PAPER)
    d.text((14,470),sub,font=desc,fill=MUTED)
    c.save(out/f'cut-{i:02}.png')
# preserve full resolution raw renders in an independent archive
import zipfile
with zipfile.ZipFile(out/'no-origin-storyboard-frames.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for i,(path,title,_) in enumerate(shots):
        z.write(path,f'{i+1:02}-{title.split("|")[1].strip().lower().replace(" ","-")}.png')

# Use fixed 2-second holds, 12fps playback for compatibility. No audio.
ffmpeg=shutil.which('ffmpeg')
if not ffmpeg:
    raise SystemExit('Boards and frame archive generated. Install FFmpeg to encode the MP4.')
subprocess.run([ffmpeg,'-v','error','-framerate','1/2','-i',str(out/'cut-%02d.png'),
                '-vf','fps=12,format=yuv420p','-c:v','libx264','-crf','18',
                '-movflags','+faststart','-an',str(out/'no-origin-intro-storyboard.mp4')],check=True)
