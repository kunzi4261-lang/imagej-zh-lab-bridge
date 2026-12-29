# lab_bridge · 三通道离线复核

将已配准的 PanCK、CD8、DAPI 灰度图转换为可在本地浏览器打开的复核工作台。兼容 ImageJ 中文版的“插件 → 导出到 lab_bridge”。可单独使用 Python 包。

安装 Python 3.11 或 3.12，在仓库根目录执行 `python -m pip install .`，或安装发布包内的 wheel。运行以下命令可生成合成示例，无需模型。

```console
python -m lab_bridge demo --output-dir my-demo
```

打开 `my-demo/review/review_studio.html`。核对边界，点击“开始 1 · 修边界”，修订后进入“开始 2 · 判读点位”。按 1、0、2 分别判为阳性、阴性、存疑。按住空格查看 CD8，Z 撤销。完成后导出 JSON，刷新或关闭页面会丢失未导出的结果。

```console
python -m lab_bridge prepare --input-dir lab_bridge_input --field-id F01 --pixel-only-mode --fast-watershed --pack-html --output-dir review
python -m lab_bridge pack --kit review --output review-copy.html
python -m lab_bridge summarize --audits audits --map animal_group_map.csv --output-dir report
```

输入目录使用 `panck.tif`、`cd8.tif` 和 `dapi.tif`。也可指定三个独立文件或 OME-TIFF 索引，详见 `python -m lab_bridge prepare --help`。没有物理标尺时只用像素。若已核实等方像素尺寸，改传 `--pixel-size-um` 与 `--scale-source`。未指定 `--fast-watershed` 时需另装 cyto3 扩展并用 `--weights` 提供经校验的本地模型。图像和工作台均可能含敏感信息，请仅分享合成示例。

映射表的列为 `case_id,animal_id,group`，每个视野一行。只汇总已结束的复核。像素与物理模式分别运行。自动轮廓和细胞初判仅用于辅助研究复核。
