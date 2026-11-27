# ARI-8 R11 进度（2026-11-26 18:55 北京时间）

R11 = 用户 5 项修复 + 镜像字压暗。源脚本 `build_r11.py`（由 lookdev_round10/build_r10.py 派生，R10 文件未改动）。
Mark1 副本：`C:\Users\marko\render\ARI8\r11\`（build_r11.py、assets、run_jobs.ps1、jobs_r11f.txt）。没有删除任何文件，没碰 Chrome，没渲序列。

## 做了什么
1. **天空**：世界节点按光路拆分。相机光线 / 直穿玻璃（漫反射深度 0、光泽深度 0、非阴影光线）看到 sky_cam=0.8 的正午蓝天；所有照明路径仍用 sky=0.02；体积散射看不到世界。室内对比不变，外景天是明亮的蓝。
2. **整栋教学楼**：走廊现在是 4 层楼（层高 3.6m）的一层。原一楼窗墙 1043 个真实构件（钢窗、玻璃、窗台、合页…）做成集合实例向上复制 3 层；45×195 白色条砖贴面（勾缝、窗台下雨水流痕、女儿墙下流挂、墙根返潮），灰色花岗石勒脚，25 片竖向混凝土遮阳鳍（窗间墙 + 窗棂线），每层楼板檐线，两端山墙，屋面板、女儿墙、压顶、绿漆护栏，4 根 PVC 落水管（雨水斗、管卡、管靴），屋顶红色钢字“决战高考 金榜题名”+角钢架。旧红帆的拉索/斜撑全部隐藏。上层窗后有暗的走廊壳体。外景单独一盏“天穹补光”，只通过灯光链接照外立面，走廊和体积看不到它。
3. **布料横幅**：Blender 布料解算（sim_banner_cloth.py，6 种变体：4 扣/3 扣/5 扣、下扣断一个、上角松脱、下摆自由）→ 真实的扣间垂兜和 V 形褶。黄铜扣眼、尼龙系带（带线头）、横穿遮阳鳍前缘的镀锌铁丝；毛边不规则。四层 × 8 个窗洞 = 64 幅标语 + 32 条素红窗头幔，每扇窗都盖住。横幅两侧各伸出 8cm 盖住窗间墙缝，光线追踪探测：红相时白色直射阳光只剩 3 条细缝。
4. **S1 光片**：遮阳鳍把低角度阳光切成一片一片；地面光斑变成分开的窄条，空气中的光片分得开、数得出来（体积密度 0.03→0.08，太阳 40→50，曝光 −0.8→−0.55，全片统一）。
5. **S2 旧痕**：掉漆成簇（椅背/门口），掉漆圈露出老奶油色漆层和水泥；门框边手摸黑渍加重；墙根返潮（波浪潮线、白色盐霜、起皮）；一块刷补的墙裙漆；撕掉通知后留下的胶带印；短的黑色鞋擦痕替代长条刷痕；墙角积灰加深。
6. **镜像字**：背光的漆字透射改为深褐红（不再发黄）；室内一侧看到的是布背面（红布 + 渗过来的深红字），不再是正面黄字。

## 结果（诚实）
- 对比图：`previews/R11_before_after_sheet.jpg`（左 R10 终版，右 R11 小图）。
- Mark1 GPU lookdev（720×540 256spp）：`previews/r11a_*`、`r11b_*`；盒子 CPU 检查：`previews/boxchk*`。
- **终版质量（1440 / 1024spp）的 R11 测试帧还没渲**：18:30 之后 Mark1 一直在跑河流测试（build_river_r15，48 帧裁切动画，18:52 时 4/48）。按新的优先级（ARI-11 → 河流全片 → ARI-8）没有打断，也没有抢空档。队列已写好：`r11\jobs_r11f.txt`（S6 560、S1 60、S2 130、S3 200、S4 250、S5 480），运行器检测到其他 blender 就直接退出。

自评（R10 → R11，基于小图）：S1 光片 5→7；S2 旧痕 5→6.5（还是在阴影里，阳光到不了左墙）；S3 红闪 6→7；S4 镜像字 6.5→7.5；S6 全校 4→7；整体 6→7。还不是“电影级”：外立面大部分被横幅盖住，条砖/落水管细节远景读不出来；屋顶钢字偏小；窗玻璃仍偏白。

## ETA
R10 在 Mark1 实测 45.1 h。R11 加了实例楼层、64 幅布料横幅和更浓的体积。Mark1 lookdev 相对耗时：S1 22s、S2 19s、S3 29s、S4 33s、S5 31s、S6 11s（720/256）。**暂估 48–55 h**（单进程），要等 jobs_r11f 的终版测试帧跑完才能给出准确数字。
不建议现在开全片：先跑完 6 张终版测试帧并通过 QA。

## R12i: 2026-11-26 20:45 (UTC+8), ted-review pass (box CPU lookdev, plus 2 Mark1 finals while ARI-11's queue was empty)
Script: build_r12.py, new flags --weave --trans --trans_fac --diff_through --panel_x --panel_fold --panel_gap --fin_col --pick (probe).
Changes:
- Ground-floor banners are recessed panels tight to the facade (x 2.007-2.06). Cloth edges wrap onto the fin sides, so the cream fin strips that read as "white sheets" (found by the --pick ray probe) are gone.
- Cotton transmits more (weave 0.85, translucency 0.50 x 0.35), and diffuse bounce rays pass the cloth.
- Thread-density blotches, a 3 mm plain-weave bump and per-banner fade.
- Glass: Fresnel glossy layer with smudge roughness (camera/indirect only). Dust veil reduced.
- Dust volume falls to 0.22x at the glass, so the outside is visible through the windows.
- Corridor props: 2 desks, chairs, book stacks, mop and bucket. The far passage at the north end is reopened; the old veil closes it in the red phase.
- S6:
  - Upper-floor banners vary in width, height, tilt and fade; about 22% have a snapped tie and a dropped corner.
  - Long spandrel banner "拼搏一百天 圆梦在六月" across 4 bays.
  - Rooftop "决战高考" is now an alpha plane at roughly 2.3x size. The Black font's overlapping contours had rendered as holes.
  - Ping-pong table moved fully into frame. Fins changed to weathered ochre-grey.
- Sky: the Light Path split is a deliberate approximation (indirect sky 0.02, camera sky 0.8), not a physical sky. Raising indirect sky to 0.5 barely changed the corridor (fins and the opposite block occlude it).
Mark1 finals (1440/1024): S6 115.8 s/frame, S4 418.1 s/frame (R10: 77.4 / 271.5).
Sheet: ../previews/R12_before_after_sheet.jpg
Honest scores: S1 7.5, S2 6.0 (steeper reframe was worse; reverted to the r12a framing, not re-rendered), S3 7.5, S4 7.5, S5 7.0, S6 8.0. No shot is at 8.5 yet.

## R12j: 2026-11-26 21:05 (UTC+8)
- S2 is back on the r12a camera ((1.03,-1.70,1.50), lens 28).
- Sill carvings are now grime-packed dark grooves with a 3 mm bump. Ink is a deeper blue.
- Second X-tape on the nearest bay-1 pane.
- Real surface albedo (--lift): terrazzo x1.30, ceiling x1.15, mineral-paint walls x1.12. This gives more bounce from the sunlit patches; it is not a fill light.
- Glass grime is a dark absorbing film (bottom/corners 0.45, wipe streaks 0.14). Fins default to 0.30,0.27,0.21.
- Banner panels: sag is scaled by panel height, which fixed the S4 skirt gap. The cloudy blotches are replaced by fine weft slubs and a gentle thickness drift.
- The far passage veil uses the red skirt cotton. No visible change, because the passage is in shade.
- Tried and rejected: fin_depth 0.30 (washes out S1), density 0 (diagnostic only).
- Mark1 final: S2 346.2 s/frame. build_r12.py synced to Mark1 (MD5 afbf0fd5...).
- Sheet: ../previews/R12j_before_after_sheet.jpg
- Scores: S1 7.5, S2 7.5, S3 7.5, S4 8.0, S5 7.5, S6 8.0. Not at 8.5 yet.

## R12k: 2026-11-26 21:25 (UTC+8). Decision needed: north return wing shades the far corridor
- Done:
  - S2 salt-bloom/blister row broken into patches (--).
  - Old green float glass (camera tint 0.86,0.95,0.89; shadow trace 0.955,0.985,0.962) with a dark grime film.
  - Two procedural camphor trees (A 7.5,17.0 h8.5; B 10.6,16.9 h7.5; leaf atlas assets/r12/leaf_atlas.png), placed just outside the S6 frame (one crown edge frames the right side).
  - Test flag --low_return (diagnostic, default off).
  - Probes: --pick, --sunprobe.
- Finding (--sunprobe): the base set's 4-storey north return wing (y >= 18.2, top 13.8 m) blocks all direct sun to the facade for y > ~3 at sun az 50 / el 33. That is why:
  - S1 shafts stop mid-corridor and the far end is grey;
  - the S3/S5 far end can't glow (no direct sun on the red cloth);
  - the corridor end can't be sunlit: probe hits balcony slabs, columns, partitions;
  - trees can't be seen from S1: the view angles reach only fins and a slice of courtyard.
- Test --low_return 3.4 (return wing cut to 1 storey; crude, hides 507 objects): S1 shafts run much further down the corridor; S3 red pools reach mid-corridor, <0.08 drops 61% -> 51%.
- Options:
  - (a) Rebuild the return wing as 1-2 storeys (e.g. a single-storey lab or canteen block). Changes S6's right edge.
  - (b) Rotate the sun to come from the south-east (changes every shot's shaft layout; still one sun).
  - (c) Keep it; the far end stays dim.

## R12L: 2026-11-26 21:45 (UTC+8). Option (a): north wing rebuilt as a 1-storey student canteen
- Base return wing hidden at build time (872 objects: miny >= 17.95, maxx > 2.06; animation cleared). The teaching block's own north end wall is kept.
- New 学生食堂 (x 3.2-23.6, y 18.9-27.2, wall 4.6 m, parapet 5.25 m):
  - small-mosaic tile facade, terrazzo plinth, lime-washed parapet band with drip edge;
  - 5 steel windows each side (green paint, 4 lights + transom) and steel/glass double doors with kick plate;
  - entrance step and canopy on posts; box gutter, 3 downpipes with shoes;
  - enamel sign "学生食堂" with rust weep and rain grime (assets/r12/canteen_sign.png);
  - bicycle stand, swill bucket, chalkboard menu;
  - interior: cement floor, ceiling, 6 long tables with fixed stools;
  - red phase: all windows and the door bannered (banner_mesh rotated, hw=False).
- --old_return keeps the base wing (A/B tests).
- Ground-floor panels overlap more (lower 1.22-2.11, upper 1.97-2.92); this removed the S5 pale strips.
- Sun probe: facade sunlit to about y 10; camphor leaves dapple y 10-14; the canteen shades only y > 15.
- S6 right edge: the canteen sits outside S6's 21 mm frame. The edge now holds a camphor crown and a sunlit wall, and the whole facade is in sun (no diagonal shadow).
- Mark1 final S6: 150.4 s/frame (trees + canteen). Script synced to Mark1.
- Scores: S1 8.3, S2 8.0, S3 8.0, S4 8.0, S5 8.0, S6 8.5.

## R12M (2026-11-26)
- Canteen moved to CX0 6.5 / CY0 20.5 (window positions parameterised); far bays y>15 now sunlit (sunprobe).
- Real albedo lift: terrazzo 1.30, ceiling mineral coat 1.35, maintenance paint 1.25, sill top 1.2. Same sun 50 / exp -0.55.
- S3: north end wall opening x0.5-1.78 + veil cloth keyed f169 -> far end reads as a sunlit red doorway.
- S4 camera tilt v z 0.09/0.10 (M2): near-black 32.1% -> 27.9%, full window + mirrored slogan readable.
- Apron chips depth 0.08->0.17 (no visible change in S2; apron is in shade).
- Metrics 720/64 (G/R, <0.08): S1 0.95/3.7, S2 0.96/10.1, S3 0.13/40.8, S4 0.15/27.9, S5 0.11/31.5, S6 0.78/5.5
- Honest: S1 8.5, S2 8.3, S3 8.5, S4 8.5, S5 8.4, S6 8.5.

## R12N (2026-11-26 22:00-)
- Owner decisions: S2 keep framing, period pale green apron over dark base with real wear; S5 more real ceiling lift; 1440 finals all six on Mark1 (one at a time, ARI-11 first).
- New overlay 'R12N pale bean-green apron enamel over dark base' (x 1.6598, z 0-0.925, all right-wall segments): pale enamel (0.30-0.40,0.44-0.55,0.33-0.42) with holes to the dark-green base: chair-back band under sill, toe kicks, horizontal bag/mop scrapes at hip/knee, bench-worn zone at y=-2.7 (S2 view), chalky lifted rims, bump, black rubber kick smears. --no_pale_apron to disable.
- Lift: ceiling mineral coat 1.35->1.60, mineral paint maintenance 1.25->1.35; multiply now clamped (albedo <= 1).
- S5 f480 near-black 65.5% -> 53.8% (720/64, sRGB L<0.08); ceiling beams + fitting read.
- Regression S1/S3/S4: no change beyond apron.
- Mark1 finals: run_jobs12q.ps1 (checks ARI-11 queue + blender before each job), jobs_r12N.txt, tag r12N, started 22:19.
- 22:19-22:58 Mark1 finals (1440/1024, OptiX), runner aborted itself 3x when ARI-11 tests appeared (test13-15, 16-18, 19-20/21-22, 23):
  S1 401.3 s, S2 390.6 s, S3 444.7 s. S2 first final showed NO pale apron (OptiX skipped decal 0.2 mm off wall) ->
  R12N2: right-wall decals re-spaced 1 mm (chips 1.655, scuffs 1.656, damp 1.657, pale 1.658). S2 re-final 390.6 s: apron reads (pale green, scrapes, kicks).
- Mark1 build_r12.py = e18f6e96 (backups build_r12_r12L/_r12M/_r12N_backup.py). Stray copies in C:\Users\marko\ (CopyFromBox lands there) left in place.
- Owner 22:52: ARI-11 full render tonight -> no more Mark1 launches. Ready: jobs_r12N3.txt (S3 re-run for decal fix, S4, S5, S6):
  powershell -File run_jobs12q.ps1 -Tag r12N3 -JobsFile jobs_r12N3.txt -Quality --final   (self-aborts if ARI-11 pending or blender running)
- Sheets: previews/R12N_before_after_sheet.jpg, previews/R12N_finals_contact_sheet.jpg
