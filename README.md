# ARI-8《千禧校园》（millennium-school-film）

> **私有仓库。** 西敏寺短片《千禧校园》（项目编号 ARI-8）的源码、场景、文档、进度笔记、预览图与对比表。
>
> **接手入口：请先读 [`AGENTS.md`](AGENTS.md)。**
>
> GitHub Free 的 LFS 额度是每个账号 **10 GiB 存储 + 每月 10 GiB 带宽**，同一账号下所有仓库共享（官方文档：https://docs.github.com/en/billing/concepts/product-billing/git-lfs）。先前文档曾误写成「免费版约 1 GB」，那是写文档时的错误。本仓库按用户「只要最新」的决定，只收录最新版本；历史中间版本的 `.blend`、日志里的传输压缩包，以及材质源 zip 没有推上来。完整清单见 [`MANIFEST_NOT_UPLOADED.md`](MANIFEST_NOT_UPLOADED.md)。这些文件仍完整保留在制作目录 `/workspace/films/ARI-8_millennium_school_20261125/`，也已备份到夸克网盘文件夹 **「ARI-8_millennium_school_20261125」**（[分享链接](REDACTED)，提取码 REDACTED，私密链接）。没有删除、也没有移动原文件。

## 项目目标

做一条 **25 秒、第一人称** 的千禧年代中国校园短片：

- 日光下的教学楼走廊，窗边光束清晰可数；
- 红闪之后，窗外挂满应试横幅，走廊被红光浸透；
- 横幅挂在楼 **外面**，从室内透过窗户看到的标语是 **镜像**；
- 北翼不再是挡住阳光的四层配楼，而是一栋一层的 **学生食堂**（马赛克瓷砖墙、绿色钢窗、带锈迹的搪瓷招牌「学生食堂」）。

这不是对参考片的复制，而是按同一套审美标准重新建造。

## 规格与质量门槛

| 项 | 标准 |
|---|---|
| 画幅 | 4:3，1440×1080 |
| 帧率 | 24 fps |
| 时长 | 25 秒（1–600 帧） |
| 渲染器 | Blender 4.5 + Cycles（Mark1 上用 OptiX） |
| 最终采样 | 1024 spp，min 256，adaptive 0.003 |
| 降噪 | OIDN Accurate（albedo / normal） |
| 输出 | 16-bit RGB PNG 序列，禁止直接渲有损视频作为母版 |
| 质量门槛 | **每个镜头至少 8.5 分** 才开全片正式渲染 |
| 硬规则 | 不为赶工降低分辨率、采样、反弹或删掉效果 |

色彩管理用 AgX。阳光与曝光在红相时不变，红色来自窗外布的滤光，不靠改灯光做调色。

## 当前状态（R12N，截至 2026-11-27 北京时间）

当前可重建场景以 `rebuild_architecture/lookdev_round11/build_r12.py` 为准（R12N 淡豆绿色墙裙等修改已写入该脚本）。R10 / R11 / R12 没有在本仓库保存整场景 `.blend`，需要用 Blender 4.5 执行脚本生成。

| 镜头 | 诚实分数 | 终版核对（1440×1080 / 1024 spp） |
|---|---|---|
| S1 窗边光束 | 8.5 | 已在 Mark1 出帧，见 `lookdev_round11/previews/mark1_r12N_S1_f0060_final1440_1024.png` |
| S2 走廊与墙裙 | 8.5 | 已在 Mark1 出帧（R12N2，墙贴花外移 1 mm 后墙裙可读），见 `mark1_r12N2_S2_f0120_final1440_1024.png` |
| S3 红光 | 8.5 | 已有一张 1440 终版，但是 **贴花间距修正之前** 渲的，需要按 R12N3 重渲后才能算最终核对 |
| S4 镜像横幅 | 8.5 | 盒子上 lookdev 质量已到 8.5；本副本里还没有 1440 终版静帧 |
| S5 标语 / 天花板 | 8.5 | 同上，S5 天花板提亮后的 1440 终版待 R12N3 |
| S6 室外全景 | 8.5 | R12L 起室外全景已到 8.5；本副本里最新 1440 终版是 R12L 的 S6，R12N 的 S6 终版待 R12N3 |

- **全片正式渲染尚未开始**，按当时实测估算大约 **66 小时**。用户已于 2026-11-27 要求停止《焦散》泳池全尺寸重渲和河流全片渲染，这两项不再占用 Mark1 队列；但全片仍须等六个镜头的 1440 终版都通过 8.5 分门槛、并经用户明确同意后才能开始，不要自行开渲。
- 对比图：`rebuild_architecture/previews/R12N_before_after_sheet.jpg`、`R12N_finals_contact_sheet.jpg`。
- 更完整的改动记录见 `rebuild_architecture/lookdev_round11/PROGRESS.md`。

## 目录说明

```
AGENTS.md                          接手入口（其他代理请先读这个）
README.md                          本文件
MANIFEST_NOT_UPLOADED.md           按「只要最新」未推送、仅在原目录与夸克的文件清单
README_制作与渲染.md               早期 r5 工程的制作说明（历史）
CURRENT_VERSION.txt                早期工程指针（已被 R12 脚本流程取代）
build_school.py 等                 第一版建景 / 验证 / 关键帧脚本
assets/                            早期横幅字体等
docs/                              早期分镜与验证记录
scene/                             早期工程；本仓库只保留最新的 ARI8_school_FINAL_r5.blend
previews/                          早期对比图
x_reference/                       结构研究参考（仅私有研究，不是可分发贴图）
mark1_jobs/                        Mark1 队列脚本
  run_jobs12q.ps1                  终版质量任务运行器（有其他 blender 或 ARI-11 队列时自动退出，不杀进程）
  jobs_r12N.txt                    R12N 六个镜头的任务表
  jobs_r12N3.txt                   待跑：S3 重渲 + S4 / S5 / S6 终版核对
rebuild_architecture/              建筑重做之后的主工作区
  build_architecture.py            建筑重建脚本（a 段）
  docs/                            交接、材质来源
  assets/                          CC0 贴图（已解压）及来源记录
  scene/ARI8_architecture_a6.blend 建筑段最新工程
  lookdev_round2 … lookdev_round8  各轮 lookdev（文档、预览、该轮最新 .blend）
  lookdev_round9                   文档（该轮未保存可用工程）
  lookdev_round10                  R10：分镜拆分、窗外横幅、预览与日志
  lookdev_round11/                 当前轮（R11 / R12 / R12N）
    build_r12.py                   当前建景脚本（以此为准）
    build_r11.py、sim_banner_cloth.py、make_r12*_textures.py
    PROGRESS.md                    进度与打分
    previews/                      含 Mark1 1440 终版静帧和各轮小图
    assets/                        R12 贴图与字体
```

## 如何重建与渲染

需要 **Blender 4.5**。盒子上的二进制是 `/workspace/tools/blender-4.5.10-linux-x64/blender`。Mark1 上是：

`C:\Program Files\Blender Foundation\Blender 4.5\blender.exe`

工作副本在 Mark1 的 `C:\Users\marko\render\ARI8\r11\`，输入工程为 `..\scene_in\ARI8_surface_d3.blend`，用 `build_r12.py` 在打开时重建场景。

### 在盒子上生成场景（不自动开渲）

```bash
BLENDER=/workspace/tools/blender-4.5.10-linux-x64/blender
ROOT=rebuild_architecture/lookdev_round11
$BLENDER -b -P "$ROOT/build_r12.py" -- --help
```

具体镜头参数以 `mark1_jobs/jobs_r12N.txt` 为准，例如 S1：

`--shot S1 --frames 60 --sun 50 --elev 33 --density 0.08 --exposure -0.55`

再按需要加上 `--final`（1440 / 1024 spp）或 lookdev 采样。不要把预览参数写回要保存的工程。

### 在 Mark1 上跑终版核对（一次一个任务，不抢正在进行的渲染）

在 `C:\Users\marko\render\ARI8\r11\` 下：

```powershell
powershell -File run_jobs12q.ps1 -Tag r12N3 -JobsFile jobs_r12N3.txt -Quality --final
```

`run_jobs12q.ps1` 在每个任务开始前会检查：

1. `C:\Users\marko\render\ARI11\queue.txt` 是否还有未完成任务；
2. 是否已有 `blender.exe` 在运行。

任一成立就立刻退出（退出码 4 或 3），**不会杀掉已有进程**。不要手动打断正在跑的《焦散》或河流渲染。不要动用户在 Mark1 上的 Chrome。不要在未获明确允许时删除任何文件。

六个镜头的任务表见 `mark1_jobs/jobs_r12N.txt`。`jobs_r12N3.txt` 按进度记录整理，包含需要重渲的 S3，以及尚未在本副本中落到 1440 终版的 S4、S5、S6。

全片 600 帧正式渲染必须等六个镜头的 1440 终版都通过 8.5 分门槛、并经核对之后再开始。

## 下一步

1. 《焦散》泳池全尺寸重渲和河流全片渲染均已于 2026-11-27 由用户要求停止，Mark1 队列当前不再被这两项占用。在用户明确同意后，再跑 `jobs_r12N3` 完成 S3 重渲与 S4–S6 的 1440 终版核对。未经同意不要自行开渲。
2. 请 ted 做只读复审。
3. 六个镜头都确认到 8.5 分、并且用户再次明确同意后再开全片正式渲染（约 66 小时），全程要有看守，中断则从停下的帧续渲，不重头来、不杀进程。
4. 全片完成后再合成 25 秒成片（H.264 High yuv420p BT.709，母版 ProRes 或更高），做逐帧检查。
5. Mark1 用户目录里若有复制错位置的脚本，须等西敏寺决定后才能清理。

## 相关仓库

创作规范在私有仓库 [ximinsi-creative-spec](https://github.com/QiudaoyuyuLV/ximinsi-creative-spec)。
