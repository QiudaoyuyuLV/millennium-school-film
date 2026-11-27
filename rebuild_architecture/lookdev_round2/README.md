# ARI-8｜第二轮精修

范围：在a6真实建筑骨架上做局部使用痕迹、整段红布采光包络和窗边揭示；只出独立关键帧，不渲序列。

## 源文件
- `make_details.py`：实际中文门牌／课程表／布面，以及定位使用的透明手渍、积灰、锈、胶痕、鞋擦痕。字体已附本地副本及许可。
- `refine_school.py`：载入上一级a6工程后，生成精修场景。`--version`必须用新编号，已有文件拒绝覆盖。默认只保存，`--sample`才渲一帧；`--diagnostic`只用于光照／构图排错。
- `render_view.py`：从保存的高规格工程只渲指定的一张日光／红变／窗边揭示。所有样帧覆盖只在内存，绝不保存回生产工程。
- `validate_round2.py`：最终参数、贴图打包、帧168/169、光源与曝光不变、日红同机位检查，不是艺术认证。
- `refine_school_b1_source.py`、`refine_school_b2_source.py`与日志保留追溯。

完整重建输入为`../scene/ARI8_architecture_a6.blend`，不是在新工程上反复执行叠加；交付的精修blend已打包图像，可独立打开。

## 质量隔离与真实范围

保存工程：1440×1080／4:3／24fps／1–600／25秒；Cycles1024、min256、adaptive0.003、OIDN Accurate、16bit PNG。总反弹12、漫反射4、光泽6、透射12、透明24；CPU为可移植保存状态。

高质量审看帧：1440×1080／256spp／min64／threshold0.01／无运动模糊／8bit PNG。诊断帧800×600／96spp。前者仍是lookdev，不冒充1024最终片帧，后者不作正式交付主图。

本轮未做600帧运镜、布料动力学／穿模验收、168/169带快门原规格测试、声音或视频合成。两台相机都在第一人称眼高，只有静态构图，不能宣称25秒已完成。

无Mark1操作，无Chrome，无河流／NVIDIA改动，无文件删除，无全片启动或排队。最终Mark1 OptiX显存与单帧耗时均未知。

## 本地复现（单帧，命令不会提交序列）

Blender实测版本：4.5.10，box路径`/workspace/tools/blender-4.5.10-linux-x64/blender`。在此目录下：

```bash
# 从旧输入完整重建；必须给尚不存在的新编号，示例 b4，默认不渲染。
/workspace/tools/blender-4.5.10-linux-x64/blender -b ../scene/ARI8_architecture_a6.blend -P refine_school.py -- --version b4
# 从已交付b3只渲一张；tag须使用新名字，避免覆盖已有图像。
/workspace/tools/blender-4.5.10-linux-x64/blender -b scene/ARI8_round2_b3.blend -t 8 -P render_view.py -- --phase reveal --tag inspect_next
```

`--phase day`和`--phase red`会选完全相同的WALK相机；`reveal`为另一静态眼高构图。以上是说明，不代表已执行b4或inspect_next。

`make_comparisons.py`只以Pillow缩放拼接真实渲染，不补画、不调色，不覆盖原图。

## 后续测试边界

只有得到空闲设备许可后才做Mark1单帧OptiX测试。必须先核查驱动、OptiX枚举、8GB显存峰值、相同生产规格下的完成时间，不能从box CPU样帧或显卡型号推算600帧耗时。保存工程使用CPU只是可移植状态，并不表示已经在Mark1验证。全片启动、排队以及改动既有河流任务均不在本轮范围。
