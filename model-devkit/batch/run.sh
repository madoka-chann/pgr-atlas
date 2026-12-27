#!/bin/bash
# 从头生成：贴图 → 模型 → Blender 导出与预览 → 网站格式。用法：bash batch/run.sh <编号>
. "$(dirname "$0")/../lib/env.sh"; set -e; ID=$1; cd "$DEVKIT/$ID"
"$BP" tex.py; "$BP" model.py; (cd ..; "$BP" batch/glow.py $ID); "$BL" --background --python ../lib/finish.py -- _model.npz . $ID glb spp=96 2>&1 | grep -E "包围|Error|error|Saved" ; "$BP" ../lib/four.py .
bash ../lib/conv.sh $ID
