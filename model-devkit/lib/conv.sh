# bash lib/conv.sh <id>   .glb → 网站格式：.lm/.webp（fromglb），再转 .lm2/.far（lm2），并出一张 look 检查图
# 要先在 local.sh 里写好 PGR_KIT（解压后的地标工具），并把 tools/ 里的两个文件盖进去，见 README
. "$(dirname "$0")/env.sh"; [ -f "$PGR_KIT/tools/lm2.mjs" ] || { echo "没找到地标工具，先设 PGR_KIT，见 README"; exit 1; }
[ -n "$HEAVY" ] || exec "$BP" "$DEVKIT/lib/heavy.py" bash "$DEVKIT/lib/conv.sh" "$@"
I=$1; D="$DEVKIT/$I"; cd "$PGR_KIT" || exit 1; mkdir -p "$D/_shots"; rm -f "my/lit/$I".*
node tools/fromglb.mjs "$D/$I.glb" $I && node "$DEVKIT/lib/glow.mjs" $I && node tools/lm2.mjs my/lit "$D/site" $I | head -1 && cp "my/lit/$I.lm" "my/lit/$I.webp" "$D/" && node tools/look.mjs lm "my/lit/$I.lm" "$D/_shots/lm.jpg" >/dev/null; ls -la "$D/site"
