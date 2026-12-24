#!/bin/bash
# 전체 저화질 미리보기: pvall.sh EP 간격 폴더
export EP=$1; O=$3; mkdir -p $O; npx esbuild main.js --bundle --outfile=b.js --log-level=warning
python3 - $EP $2 <<'P' > /tmp/jobs.txt
import json,sys
c=json.load(open(f'../episodes/{sys.argv[1]}/cuts.json'));d={}
for k,n in c['frames'].items(): d.setdefault(k.split('-')[0],[]).append(f"{k.split('-',1)[1]}:0-{n+10}/{sys.argv[2]}")
for s,l in d.items(): print(s,' '.join(l))
P
while read s l; do node shot.mjs $s - 480 270 2 $O "$l" 2>&1 | grep -E "ERR|Error" ; echo "$s 끝"; done < /tmp/jobs.txt; echo "[film3d] 끝"
