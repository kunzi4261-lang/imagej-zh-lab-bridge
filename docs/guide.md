# 使用手册

[返回首页](../README.md) · [从源码打包](build.md) · [来源与许可](provenance.md)

## 先试用随包示例

完整解压发行包，双击 `START.html`，选择“打开复核示例”。也可以用 Edge 或 Chrome 直接打开 `demo/review_studio.html`。无需启动服务器。示例是程序生成的几何图案，随机种子为 42，虚拟标尺为 1 µm/px。请勿把这个标尺套用到自己的图像。

如果拿到的是源码，先按下节安装，再运行 `python -m lab_bridge demo --output-dir demo`。源码命令生成的页面位于 `demo/review/review_studio.html`。可用 `--field-id DEMO-02 --seed 43` 生成另一张演示图，需另选输出目录。

## 安装

### 中文版 ImageJ

建议使用带桌面图形组件的 Java 11。先运行 `java -version`。Windows 用户双击解压目录中的 `Start-ImageJ.bat`，macOS 或 Linux 用户在解压目录执行 `sh start-imagej.sh`。启动器按顺序查找同目录的 `runtime/bin`、环境变量 `JAVA_HOME` 和系统 `PATH`。发行包没有附带 Java。

保留自己的旧安装和插件目录。用独立目录先完成一次测量，再按需迁移可信插件。Windows 启动器兼顾旧版 AWT 的中文显示，默认设为 GBK。如果旧宏或文本表指定了其他编码，可在 PowerShell 中先执行 `$env:IMAGEJ_ZH_ENCODING = 'UTF-8'` 再运行 `.\Start-ImageJ.bat`。该变量只作用于当前终端及其子进程。直接使用英语界面可执行以下命令。

```console
java "-Dimagej.english=true" -jar ij.jar
```

### Python 工具

建议为项目单建 Python 3.12 环境。下列命令假定当前目录为解压后的发行目录，且 `python --version` 返回 3.11 或 3.12。

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install .\lab_bridge-0.1.0-py3-none-any.whl
.\.venv\Scripts\python.exe -m lab_bridge --help
```

**macOS 或 Linux**

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install ./lab_bridge-0.1.0-py3-none-any.whl
python -m lab_bridge --help
```

如果是源码，将上面的 wheel 文件名替换为 `.`。下面统一用 `python` 表示所选环境中的解释器。Windows 未激活环境时，全程使用上面的 `.\.venv\Scripts\python.exe` 或其绝对路径。在激活的环境中，`lab-bridge` 和 `python -m lab_bridge` 都能调用命令行工具。

首次安装基础依赖需要软件源。要在离线机器安装，可在相同系统、处理器架构和 Python 版本的联网机器上，先将 wheel 和依赖放入单独的目录，再拷贝到离线机器。下列两行分别在联网和离线机器执行。

```console
python -m pip download --only-binary=:all: --dest wheelhouse ./lab_bridge-0.1.0-py3-none-any.whl
python -m pip install --no-index --find-links wheelhouse lab-bridge==0.1.0
```

## 测量和导出

**分析 → 设置测量项…** 用于选择面积、平均灰度、周长等列。画好选区后点击 **分析 → 测量**。不画选区时通常测量完整视野。若使用阈值限制、重定向图像或全局标尺，先核对相关设置。

**插件 → 导出到 lab_bridge…** 要求打开三个不同的图像窗口。每个窗口显示一个无符号 8 位或 16 位灰度平面，宽高完全一致。多通道图像可先使用 **图像 → 颜色 → 拆分通道**，堆栈需选取正确层面。以原始强度为准，避免把伪彩色截图、JPEG 或带标尺文字的合并图当作定量数据。

![确认三张图与输出父目录](media/imagej.png)

插件按标题尝试匹配通道。请逐一确认下拉框。相同尺寸的图仍可能错位，需要自行完成配准。选择一个已有的父目录，导出器只在三张图都写入成功后创建下列目录。已有同名目录时请另选父目录。

```text
lab_bridge_input/
├── panck.tif
├── cd8.tif
└── dapi.tif
```

导出保留完整当前像素平面，忽略 ROI、显示范围、LUT、叠加层、标题和空间标尺。若已对图像执行实际像素运算，导出的是运算后的值。嵌在像素中的文字仍会保留。插件只写文件，不执行外部程序。

## 将图像准备成复核页

以下命令都从输入路径的上级目录运行。`--output-dir` 需要新目录或空目录。视野编号使用无个人身份信息、非空且不含斜杠的唯一代号。路径中有空格时请加双引号。

### 方式一 · ImageJ 导出目录

没有可靠标尺时使用像素模式。这个例子通过 DAPI 分水岭建立候选点，不读取模型。

```console
python -m lab_bridge prepare --input-dir lab_bridge_input --field-id F01 --pixel-only-mode --fast-watershed --pack-html --output-dir review-F01
```

### 方式二 · 独立通道

可直接传入独立灰度 TIFF 或 PNG。以下 **0.50 仅作语法演示**，需替换为已核验的等方像素尺寸以及真实标尺来源代号。可用 `--he he.png` 添加事先配准、同宽高的明场图，明场图仅作显示参考。

```console
python -m lab_bridge prepare --panck ck.tif --cd8 cd8.tif --dapi nuclei.png --field-id F02 --pixel-size-um 0.50 --scale-source "CAL-02" --fast-watershed --pack-html --output-dir review-F02
```

### 方式三 · 多页 TIFF 或 OME-TIFF

读取首个 series。三个通道索引从 0 起，必须互不相同。以下顺序仅为示例，输入前核实元数据。若非单层 Z 轴或 T 轴存在，明确指定 `--z-index`、`--t-index`。普通多页 TIFF 上的 Q 或 I 轴只有在确实表示通道时才适用。

```console
python -m lab_bridge prepare --ome field.ome.tif --panck-index 0 --cd8-index 1 --dapi-index 2 --field-id F03 --pixel-only-mode --fast-watershed --pack-html --output-dir review-F03
```

部分压缩 TIFF 需要另装 `imagecodecs`。工具面向单个二维视野，生成网页时会在内存中展开各通道并嵌入数据。全切片或超大多维数据应先提取已配准的目标视野。横纵像素尺度不一致时请勿直接设成同一个物理数值。

### 可选的 cyto3 模式

如省略 `--fast-watershed`，程序要求已核验的本地 cyto3 权重及 Cellpose 3.1.1.1。建议使用独立 Python 3.12 环境。源码目录执行 `python -m pip install ".[cyto3]"`，发行目录执行 `python -m pip install "./lab_bridge-0.1.0-py3-none-any.whl[cyto3]"`。模型获取途径和文件校验值见[来源与许可](provenance.md)。程序拒绝缺失或摘要不匹配的权重，不会自动改用分水岭。

```console
python -m lab_bridge prepare --input-dir lab_bridge_input --field-id F04 --pixel-only-mode --weights weights/cyto3 --device cpu --pack-html --output-dir review-F04
```

`--device` 可设 `auto`、`cpu` 或 `cuda`，实际支持取决于 PyTorch 和硬件。`--diameter-px` 默认 20，影响实例分割。`--min-nest-area-px` 默认 24，按前景像素数筛选 PanCK 区域。这两个值都不会更改工作台的近界距离。

## 网页复核

![复核工作台的合成视野、同步放大镜和近界队列](media/review.png)

1. **准备**　打开输出目录中的 `review_studio.html`。检查通道、视野代号和标尺，填写复核者代号。可先用“添加候选点”补点，未检出轮廓时用“边界顶点”依次点出至少三个不同的顶点。初始多边形必须闭合且不能自交。
2. **修边界**　点“开始 1 · 修边界”时保存基线。拖动顶点、单击边线插入顶点，或选中后删除。准备阶段所做的修改已经包含在基线内。点“开始 2 · 判读点位”时锁定边界，并按修订后的轮廓重新计算队列。
3. **判读**　每个点都可查看合成图及三个独立通道。亮度、对比度、放大倍率和明场透明度只影响显示。使用键盘前先点一下画布。判读后自动定位到下一点。没有近界点时可直接结束。
4. **保存**　点“结束复核”，先单独下载 JSON，再按需要下载 CSV 和 HTML。若浏览器拦截批量下载，分别点三个按钮。到下载目录确认文件已经落盘。网页不自动保存，也不从审计 JSON 恢复进度。

| 操作 | 按键或控件 |
| --- | --- |
| 阳性、阴性、存疑 | `1`、`0`、`2` |
| 短暂单看 CD8 | 按住 `Space` 再松开 |
| 撤销本阶段上一步 | `Z` 或“撤销” |
| 暂停与恢复 | “暂停”或“继续”，页面切入后台也会暂停计时 |

## 输出文件

| 文件 | 内容与用途 |
| --- | --- |
| `kit_manifest.json`、`kit_meta.json` | 相对文件清单、尺度、候选数、阈值、分割方式等信息 |
| `channel_*.tif`、可选 `channel_he.png` | 三个强度平面和明场显示图 |
| `cell_instances.tif`、`epithelium_mask.png` | 实例标签及 PanCK 候选区域掩膜 |
| `cells.csv`、`cells_full.json.gz` | 易读表及完整精度的初始候选点 |
| `polygon.json`、`polygons_all_nests.json` | 主轮廓及全部保留的候选区域 |
| `review_studio.html` | 含图像、候选点和界面的本地复核页，使用 `--pack-html` 时生成 |
| 浏览器下载的 `*_audit.json` | 两个阶段的几何、判读、事件、计时、通道摘要及读数，供汇总使用 |
| 浏览器下载的 `*_audit.csv`、`*_audit.html` | 逐点表及带图的复核记录 |

已有视野包可以重新生成 HTML。优先读取 `cells_full.json.gz` 保留坐标精度，仅修改 CSV 不会覆盖该数据。重新打包不会恢复先前网页中的人工判读，输出文件同名时会替换，请另取文件名。

```console
python -m lab_bridge pack --kit review-F01 --output review-F01-copy.html
```

## 数据与计算口径

- PanCK 经强度归一化、平滑、Otsu 阈值、闭运算及连通区域筛选。各区域按前景面积排序。工作台初始使用面积最大的一个区域的外边界，内孔和其他区域不会共同形成复核边界。无有效轮廓时需人工描绘。
- 快速模式用 DAPI 生成分水岭种子并外扩估计实例。cyto3 模式将归一化后的 PanCK 与 CD8 逐像素取大值，再配合 DAPI 输入模型。两者产生的候选点不可视为同一套分割。
- CD8 初判采用实例内平均强度减去最近实例外 2–5 px 环带的无细胞背景中位数。没有局部背景时回退到全图无细胞背景中位数，全部被覆盖时回退为零。每个视野单独估计 Otsu 分界，常量分数保持阴性。
- 距离为候选质心到最近边界线段的无符号欧氏距离，两侧都计入。已核实标尺时使用 ≤ 20 µm，像素模式使用 ≤ 20 px。队列只含修订后达到阈值的点，队列外保留初判。基线和最终结果分别使用各自的边界。
- 工作台及动物汇总的分子是近界阳性数，分母是表内全部阳性数。存疑点单列，分母为零时比率未定义。`kit_meta.json` 的 `near_cd8_fraction` 则是近界阳性数除以近界候选总数，像素模式下这组物理近界统计为 `null`。

| 合成 DEMO-01 的初始统计 | 计算 | 结果 |
| --- | --- | --- |
| 全部阳性中有多少靠近边界 | 7 / 38 | 18.42% |
| 近界候选中有多少初判为阳性 | 7 / 23 | 30.43% |

这组数字对应随包的合成数据和快速分割。更换算法、版本、图像、尺度或手工修订轮廓会改变结果。

## 按动物汇总

把每个视野最终选定的 `*_audit.json` 放入专用目录。汇总会递归读取 JSON。复制[示例映射表](../examples/animal_group_map.csv)并替换所有示例行，保存为 UTF-8 CSV。

```csv
case_id,animal_id,group
F01,M01,A
F02,M01,A
F03,M02,B
```

`case_id` 必须匹配网页上填写的最终视野编号。也支持列名 `视野编号,动物编号,组别`。同一只动物可对应多个视野，只能属于一组。以下示例假定三个视野采用相同计量模式，且各自都已结束复核。

```console
python -m lab_bridge summarize --audits audits --map animal_group_map.csv --output-dir report
```

未完成、漏配、重复映射、重复视野、相同三通道摘要的重复归档、队列与读数不一致或混合计量模式都会报错。将输出指向新目录，已有报告的同名文件会被替换。使用模拟数据请加 `--simulated`。

`视野核算.csv` 可追溯每个视野的分子分母。`独立动物双口径.csv` 每只动物有两行。**细胞池化**先合并分子与分母再求比例，**视野等权**先计算每个分母非零的视野比例再取均值。两阶段可用视野集合不同时，可另看双阶段均有效的配对视野变化。变化的单位为百分点。

`动物复核总结单.html` 可独立打开。Markdown 版需和 `动物双口径对比.svg` 同目录。`动物间统计检验.csv` 列出以动物为独立单位的两两比较，包含并列与连续性校正的双侧 Mann–Whitney U 渐近检验和组间均值差的双侧精确标签置换。只有一个组时不进行组间比较。精确置换在大样本时可能很慢。多终点及多组结果未经多重校正，请根据研究设计另行判断可交换性、重复测量和多重性。

## 常见问题

| 现象 | 处理方法 |
| --- | --- |
| 测量显示 `Unrecognized command` | 保存工作并关掉旧版本，用本次解压目录的启动器打开示例。检查是否误用了旧 JAR 或在宏中写入中文命令。正确写法是 `run("Measure");`。 |
| 菜单乱码或显示方框 | 优先用随包启动器和 Java 11，确认系统安装了简体中文字体。Windows 可检查 `IMAGEJ_ZH_ENCODING` 是否被设置成其他值。 |
| 菜单中没有导出命令 | 确认运行本项目的 `ij.jar`。直接用上游更新器更新可能替换定制 JAR。 |
| 找不到模块或命令 | 在安装 wheel 的同一环境运行 `python -m pip show lab-bridge` 和 `python -m lab_bridge --help`。核对当前目录和虚拟环境。 |
| 工作台无法载入 | 先将 ZIP 完整解压，再用支持 `DecompressionStream` 的浏览器直接打开 HTML。避免使用聊天软件预览。若提示像素校验失败，重新打包原视野。 |
| “开始”不可点 | 检查是否已载入三个通道、是否至少有一个候选点，边界至少三个不同顶点且不自交。视野编号不能留空或含路径。 |
| 汇总报缺归档 | 核对最终编号而非下载文件名。只保留每个视野的一次最终 JSON，并让映射表与存档逐一对应。 |

工作台 HTML 含可还原的图像，审计数据也可能敏感。请限制访问，勿将真实数据放入公开仓库、工单或截图。没有任何自动分割结果可替代研究者对原始图像和实验设计的核验。
