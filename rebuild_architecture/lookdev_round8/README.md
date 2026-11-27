# lookdev_round8 — D8 可数光片与可读旧痕

不删除旧轮次。从 D3 装入，保留 D7l 的闭合构图与日光框架。不渲序列，不碰 Mark1/Chrome/河流/ARI-9。

## 当前候选

- 场景：`scene/ARI8_shafts_d8p.blend`（生产设置已恢复后打包）
- 脚本：`build_shafts.py` 与冻结副本 `build_shafts_d8p_source.py`
- 主静帧：`previews/d8p_1440x1080_512spp.png`
- 对照：`previews/d7l_vs_d8p_review.jpg`
- 原比例裁切：`previews/d8p_crop_*_native.png`

## 技术要点

- 体积：低频尘埃 + 远端/高处衰减， Principled Volume 的 Density Attribute 必须清空，否则网格没有 density 场时密度恒为 0。
- 日光：高度 33°、方位 28°，镜头-日光夹角约 61°；天空不进体积，仅太阳 light link，单次散射。
- 旧痕：局部几何剥落 + 贴图（招贴纸印、水渍、手渍、窗台污渍、玻璃指纹、地面边灰），不整体压灰。

自审见 `docs/03_D8p实际读图与差距.md`。未经终审，不称电影级。
