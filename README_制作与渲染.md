# ARI-8｜《距离高考还有0天》制作资产

**当前选用：`scene/ARI8_school_FINAL_r5.blend`。FINAL仅表示锁定最终渲染规格，不代表视觉已终审。**
最终审看样帧为`previews/r5_*.png`及`r5_boundary_*.png`，四宫格`previews/ARI8_r5_contact_sheet.jpg`。

## 范围与保护
只在本独立目录制作。没有调用Mark1，没有启动／排队全片，没有改河流或NVIDIA，没有删文件。Mark1仍必须让河流横版先完成；后续先由主代理安排单帧性能／显存测试，再由用户确认的执行流程开始全片。本目录不含自动全片启动器。

## 资产与命令
- `docs/分镜与声音设计.md`：逐秒25行分镜、导演意图、声音设计和否决项。
- `make_assets.py`：Pillow+fontTools生成真实中文横幅；字体本地复制在assets内，逐字cmap检查。
- `build_school.py`：可执行Blender 4.5 Python建景和600帧第一人称运镜；默认只存工程，`--preview`只渲一张限定样帧。
- `scene/ARI8_school_FINAL.blend`：打包纹理的最终规格工程；如迭代将新增`_r2`等，不删除旧版。最终选用哪个版本见`docs/验证记录.md`。
- `render_keyframes.py`：最多4张预览，单独覆盖内存中的预览参数，不保存到最终工程。
- `validate_scene.py`：最终参数、转折可见性、摄像机、贴图打包和白光断言。

box示例（不触碰用户机器）：
```sh
BLENDER=/workspace/tools/blender-4.5.10-linux-x64/blender
ROOT=/workspace/films/ARI-8_millennium_school_20261125
# 已生成中文资产，重建前自行确认是否需要新素材版本
$BLENDER -b -t 8 --python "$ROOT/build_school.py"
# 只验收最终工程，不渲染
$BLENDER -b "$ROOT/scene/ARI8_school_FINAL_r5.blend" --python "$ROOT/validate_scene.py"
# 样帧：此命令最多四帧，禁止用于全片
$BLENDER -b "$ROOT/scene/ARI8_school_FINAL_r5.blend" -t 8 --python "$ROOT/render_keyframes.py" -- --frames 1 169 432 576 --tag review_new
```

## 最终质量锁定（不是预览参数）
1440×1080／4:3／24fps／1–600帧／25秒；Cycles 1024 samples，adaptive threshold0.003、min256；OIDN Accurate，denoising albedo/normal默认辅助；12总反弹／4漫反射／6光泽／12透射／16透明／2体积。AgX Medium High Contrast；16bit RGB PNG序列，禁止直接渲有损视频。约0.35帧快门运动模糊；169帧骤变需最终测试是否存在快门时间跨界污染，必要时只对168–169帧关闭快门模糊，不能把1帧骤变做成长渐变。场景材质和光源不靠红灯调色。玻璃对阴影射线采用近似透明的薄窗策略，避免Cycles默认不计算折射焦散时直射日光被窗玻璃错误阻断；可见射线仍有玻璃Fresnel/折射，这不是完整焦散模拟。

工程保存为CPU可移植状态，不假设box拥有NVIDIA。后续Mark1测试时在偏好设置中选择Cycles OptiX并验证RTX5060实际启用，再把工程运行时device设为GPU。8GB显存能否容纳、1024采样每帧耗时、整片总耗时**未知**，本次box预览不作为Mark1性能预估。不允许为了赶工减分辨率、采样、反弹或删效果。

预览：720×540／64spp／min16／threshold.035／无motion blur／8bit；只验证构图、中文可读和初步明暗，**不是最终质感**，禁止与最终参数混淆。

## 后续闸门
1. 审看已出样帧，尤其红布过滤是不是可信、文字是否完整和校园是否真实；未过先修，不启动全片。
2. 在不占用Mark1的前提下，可由主代理做低成本运镜预演，核查窗柱遮挡、布摆穿模和帧169切换；目前未制作整片预演。
3. 河流横版完成、显式安排后，Mark1 3个关键帧原分辨率高采样测试；核查显存／噪点／准确色彩及真实耗时，再定全片窗口。
4. 经确认后才渲600张最终帧。检查黑帧、缺帧、坏帧和文字；声音需要真实拟音／有许可证素材，本目录目前是设计而非完成音轨。
5. 合成25秒视频与分轨。H.264 High yuv420p BT.709 faststart，24fps；母版ProRes422HQ或更高。闭合GOP24，不用编码滤镜掩盖渲染问题。输出完成后全片解码、逐帧抽查、音画同步和真实播放审看。

## 已知制作限制（必须继续改）
这是程序化首版场景，建筑细节、树形、红布形变为美术blockout到lookdev阶段，不应称为电影成片。布料使用拓扑网格+形状键解析波动，非高精度布料解算；优点是帧间可重复，代价是近看动力学需要审修。初段采用声场暗示人群，无人物模型。最终音轨未生成。
