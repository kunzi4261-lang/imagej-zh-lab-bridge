# ImageJ 中文版 + lab_bridge

**在 ImageJ 里测量、导出三个通道，在本地浏览器里逐点复核。** 这是基于 ImageJ 1.54u9 的社区中文版本。两部分可分开使用，之间只交换 TIFF 文件。

A partial Simplified Chinese interface for ImageJ 1.x and a local review workflow for registered PanCK, CD8 and DAPI images. Try the synthetic example offline, with no Python installation or model weights.

**[下载 v0.1.0 整合包（ZIP）](https://github.com/kunzi4261-lang/imagej-zh-lab-bridge/releases/download/v0.1.0/imagej-zh-lab-bridge-0.1.0.zip)** · [所有版本和独立组件](https://github.com/kunzi4261-lang/imagej-zh-lab-bridge/releases)

[使用手册](docs/guide.md) · [构建与测试](docs/build.md) · [来源与许可](docs/provenance.md) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

![ImageJ 实际截图，左侧为中文插件菜单，右侧为 PanCK、CD8 和 DAPI 导出对话框](docs/media/imagej.png)

## 先选你要做的事

拿到 `imagej-zh-lab-bridge-0.1.0.zip` 后先完整解压，双击 **`START.html`**。如果下载的是含 `pyproject.toml` 的源码，按下方[从源码运行](#从源码运行)操作。

| 目的 | 第一步 | 需要安装 |
| --- | --- | --- |
| 试用离线复核 | 打开 `demo/review_studio.html`，填复核代号 | 新版 Edge 或 Chrome |
| 看汇总结果 | 打开 `demo/summary.html`，对照[示例映射表](examples/animal_group_map.csv) | 浏览器 |
| 用中文版测量 | Windows 双击 `Start-ImageJ.bat`，macOS 或 Linux 运行 `sh start-imagej.sh` | 建议 Java 11 和中文字体 |
| 处理自己的图像 | 安装随包的 wheel，执行 `prepare` | 建议 Python 3.12，基础流程无需模型 |

发行包不捆绑 Java、Python、浏览器或模型。生成工作台需要 Python 和相应依赖，打开生成后的单文件 HTML 可离线完成复核。

## 在 ImageJ 测量

1. 打开一张图，按需画出选区。在 **分析 → 设置测量项…** 勾选面积、平均灰度等项目。
2. 点击 **分析 → 测量**，或在 Windows 按 `Ctrl+M`。结果显示在 `Results` 表。若要使用物理单位，先在 **分析 → 设置比例尺…** 核实标尺。
3. 用发行包的 `demo/lab_bridge_input/dapi.tif` 自检。未设比例尺、没有选区且未限制阈值时，完整视野为 544 × 320，面积应为 **174080 平方像素**。

![中文测量菜单、合成 DAPI 图以及实际 Results 表，面积 174080、平均灰度 3495.614](docs/media/measurement.png)

常用菜单、工具提示和部分对话框已汉化。结果列、未覆盖的命令和第三方插件可能仍为英文。宏继续写 `run("Measure");`。若点击测量出现 `Unrecognized command`，可按[排查步骤](docs/guide.md#常见问题)核对启动文件。

## 从三个通道到复核页

在 ImageJ 打开同一视野已配准的三张灰度图，选择 **插件 → 导出到 lab_bridge…**。确认 PanCK、CD8、DAPI 与图像的对应关系，选择父目录。导出器会新建 `lab_bridge_input`，写入全幅、无符号 8 位或 16 位的 `panck.tif`、`cd8.tif` 和 `dapi.tif`。它不传递 ROI 或标尺。

在解压目录的独立 Python 环境安装一次。首次安装通常需要联网获取依赖。

```console
python -m pip install ./lab_bridge-0.1.0-py3-none-any.whl
```

再到导出时选定的父目录执行下列命令。把 `F01` 换成不含身份信息的视野代号。

```console
python -m lab_bridge prepare --input-dir lab_bridge_input --field-id F01 --pixel-only-mode --fast-watershed --pack-html --output-dir review
```

打开 `review/review_studio.html`。示例命令用 **20 px** 生成近界队列。仅在已核实等方像素尺寸时，才用 `--pixel-size-um` 和 `--scale-source` 替换 `--pixel-only-mode`，此时队列半径为 **20 µm**。两种模式分别汇总。

### 看一遍完整操作

![九步离线复核动图，展示调整边界、查看 CD8、逐点判断并导出审计文件](docs/media/review.gif)

[查看工作台静态截图](docs/media/review.png) · [查看动图原件](docs/media/review.gif)

- 点击 **开始 1 · 修边界**，拖动、增加或删除顶点。进入 **开始 2 · 判读点位** 后边界锁定。
- 按住 `Space` 单看 CD8。按 `1` 判为阳性、`0` 判为阴性、`2` 标记存疑，按 `Z` 撤销。
- 点完队列后点击 **结束复核**，**先下载 JSON**。CSV 适合检查逐点数据，HTML 审计单可打印。页面不自动保存。

### 从视野汇总到动物

源码和发行包都带有四份由浏览器导出的合成复核记录，可直接运行以下命令。

```console
python -m lab_bridge summarize --audits examples/simulated --map examples/animal_group_map.csv --simulated --output-dir report
```

打开 `report/动物复核总结单.html`。映射表把四个视野对应到三只模拟动物，其中一只包含两个视野。报告分别展示合并细胞计数和各视野等权的结果。`--simulated` 会在报告中标注模拟操作。

![使用四个合成视野生成的模拟汇总报告，展示细胞池化和视野等权两种口径](docs/media/summary.png)

**读数说明**　工作台显示近界阳性数占全部阳性数的比例。演示图初始为 7 / 38，约 18.42%。准备阶段的 `near_cd8_fraction` 使用近界全部候选点作分母，同一张图为 7 / 23，约 30.43%。详见[数据与计算口径](docs/guide.md#数据与计算口径)。

## 从源码运行

在源码根目录、已激活的 Python 3.11 或 3.12 独立环境执行。仅运行 Python 工具时不需要 JDK。

```console
python -m pip install .
python -m lab_bridge demo --output-dir demo
```

双击 `demo/review/review_studio.html`。如果要编译中文版或生成整套发行包，准备 JDK 11 后执行以下命令。

```console
python -m pip install ".[dev]"
python scripts/build.py --test
```

`dist/` 中会生成 `ij.jar`、wheel、整合 ZIP 和 `SHA256SUMS`。只编译 Java 可执行 `python scripts/build.py --target imagej --test`。详见[Windows PowerShell、浏览器验证和动图重建](docs/build.md)。

## 使用边界

- 本项目适用于已配准的二维图像。相同宽高无法证明通道已对齐。默认仅复核最大 PanCK 候选区域的外轮廓附近，队列外的点保留自动初判。
- 合成图与模拟操作用于演示软件功能。真实研究需要自行核验配准、标尺、阈值、分割质量、抽样及统计假设。工具未经临床诊断验证。
- 工作台 HTML 内含通道像素，审计单可能包含图像预览、代号和操作时间。请在获准的存储位置使用，提交问题时只附合成示例。ImageJ 自身的在线示例、更新及第三方插件可能访问网络。

## 许可

项目新增的汉化、导出插件、`lab_bridge`、打包脚本和文档采用 [MIT](LICENSE)。ImageJ 保留[原公有领域声明](imagej/LICENSE.txt)和[第三方声明](imagej/THIRD_PARTY_NOTICES.txt)。本项目是独立社区构建，与 NIH 或 ImageJ 上游没有官方隶属关系。第三方依赖和可选模型各自遵循原有条款。
