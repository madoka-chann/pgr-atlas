# 一起来做

不用有经验，也不用会写代码。拿不准的先在 QQ 群 731668751 或 [Discord 群组](https://discord.gg/24hawEmBMs)问一声，免得两个人做重。有哪些事可以做，见 [README](README.md#一起来做)。第一次改，跟着文档站的[第一次改动](https://madoka-chann.github.io/pgr-docs/map/start/first-change/)做一遍。

**English:** pull requests are welcome in any language you can write. Commit and PR titles can be in Chinese or English and follow the format below. The PR body needs the two headings from the template, `改了什么` (what and why) and `验证` (how you checked).

## 不写代码

- 发现写错了、打不开：[提 issue](https://github.com/madoka-chann/pgr-atlas/issues/new/choose)，写清依据是哪一章哪一段。
- 改模型：在地图上点开那座，点卡片上的“上传模型”，不用 GitHub 账号。建新的一座，看[做一座地标](docs/做一座地标.md)。

## 写代码或改数据

1. Fork，新开一个分支，照 [README](README.md#在自己电脑上跑)在本机跑起来。
2. 运行一次 `git config core.hooksPath .githooks`，以后提交和推送时会自动检查。
3. 改。一个 PR 只做一件事。
4. 跑 `npm run check`。没过的会写明错在哪、怎么改。
5. 动了界面的，再测改到的那一部分，白图、夜图、沙盘，电脑和手机横竖屏都看一眼：

   ```
   npm run test:browser -- --part=pages
   ```

   有哪些部分，见 `scripts/test-browser.mjs` 里的 `PARTS`。默认用 Edge，换别的设环境变量 `BROWSER_CHANNEL`，例如 `chrome`。
6. 推到自己的分支，开 PR，正文照模板填。

合进 `main` 就会发布到网站，所以由维护者来合。

`src` 里新写的文件用 `.ts`、`.tsx`。旧的 `.mjs`、`.jsx` 可以照旧改，里面的类型问题只许少不许多。改好了几处，跑 `npm run types -- --save` 记下来。

## 用 AI 写的

可以用，同样欢迎：

- 在 PR 里写一句用了什么工具、做了哪一部分。
- 不用读懂每一行，但要说得清解决什么、为什么这样改。
- 自己打开网页试过再提，动了画面的附截图。没人试过的、AI 自己提的 PR 不收。
- 剧情、出处和译名要自己核对，AI 很容易编。

## 标题怎么写

提交和 PR 的标题用同一种写法，中文、英文都行，最多 72 个字符，末尾不加句号：

```
fix(data): 九龙的位置挪到珠江口
```

- 开头是“类型(范围): ”，范围可以不写。能用的类型和范围写在 [`scripts/check-pr.mjs`](scripts/check-pr.mjs) 开头，写错了检查会列出来。
- 说清改了什么，不写 `update earth.json`、`fix bug` 这种。
- 正文可以用中文，和标题之间空一行，写为什么改、波及哪里。

## 检查会拦下的

完整的在 [`scripts/check.mjs`](scripts/check.mjs) 和 [`scripts/rules.mjs`](scripts/rules.mjs)，最常碰到的是这些：

| 改了什么 | 要注意 |
| --- | --- |
| 文件 | 不收语音、视频、压缩包、没登记的字体和图片；不能有密钥，也不能写自己电脑上的路径 |
| 样式 | 字号用 `--t1` 到 `--t12`，间距只用固定几档，粗细靠换字体；新颜色三套样子都要写 |
| 界面上的字 | 直接写进网页的中文包一层 `tr('…')`，站内网址包 `pageUrl(…)` |
| 地点 | 写明位置有多确定（`sure`）、依据（`why`）和正文出处（`cite`），以及读到哪一章才能看到（`first`） |
| 模型 | 自己建的要在 `public/data/credits.json` 署名，不想署名也写一条 |
| 文档 | 链接指的文件要在 |

缺译文只提醒，不算没过，界面会先显示中文。

## 检查查不出来的

- **不编。** 剧情查得到才写，查不到就写不知道，推断的标明是推断。
- **不剧透。** 想一下只读到这一章的人，看到这句话会不会被剧透。
- **台词一字不差**，写明谁说的、出自哪一章，不要整段搬。
- **别人的东西先问**，写明来源和许可。
- issue 和 PR 所有人都看得到，不要写手机号、QQ 号。

想长期一起做，或者要接手关卡、剧情资料库和服务器，看[接手开发](docs/接手开发.md)。
