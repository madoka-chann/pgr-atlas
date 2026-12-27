# 自建模型开发包

给《战双帕弥什》剧情地图里**游戏没有关卡的地点**补模型用的：Python 脚本生成一座圆形沙盘，Blender 导出和出图，再转成网页格式。

这里是工具、规则、第 2 批半成品和进度。**第 2 批没有一处做完，也没有接进地图。**

| 想做什么 | 看哪里 |
|---|---|
| 从游戏关卡里切模型 | [做一座地标](../docs/做一座地标.md)，用[开发资源包](https://github.com/madoka-chann/pgr-atlas/releases/tag/models-20261223) |
| 只改好现有的一座 | [模型](../docs/模型.md#改现在的一座) |
| 接着做没有关卡的地点 | 这个文件夹 |

## 先看这三样

1. [规则](规则.md)：先查游戏原模型、哪些算依据、面数和材质上限、显卡不超过 80%。
2. [第 2 批进度](进度/第2批进度.md)：35 处各做到哪一步，从哪里接着做。
3. [剩余模型计划](进度/剩余模型计划.md)：每处的正文依据、查过哪些场景、要补什么。较早的清单在[没做的地点](进度/没做的地点.md)。

## 里面有什么

```
lib/        建模、贴图、地形、导出、转格式
batch/      第 2 批共用的零件（b4 land town bx kz game）、排队出图、核对引文
batch/notes/  已写好的 4 处说明
tools/      cut.mjs、fromglb.mjs（盖进地标工具），查游戏.py、看场景.py
<编号>/     23 处半成品，每处一个 tex.py（贴图）和一个 model.py（模型）
进度/       进度和计划
```

## 要准备什么

原来是在 Windows 11 上用 Git Bash 跑的，别的系统没试过，排队出图那部分只能在 Windows 上用。

- [Blender](https://www.blender.org/) 5.3、Node.js 22 以上、[Git](https://git-scm.com/)（带 Git Bash）。
- Python 3.13，装好 `requirements.txt`。
- [开发资源包](https://github.com/madoka-chann/pgr-atlas/releases/tag/models-20261223)里的 `landmark-kit.zip`，解压后照它的教程跑一次 `npm install`。
- 把这里 `tools/` 的 `cut.mjs`、`fromglb.mjs` 盖进它的 `tools/`。**以这里的为准**：资源包是 12 月 23 日的，少了发光材质要用的材质名单、补水面和地面的 `disk`、6 万面上限。
- 显卡最好是 NVIDIA：排队出图靠它的驱动读占用。

仓库里没有、要自己准备的：

| 东西 | 什么时候要 | 设在哪 |
|---|---|---|
| 照片贴图（Poly Haven，CC0） | 都要 | 下面第 2 步会下载 |
| 游戏场景 `.glb` | 查原模型、切零件 | `PGR_SCENES` |
| 切出来的零件 | 只有 abandoned-park、constanze-water-park、forest-resort | `PGR_PARTS`，照 `batch/parts.json` 切 |
| 剧情正文表 | 用 `batch/notes.py` 核对引文 | `PGR_TEXT` |

正文表是制表符分隔的文本，每行六列：章节编号、章名、影片编号、行号、说话人、正文。

## 怎么开始

都在 Git Bash 里，从这个文件夹开始：

```bash
cp local.example.sh local.sh        # 1. 打开 local.sh，改成自己电脑上的路径
. lib/env.sh                        #    每次新开窗口都要先跑这一行
"$BP" lib/fetch_ph.py $(cat batch/贴图.txt)   # 2. 下载用到的照片贴图

cd ruined-chapel
"$BP" model.py --mesh               # 3. 只查几何，看面数、出界和没登记的贴图
cd ..

"$BP" batch/pool.py 1               # 4. 另开一个窗口跑排队，数字是最多同时几座
bash batch/render.sh ruined-chapel "a,180,18,0,0,6,40;b,215,14,0,0,6,40;c,180,40,0,0,4,60"
```

- 近景镜头写成“名字，方位，仰角，看向的 x、y、z，距离”，方位 180 是从南面看。必须是 a、b、c 三个，第 2 批定好的在 `batch/近景镜头.txt`。
- 图出在 `batch/look/<编号>.jpg`：上排南、北、俯视，下排三个近景。
- 要停排队：新建一个空文件 `batch/stop`，手上的做完就退；下次开之前把它删掉。
- 新开一座：`bash batch/new.sh <编号>`，照现有的 `tex.py`、`model.py` 写。
- 做好以后写 `batch/notes/<编号>.py`，跑 `"$BP" batch/notes.py <编号>`，再照[做一座地标](../docs/做一座地标.md)放进地图。

## 没验证过的

放上来之前，脚本里的本机路径都改成了可配置的，原来每座各放一份的零件挪到了 `batch/`。改完只查了语法和能不能导入，**没有重新建模、出图**。第一次用请先拿一座跑通。

## 权利

工具和脚本按仓库的 [MIT 许可证](../LICENSE)。引用的剧情原文和从游戏里切的零件，权利归《战双帕弥什》原权利人，不在许可证范围内。
