# AGENTS.md — 《千禧校园》（ARI-8）接手入口

> **其他代理接手本项目，请先读完本文件。**  
> 私有仓库：https://github.com/QiudaoyuyuLV/millennium-school-film  
> 更完整的背景与目录说明见 [`README.md`](README.md)。改动记录见 [`rebuild_architecture/lookdev_round11/PROGRESS.md`](rebuild_architecture/lookdev_round11/PROGRESS.md)。  
> 动手前请先读创作规范仓库 https://github.com/QiudaoyuyuLV/ximinsi-creative-spec（入口同样是该仓库的 `AGENTS.md`）。

时间均以 Asia/Shanghai（UTC+8）为准。本文不代替开渲许可：用户已停止相关渲染，未经明确同意不要自行开渲。

---

## 1. 项目是什么、规格、质量门槛

《千禧校园》（项目编号 ARI-8）是一条 **25 秒、第一人称** 的千禧年代中国校园短片：日光下的教学楼走廊，窗边光束清晰可数；红闪之后，窗外挂满应试横幅，走廊被红光浸透。横幅挂在楼 **外面**，从室内透过窗户看到的标语是 **镜像**。北翼是一栋一层的 **学生食堂**（马赛克瓷砖墙、绿色钢窗、带锈迹的搪瓷招牌「学生食堂」），不再是挡住阳光的四层配楼。

这不是对参考片的复制，而是按同一套审美标准重新建造。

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
| 色彩 | AgX。阳光与曝光在红相时不变，红色来自窗外布的滤光，不靠改灯光做调色 |

硬规则：不为赶工降低分辨率、采样、反弹或删掉效果。全片 600 帧正式渲染必须等六个镜头的 1440 终版都通过 8.5 分门槛、并经核对与用户同意后再开始。

---

## 2. 截至 2026-11-27 的诚实状态

当前可重建场景以 `rebuild_architecture/lookdev_round11/build_r12.py` 为准（R12N 淡豆绿色墙裙等修改已写入该脚本）。R10 / R11 / R12 没有在本仓库保存整场景 `.blend`，需要用 Blender 4.5 执行脚本生成。

| 镜头 | 诚实分数 | 终版核对（1440×1080 / 1024 spp） |
|---|---|---|
| S1 窗边光束 | 8.5 | 已在 Mark1 出帧，见 `rebuild_architecture/lookdev_round11/previews/mark1_r12N_S1_f0060_final1440_1024.png` |
| S2 走廊与墙裙 | 8.5 | 已在 Mark1 出帧（R12N2，墙贴花外移 1 mm 后墙裙可读），见 `lookdev_round11/previews/mark1_r12N2_S2_f0120_final1440_1024.png` |
| S3 红光 | 8.5 | 已有一张 1440 终版（`mark1_r12N_S3_f0200_final1440_1024.png`），但是 **贴花间距修正之前** 渲的，需要按 R12N3 重渲后才能算最终核对 |
| S4 镜像横幅 | 8.5 | 盒子上 lookdev 质量已到 8.5；本仓库还没有 R12N 的 1440 终版静帧 |
| S5 标语 / 天花板 | 8.5 | 同上，S5 天花板提亮后的 1440 终版待 R12N3 |
| S6 室外全景 | 8.5 | R12L 起室外全景已到 8.5；本仓库里最新 1440 终版是 R12L 的 S6（`lookdev_round11/previews/r12L_S6_f0560_final1440_1024.png`），R12N 的 S6 终版待 R12N3 |

- **全片正式渲染尚未开始**，按当时实测估算大约 **66 小时**。
- `jobs_r12N3`（S3 重渲 + S4 / S5 / S6 终版核对）**还没有跑**。2026-11-26 22:52 用户决定当晚先渲《焦散》，之后没有再启动学校片的 Mark1 任务。
- 用户已于 **2026-11-27** 要求停止《焦散》泳池全尺寸重渲、停止河流全片渲染。这两项不再占用 Mark1 队列，但 **不要自行重开它们，也不要自行开始学校片渲染**。须等用户明确同意。
- 对比图：`rebuild_architecture/previews/R12N_before_after_sheet.jpg`、`R12N_finals_contact_sheet.jpg`。
- 最终音轨未生成；`docs/` 里是分镜与声音设计，不是完成音轨。

---

## 3. 环境准备

### 3.1 克隆本仓库

```bash
git clone https://github.com/QiudaoyuyuLV/millennium-school-film.git
cd millennium-school-film
git lfs install
git lfs pull
```

仓库是私有的，需要有权限的账号。大二进制走 Git LFS。GitHub Free 的 LFS 额度是每个账号 **10 GiB 存储 + 每月 10 GiB 带宽**，同一账号下所有仓库共享。本仓库 LFS 约 **1.01 GiB**（586 个对象）。不要打印 `GH_TOKEN`。

**不要把仓库克隆到** `/workspace/films/ARI-8_millennium_school_20261125`：同一盒子上这个原制作目录还在，且含有未进 GitHub 的旧文件。覆盖它会有丢失风险，也未经允许。

### 3.2 路径对照

仓库根目录对应原制作目录。相对路径保持一致。

| 说明 | 路径 |
|---|---|
| 原制作目录（同一盒子上仍在，不要覆盖、不要删除） | `/workspace/films/ARI-8_millennium_school_20261125` |
| 本仓库在本盒子上的工作副本 | `/workspace/millennium-school-film` |
| 当前建景脚本 | `rebuild_architecture/lookdev_round11/build_r12.py` |
| Mark1 输入工程（仓库内副本） | `rebuild_architecture/lookdev_round4_surface/scene/ARI8_surface_d3.blend` |
| Mark1 工作目录 | `C:\Users\marko\render\ARI8\r11\` |
| Mark1 输入工程 | `C:\Users\marko\render\ARI8\scene_in\ARI8_surface_d3.blend`（即 r11 下的 `..\scene_in\ARI8_surface_d3.blend`） |

同一盒子上的代理：原制作目录和本 git 工作副本都在。查历史文件用原目录；改仓库内文档与脚本在工作副本里进行，不要去改、删原目录。云端代理只有克隆结果时，仓库根就当作制作根来用。

### 3.3 只在夸克（以及原制作目录）里的文件

按用户「只要最新」的决定，有 **45 个文件、共 1.38 GB** 没有进 GitHub（旧版 `.blend`、日志传输 zip、材质源 zip）。清单见 [`MANIFEST_NOT_UPLOADED.md`](MANIFEST_NOT_UPLOADED.md)。当前用 `build_r12.py` 重建场景，**这些旧文件不是继续 R12N / 开全片所必需的**。

完整备份在夸克：

- 文件夹名：`ARI-8_millennium_school_20261125`
- 分享链接：REDACTED
- 提取码：`REDACTED`（私密链接）

下载后按 MANIFEST 里的相对路径，放到与原制作目录相同的布局下。同一盒子上这些文件已经在原制作目录里，一般不必再下。网盘上目前有两份内容相同的该文件夹，未经用户明确允许不要删除任何一份。

### 3.4 生成场景（不自动开渲）

需要 **Blender 4.5**。盒子上的二进制是 `/workspace/tools/blender-4.5.10-linux-x64/blender`。

```bash
BLENDER=/workspace/tools/blender-4.5.10-linux-x64/blender
ROOT=rebuild_architecture/lookdev_round11
$BLENDER -b -P "$ROOT/build_r12.py" -- --help
```

具体镜头参数以 `mark1_jobs/jobs_r12N.txt` 为准，例如 S1：

```
--shot S1 --frames 60 --sun 50 --elev 33 --density 0.08 --exposure -0.55
```

再按需要加上 `--final`（1440 / 1024 spp）或 lookdev 采样。不要把预览参数写回要保存的工程。输入工程用 `rebuild_architecture/lookdev_round4_surface/scene/ARI8_surface_d3.blend`（与 Mark1 上 `scene_in\ARI8_surface_d3.blend` 为同一文件）。

---

## 4. 机器与工具

| 项 | 值 |
|---|---|
| 盒子 Blender | `/workspace/tools/blender-4.5.10-linux-x64/blender` |
| Mark1 | Win11，RTX 5060 8G，machineId `f3d30110-c1a5-4bce-949b-e373fbce076c` |
| Mark1 Blender | `C:\Program Files\Blender Foundation\Blender 4.5\blender.exe` |
| 学校片工作目录 | `C:\Users\marko\render\ARI8\r11` |
| 《焦散》工作目录（排队避让用） | `C:\Users\marko\render\ARI11` |
| 河流输出（ARI-7，已停止，不属于本仓库） | `C:\Users\marko\render\river\r15_full` |

Mark1 上同一时间只跑一个渲染。`mark1_jobs/run_jobs12q.ps1` 在每个任务开始前会检查：`C:\Users\marko\render\ARI11\queue.txt` 是否还有未完成任务；是否已有 `blender.exe` 在运行。任一成立就立刻退出（退出码 4 或 3），**不会杀掉已有进程**。

---

## 5. 下一步（按顺序）

**未经用户明确同意，不要启动下面任何渲染。** 用户已停止焦散与河流渲染，也还没有下令开学校片全片或 R12N3。

1. 读完本文件、[`README.md`](README.md)、[`rebuild_architecture/lookdev_round11/PROGRESS.md`](rebuild_architecture/lookdev_round11/PROGRESS.md)，并先读创作规范仓库。
2. 在 Mark1 上确认没有 `blender.exe` 在跑，也没有第二份队列脚本。查进程可用（不要杀进程）：

   ```powershell
   Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'after_ari11|runq.ps1|blender|run_jobs12q' } | Select ProcessId, CommandLine
   ```

   `after_ari11.ps1` 曾计划在焦散队列结束后自动跑 `jobs_r12N3` 再跑河流。用户已要求停止河流，接管时不要自动把这条链再跑起来。
3. **仅在用户明确同意之后**，在 `C:\Users\marko\render\ARI8\r11\` 跑 R12N3（S3 因贴花修正需要重渲，加上尚未落到 1440 终版的 S4、S5、S6）：

   ```powershell
   powershell -File run_jobs12q.ps1 -Tag r12N3 -JobsFile jobs_r12N3.txt -Quality --final
   ```

   任务表见 `mark1_jobs/jobs_r12N3.txt`。一次一个任务。长渲染必须有人盯着，中断则从停下的帧续渲，不重头来、不杀进程。
4. 把新的 1440 终版核对帧收回，确认六个镜头都仍至少 8.5 分。请 ted 做只读复审。
5. **六个镜头都确认到 8.5 分、并且用户再次明确同意之后**，再开全片 600 帧正式渲染（约 66 小时）。全程要有看守，中断则从停下的帧续渲。
6. 全片完成后再合成 25 秒成片（H.264 High yuv420p BT.709，母版 ProRes 或更高），做逐帧检查。声音需要真实拟音／有许可证素材，目前还不是完成音轨。
7. Mark1 用户目录里若有复制错位置的脚本，须等西敏寺决定后才能清理。未经允许不要删除任何文件。

---

## 6. 硬规则

- 不为赶工降低质量设置（分辨率、采样、反弹），也不删掉效果。
- Mark1 同一时间只跑一个渲染。
- 测试帧通过 QA、并且用户明确同意重启之后，才能开全片或重开已停止的渲染。用户已停止相关渲染，不要自行重开。
- 长渲染必须有人盯着；中断则从停下的帧续渲。
- 永远不要杀 Mark1 上的进程。永远不要动用户在 Mark1 上的 Chrome。未经用户明确允许，不得删除任何文件。
- 默认成片 4:3、1440×1080、24 fps。
- 光要电影感。不要迪斯科 RGB 闪烁。不要用雾、压暗或景深去遮盖薄弱的建模（场景里已有的体积尘埃是窗边光片效果，密度 0.08，不是拿来遮丑的后期雾）。
- 动手前先读创作规范仓库 https://github.com/QiudaoyuyuLV/ximinsi-creative-spec（入口 `AGENTS.md`）。
- 永远不要打印 `GH_TOKEN`。
- 北京时间 23:30 之后保持安静，除非有真正的结果。

---

## 7. 关键文件索引（以最新为准）

| 文件 | 作用 |
|---|---|
| `rebuild_architecture/lookdev_round11/build_r12.py` | **当前建景脚本**，R12N 修改已写入；打开 `ARI8_surface_d3.blend` 时重建场景 |
| `rebuild_architecture/lookdev_round11/build_r11.py` | R11 源脚本，已被 `build_r12.py` 取代，保留备查 |
| `rebuild_architecture/lookdev_round11/sim_banner_cloth.py` | 横幅布料解算 |
| `rebuild_architecture/lookdev_round11/make_r12_textures.py`、`make_r12b_textures.py` | R12 贴图 |
| `rebuild_architecture/lookdev_round11/PROGRESS.md` | R11–R12N 进度、打分、耗时 |
| `rebuild_architecture/lookdev_round4_surface/scene/ARI8_surface_d3.blend` | 当前流程的输入工程（最新保留的表面段 .blend） |
| `rebuild_architecture/scene/ARI8_architecture_a6.blend` | 建筑段当时的最新工程，不是当前全片场景 |
| `mark1_jobs/run_jobs12q.ps1` | Mark1 终版任务运行器（有其他 blender 或 ARI-11 队列时自动退出，不杀进程） |
| `mark1_jobs/jobs_r12N.txt` | R12N 六个镜头的任务表 |
| `mark1_jobs/jobs_r12N3.txt` | **待跑**：S3 重渲 + S4 / S5 / S6 终版核对 |
| `build_school.py`、`validate_scene.py`、`render_keyframes.py`、`scene/ARI8_school_FINAL_r5.blend` | 第一版 / r5 工程，已被 R12 脚本流程取代，保留备查 |
| `README_制作与渲染.md`、`CURRENT_VERSION.txt` | 早期 r5 说明，历史文档 |
| `MANIFEST_NOT_UPLOADED.md` | 未进 GitHub、仅在原目录与夸克的文件清单 |

---

## 8. 联系人

- **西敏寺**：导演与项目主人；审美、是否开渲、是否删除或下载的最终决定权。
- **ted**：独立只读复审（不改文件、不开渲）。
- **Ari**：此前负责画面、渲染调度与本仓库交接的代理。

本片尚无锁定配乐。

---

## 9. 文档里无法在此核实的缺口

- R12N3 尚未执行。Mark1 的 `C:\Users\marko\render\ARI8\r11\` 里可能仍留有更早轮次（R12 / R12L / R12N 的 S1–S3 等）的终版帧；本仓库没有逐一核对这些 Mark1 本地文件。不要假定 S4–S6 的 R12N 1440 终版已经在 Mark1 上。
- 「约 66 小时」是上传仓库时按当时实测做的全片估算，不是新测的数字。开全片前应以当时 Mark1 单帧耗时重新估算。
- 夸克上该文件夹有一份重复拷贝。不要擅自删除。
