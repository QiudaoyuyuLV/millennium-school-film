# Mark1 任务脚本

这些文件是从盒子上的 `/workspace/mark1_stage/` 以及 `lookdev_round11/PROGRESS.md` 整理进来的，方便在仓库里查阅。不要用它们去打断正在进行的渲染。

- `run_jobs12q.ps1`：逐条执行任务；若 ARI-11 队列未完成或已有 blender 在跑，就退出，不杀进程。
- `jobs_r12N.txt`：R12N 六个镜头（S1–S6）的终版任务表，原文复制。
- `jobs_r12N3.txt`：按进度记录整理的待跑表（S3 因贴花修正需要重渲，加上 S4、S5、S6）。原件在 Mark1 上，本文件根据 `jobs_r12N.txt` 的同一组参数重建，便于备份。

用法（在 `C:\Users\marko\render\ARI8\r11\`）：

```powershell
powershell -File run_jobs12q.ps1 -Tag r12N3 -JobsFile jobs_r12N3.txt -Quality --final
```
