# 从源码打包与验证

[返回首页](../README.md) · [使用手册](guide.md) · [贡献指南](../CONTRIBUTING.md)

## 环境

| 任务 | 要求 |
| --- | --- |
| 编译 ImageJ | Python 3.11+ 驱动构建，JDK 11 提供 `javac` 和 `java`。只编译 Java 无需安装 Python 科学计算库 |
| 生成 Python wheel | Python 3.11+、setuptools 77+、wheel。单独运行 `--target bridge` 无需 Java |
| 生成整合 ZIP | 上述两项、`pyproject.toml` 基础依赖及开发依赖 Markdown，打包时生成合成演示和网页手册 |
| 菜单测试 | 图形桌面或 Linux Xvfb |
| 浏览器验证与动图 | 可选 Node.js 24、npm、Playwright、Sharp 和本地 Chromium、Chrome 或 Edge；截图需要中文字体 |

在仓库根目录操作。建议 JDK 11、Python 3.12 和专用虚拟环境。`JAVA_HOME` 设置后优先于 `PATH`。核心 Java 源码用 `--release 8` 编译，构建命令需要带这个参数的 JDK。随包的两个 MacAdapter 占用不同 Java 接口，见[来源说明](provenance.md)。

## Windows PowerShell

```powershell
java -version
javac -version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install ".[dev]"
.\scripts\build.ps1 -Python .\.venv\Scripts\python.exe -Test
```

`-Target imagej` 只打 JAR，`-Target bridge` 只打 wheel。若执行策略限制脚本，直接执行 `.\.venv\Scripts\python.exe scripts/build.py --test`，无需更改系统策略。

## macOS 或 Linux

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install ".[dev]"
python scripts/build.py --test
```

## 构建目标

```console
python scripts/build.py --target imagej --test
python scripts/build.py --target bridge --test
python scripts/build.py --test
```

第三条命令会构建、验证并输出一整套产物，无需先执行前两条。在 `dist/` 下检查以下文件。

| 文件 | 用途 |
| --- | --- |
| `ij.jar` | 可执行的中文版 ImageJ 和导出插件 |
| `lab_bridge-0.1.0-py3-none-any.whl` | 含单文件工作台模板的 Python 安装包 |
| `imagej-zh-lab-bridge-0.1.0.zip` | 启动器、JAR、wheel、离线入口、示例图、模拟复核数据、汇总报告、手册与许可 |
| `SHA256SUMS` | 上述三件产物的 SHA-256 摘要 |

构建先写入独立临时目录，通过所选检查后替换相应产物。单目标构建只更新该组件，跨组件发布前请重新做一次完整构建。不同工具链或依赖版本可能产生不同的字节内容。相同版本、相同源文件下，JAR 和整合 ZIP 按路径排序、固定时间戳，wheel 使用固定的 `SOURCE_DATE_EPOCH`。历史版本文件不会被自动清理，发布时以当前校验清单为准。

## 验证成品

```console
python -m unittest discover -s tests
python scripts/verify.py
python scripts/verify.py --gui
```

- `--test` 已执行对应目标的基础测试。整合验证核对三项摘要、压缩包目录、文档链接、许可证、示例报告和文件一致性。
- Java 测试生成包含 8 位及 16 位数据的三通道夹具，校验导出不截取 ROI、不带源信息、重复导出不覆盖。Python 随后逐像素核对并运行 `prepare`。
- 安装测试使用 `pip --no-index --no-deps --target` 把实际 wheel 放入临时目录，离开源码目录后重新生成示例、复核页和报告。环境需预装基础依赖。
- `--gui` 运行短暂的独立 AWT 窗口。检查六个菜单命令和一个 10 × 12 白色选区的面积、平均灰度，并在中英文界面分别运行 `Set Measurements...` 和 `Measure` 宏。即使传入 `-batch`，这些宏也需要图形环境。请勿强制指定 `-Djava.awt.headless=true`。Linux 无桌面时运行 `xvfb-run -a python scripts/verify.py --gui`。

在有 Git 元数据的工作副本中，还可执行以下检查。`check_repo.py` 根据 Git 已跟踪文件检查本地链接、二进制文件例外和模拟样本标记。提交前仍需人工检查暂存差异。

```console
ruff check lab_bridge scripts tests
ruff format --check lab_bridge scripts tests
python scripts/check_repo.py
git diff --cached --check
```

## 浏览器与动图

先在激活的 Python 环境中准备开发依赖。已有可用的 Edge 或 Chrome 时可省略第二行。若浏览器位于非标准目录，设环境变量 `CHROME_PATH` 为浏览器可执行文件的完整路径。

```console
npm ci --ignore-scripts
npx playwright install chromium
npm run format:check
python scripts/verify.py --browser
npm run showcase
```

`--browser` 从离线入口实际打开两个示例，检查手册跳转和宽、窄屏布局，再对发行包预载页面和 Java 导出生成的像素模式页面分别做离线复核。它检查图层摘要、队列、暂停、撤销、键盘判读、三种真实下载和汇总，并检查是否产生 HTTP 请求或脚本异常。可和 `--gui` 一起使用。

`npm run showcase` 用种子 42–45 生成四个独立视野，在离线浏览器里执行模拟复核，重建 `docs/media/review.png`、`review.gif` 和 `summary.png`。原始截图和临时记录写入 `out/showcase-*/`。脚本默认调用 `python`，可通过 `PYTHON` 环境变量选择其他解释器。常规构建不会改动截图。若明确要同步替换四份模拟 JSON，可运行 `npm run showcase -- --refresh-examples` 并检查差异。复核耗时取决于机器。

原生界面图是从 Windows 桌面实际打开的窗口截取后并排整理的。需要重拍时，在源码根目录执行以下命令。示例使用独立的工作目录，重新运行时另选空目录。

```console
python -m lab_bridge demo --output-dir out/desktop
javac -encoding UTF-8 --release 8 -cp dist/ij.jar -d out/desktop tests/java/DesktopDemo.java
cd out/desktop
```

Windows 使用 `java "-Duser.home=." "-Dfile.encoding=GBK" "-Duser.language=zh" "-Duser.country=CN" -cp "../../dist/ij.jar;." DesktopDemo`。其他系统的 classpath 分隔符为 `:`。只截取菜单、对话框、合成视野和结果窗口。避免采集桌面、个人路径与其他应用。

## 持续集成与发版

`.github/workflows/ci.yml` 在 push、pull request 或手工触发后执行 Windows 与 Linux 两组检查。Linux 额外使用 Xvfb 和 Playwright。工作流仅申请仓库内容读权限，非拉取请求运行可保存已验证构建产物。它不向 GitHub Releases、PyPI 或其他注册表发布。

发版时同步更新 `pyproject.toml` 中的版本号、文档里的文件名和[更新记录](../CHANGELOG.md)，完成整合测试。下载后可在 `dist` 中运行 `sha256sum -c SHA256SUMS`，Windows 可运行 `Get-FileHash -Algorithm SHA256 .\*.zip` 对照清单。如果需要源码 ZIP，在干净且已提交的仓库根目录执行以下命令。

```console
git archive --format=zip --prefix=imagej-zh-lab-bridge-source-0.1.0/ --output=dist/imagej-zh-lab-bridge-source-0.1.0.zip HEAD
```

源码包只包含已提交的文件，用户安装包由独立的 `build.py` 产生。不要把本机的工作目录直接压缩上传。
