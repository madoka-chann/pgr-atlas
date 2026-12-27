#!/bin/bash
# bash batch/new.sh <编号>  建一座的文件夹。共用零件在 batch/ 和 lib/，不用复制
cd "$(dirname "$0")/.."; mkdir -p $1
