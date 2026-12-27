#!/bin/bash
# 一座：贴图→模型→渲染→网站格式→近景→拼图。由 pool.py 调用
cd "$(dirname "$0")/.."; . lib/env.sh; i=$1; bash batch/run.sh $i; r=$?; echo "run.sh $r"; [ $r = 0 ] || exit $r
cd $i; "$BL" --background --python ../lib/finish.py -- _model.npz . $i "shots=$2" spp=64 || exit 3; cd ..; "$BP" batch/sheet.py batch/look $i
