# 复制成 local.sh，改成自己电脑上的路径。local.sh 不进仓库。路径用正斜杠
export PY_BIN="D:/tools/devkit-venv/Scripts/python.exe"      # 装好 requirements.txt 的 Python
export BL_EXE="D:/tools/blender/blender.exe"                 # Blender 5.3
export PGR_KIT="D:/tools/地标工具"                            # 解压后的 landmark-kit，盖上 tools/ 里两个文件
# 下面几项用到才设
# export PGR_TEXT="D:/pgr/text.tsv"        # 剧情正文表，核对引文用，格式见 README
# export PGR_SCENES="D:/pgr/scenes"        # 关卡场景 .glb；几个文件夹用分号隔开
# export PGR_PARTS="D:/pgr/parts"          # 照 batch/parts.json 切出来的零件
# export PGR_GEO="D:/geo"                  # ETOPO5.DAT、Natural Earth；第 2 批没用到
# export FONT_ZH="C:/Windows/Fonts/msyhbd.ttc"
