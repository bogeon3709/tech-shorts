#!/bin/bash
# 미리보기: pv.sh 장면 "컷:프레임,프레임 컷:.." [가로 세로 겹] → /tmp/pv3/<장면>.jpg
S=$1; W=${3:-960}; H=${4:-540}; N=${5:-4}; O=/tmp/pv3/$S; rm -rf $O; mkdir -p $O
npx esbuild main.js --bundle --outfile=b.js --log-level=warning || exit 1
node shot.mjs $S - $W $H $N $O "$2" 2>&1 | grep -v Uniforms
python3 - $O $S <<'P'
import sys,glob,math
from PIL import Image,ImageDraw
f=sorted(glob.glob(sys.argv[1]+'/*.jpg'));n=3;w,h=int(__import__("os").environ.get("PW",800)),int(__import__("os").environ.get("PH",450));S=Image.new('RGB',(w*n,h*math.ceil(len(f)/n)))
for i,x in enumerate(f):
    im=Image.open(x).resize((w,h));ImageDraw.Draw(im).text((6,4),x.split('/')[-1],fill=(255,0,200));S.paste(im,((i%n)*w,(i//n)*h))
S.save(f'/tmp/pv3/{sys.argv[2]}.jpg',quality=88)
P
