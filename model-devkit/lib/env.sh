# 用法：. lib/env.sh   之后 $BP 是 Python，$BL 是 Blender。自己电脑上的路径写在 local.sh，不要改这里
export DEVKIT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && (pwd -W 2>/dev/null || pwd))"
[ -f "$DEVKIT/local.sh" ] && . "$DEVKIT/local.sh"
mkdir -p "$DEVKIT/_cache/tmp"; export TEMP="$DEVKIT/_cache/tmp" TMP="$DEVKIT/_cache/tmp" PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1 NUMBA_CACHE_DIR="$DEVKIT/_cache/numba" NUMBA_NUM_THREADS=8 BLENDER_USER_RESOURCES="$DEVKIT/_cache/blender"
export PY_BIN="${PY_BIN:-python}" BL_EXE="${BL_EXE:-blender}" PGR_KIT="${PGR_KIT:-$DEVKIT/kit}"
export PYTHONPATH="$DEVKIT/lib;$DEVKIT/batch"; BP="$PY_BIN"; BL="$DEVKIT/lib/bl.sh"
