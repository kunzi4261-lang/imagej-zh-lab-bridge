# 参与贡献

这里欢迎中文术语修订、菜单兼容性修复、图像读写测试和离线复核改进。请先阅读[使用手册](docs/guide.md)及[构建说明](docs/build.md)。

## 报告问题

提供系统版本、Java 或 Python 版本、最小操作步骤、预期与实际结果。测量问题请注明选区、标尺和测量选项。优先使用随包的合成示例，或运行 `python -m lab_bridge demo --output-dir out/repro`。

请勿在公开问题、提交历史或截图中包含真实视野、可识别代号、患者或实验人员信息、审计记录、权重、密钥或本机绝对路径。工作台 HTML 内嵌可还原的通道像素。涉及隐私或安全的报告请通过维护者提供的非公开渠道处理。

## 修改建议

- 汉化键位于 `imagej/ij/Chinese.java`。保留英文命令、宏参数、空格和快捷键，中文只用于显示。新增术语请给出原文和菜单路径，并验证中文与英文两种启动方式。
- 涉及图像导出时测试位深、尺寸、重复输入、ROI 和已有输出目录。不要把原始文件名、叠加层和标尺静默带入新视野。
- 改动队列或汇总逻辑时，分别测试物理标尺和像素模式，说明分子、分母、缺失值和历史审计版本兼容性。
- 修改 `lab_bridge/studio_template.tpl` 后运行浏览器验证。若界面发生变化，用 `npm run showcase` 重建文档截图并检查中文显示。
- 请尽量把上游同步和项目定制拆成独立提交，避免批量重排上游源码。

## 提交前自检

在激活的开发环境中执行下列命令。修改了菜单或网页时，按构建说明安装额外工具并运行相应检查。

```console
ruff check lab_bridge scripts tests
ruff format --check lab_bridge scripts tests
python scripts/build.py --test
git diff --cached --check
python scripts/check_repo.py
```

提交说明请写清影响范围、复现方式和测试结果。只提交有权分发的代码及合成素材。新增部分使用 [MIT](LICENSE)，上游和第三方内容须保留各自声明，见[来源与许可](docs/provenance.md)。
