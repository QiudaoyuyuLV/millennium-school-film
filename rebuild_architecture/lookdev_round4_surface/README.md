# ARI-8 D3｜仅日景表面与摄影光线重做

输入：保留的C4。只在此独立目录生成，不改旧资产。本轮不做红版、视频或声音。

## 实际研究与迭代

已Read C4原图与两个真实校园摄影参考，五项原因记录在`docs/01_读图诊断与修改靶点.md`。D1实渲后认为刷补太弱；D2提高明确位置的补漆/擦碰对比并重分地面磨亮带；D3加入另一个经过实际打开查看的授权漆墙PBR，不再只用恒色覆盖原材质。诊断图均留存，不能当原尺寸交付。

新PBR：Poly Haven / Painted Plaster Wall / Amal Kumar / CC0 / 官方宽度2m。采用原始Diffuse、Rough、Displacement，文件MD5与官方元数据校验并记录SHA256。法线也下载保存，但D3使用世界坐标高度微表面，避免盒投影切线法线方向错误。官网已获取元数据未明确采集方式，所以不声称照片扫描。来源在`assets/PolyHaven_SOURCES.json`，许可https://polyhaven.com/license。

表面方法：PBR提供不完美漆面形貌，米制维护图提供历史原因。不是把一张脏图直接盖满校园。维护图有左教室窗下刷补、不同年限墙裙涂层、柱边接触脱漆和门口拖擦；窗台是真实局部切缺而非贴一个黑斑；窗底接缝有窄带积灰。没有随机散落道具或让整栋墙发霉。

## 摄影设计

单一太阳方向归一化(0.82,-0.42,0.39)，高度约23度，自庭院开敞端低斜入射。让窗影在左墙/墙裙上读得出，近处直射，中远区由真实侧翼楼遮挡。暖太阳和Nishita冷天空分别计算，非全局橙青LUT。天空没有被替换成背景图；无雾、辉光或景深遮丑。

为严格比较表面，本轮主相机位置、焦段、传感器、DOF与C4完全相同，验证器逐项核对。光照、反射、材质和曝光有意重做，不能把此对照当纯单变量材质测试。锁机位不代表原广角构图问题已经解决。

## 源码

- `make_surface_maps.py`、`make_surface_maps_d2.py`：物理坐标维护/接触图。D3使用assets_d2，D1旧图assets保留。
- `build_surface.py`／`build_surface_d3_source.py`：从上级C4重建D3。输入必须是C4，不能在D3上反复叠加；已有输出拒绝覆盖。
- `build_surface_d1_source.py`、`build_surface_d2_source.py`：留存阶段源。
- `render_surface.py`：只允许一次一张，不调用render animation，不保存审看覆盖设置。
- `validate_surface.py`：锁机位／生产设置／图像打包检查，不是艺术认证。
- `make_review.py`：原帧缩放拼接和原像素裁切，不补画不调色。

## 严格质量隔离

工程保存：1440×1080、4:3、24fps、1–600、Cycles1024/min256/0.003、16bit PNG、MB0.35，其他反弹／OIDN Accurate继承C4。CPU状态只是便携保存，Mark1未测。

本轮大图审看：1440×1080、256采样上限/min128/0.006、8bit、关闭MB，仅内存覆盖。诊断：800×600、128/min32/0.02。没有把更高采样当美术改善依据。box单个渲染限制2线程，日志峰值约1.4GB，未操作并行ARI-9或其他任务。

## 复现单帧示例（说明，不代表已追加执行）

```bash
/workspace/tools/blender-4.5.10-linux-x64/blender -b scene/ARI8_surface_d3.blend -t 2 -P render_surface.py -- --tag inspect_next
```

tag须新命名，已有原图拒绝覆盖。完整重建需保留本目录及上级C4文件结构，先准备assets_d2与已附PBR，再在C4工程运行新编号的build源。打包blend可独立打开，不需要外部图片路径。

## 范围边界

这是单日景lookdev，不是电影级终审，也不是600帧动画。红态光照未重新验证，不能因为工程保留600帧就启动全片。未调用Mark1、Chrome、河流、NVIDIA或ARI-9，未删除任何文件。后续需摄影构图、连续运镜、动态／快门骤变／红态重验及设备测试，均未在本轮执行。
