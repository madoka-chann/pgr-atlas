#!/bin/bash
# bash batch/render.sh <编号> "a,方位,仰角,x,y,z,距离;b,…;c,…"  排队出图并等它出完（最多 9 分钟；没出完再跑一次 wait.sh）
cd "$(dirname "$0")"; rm -f done/$1; echo "$2" > queue/$1; bash wait.sh $1
