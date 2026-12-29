# 来源与许可范围

[返回首页](../README.md) · [构建与测试](build.md)

## 代码组成

| 内容 | 来源与说明 |
| --- | --- |
| `imagej/` 中的原始运行代码与资源 | [ImageJ 上游](https://github.com/imagej/ImageJ)，版本 1.54u，构建号 9。保留[上游声明](../imagej/LICENSE.txt)及原有作者注释 |
| 中文界面 | 在本项目已有汉化版本基础上整理，核心词表在 `imagej/ij/Chinese.java`。新增或修改部分按 [MIT](../LICENSE) 分发 |
| 三通道导出器 | 本项目新增的 `ij.plugin.LabBridgeExporter`、菜单注册和回归测试，按 MIT 分发 |
| Python 工具和网页模板 | 由组内 `lab_bridge` 工具整理为独立 Python 包，新增 CLI、示例和测试。项目部分采用 MIT |
| 开发脚本、说明和模拟数据 | 本项目生成，按 MIT 分发。界面截图保留所展示软件的原有权利说明 |

依据本地原始 `ImageJ-main.zip` 的 Git 归档注释，基线标识为 [a376e43fad41a7337f7f01433c9673ed376b40e6](https://github.com/imagej/ImageJ/tree/a376e43fad41a7337f7f01433c9673ed376b40e6)。本地归档 SHA-256 为 `45b3fd7f61414c201491c414b5e6cece9246fe5bae7024860191279bd9fa6809`。这标识了使用的归档文件。若上游重新生成 ZIP，压缩文件摘要可能改变。

Git 初始提交保留运行所需的上游源码、菜单属性、宏、图像资源和两份 MacAdapter 类及其 `.source` 文件。后续提交包含汉化与桥接改动，便于对比。上游的完整项目、测试和原始构建系统可查阅上游仓库。本构建保留两个 MacAdapter 预编译类以支持其特定平台接口。

## 分发边界

根目录 MIT 文本中的权利人署名为 `ImageJ ZH Lab Bridge contributors`。该文件覆盖本项目有权授予许可的内容。ImageJ 上游的公有领域声明和其他作者声明继续保留。`BrowserLauncher.java` 与 `GifWriter.java` 的相关声明另见[第三方声明](../imagej/THIRD_PARTY_NOTICES.txt)。可执行 JAR 的 `META-INF/` 包含上述三份文本。Python wheel 包含本项目许可。

Python、Java、浏览器、NumPy、SciPy、OpenCV、Pillow、tifffile、Cellpose、PyTorch、Node 工具链等由用户分别安装，遵循各自许可。发行包不捆绑这些运行环境、第三方依赖安装包或模型权重。项目没有包含原实验数据、个人复核记录或实验室的本地配置。

## 可选模型

原工具记录的 [cyto3 模型来源](https://huggingface.co/spaces/mouseland/cellpose/blob/fa1fd8e64983dc579a76a706b2b974ffb85fdca6/cyto3) 对应本地验证使用的文件。获取前请核对来源、权重使用条件及本单位的数据处理要求。`lab_bridge` 仅接受本地文件，载入前比对以下 SHA-256。

```text
2dc3087a8abd7da46d1ab0ddd5824639933cc3ff63b382af3fa1939a392db93c
```

开发和基础测试都能用 `--fast-watershed` 运行，无需模型。该分支与 cyto3 采用不同的分割方法，结果不应互相替代。

## 演示与截图

`lab_bridge/demo.py` 用确定性几何图案生成强度平面。`examples/simulated/` 下的 JSON 来自浏览器自动化对四个合成视野的操作，复核者字段为“自动化模拟复核”。`SIM-01` 至 `SIM-03`、组别、操作用时、结果和报告都只用于软件验证。原生截图取自运行中的 ImageJ 窗口。网页截图与动图使用同一套工作台，动图压缩了重复判读过程并加上步骤说明。复现方法见[构建说明](build.md#浏览器与动图)。
