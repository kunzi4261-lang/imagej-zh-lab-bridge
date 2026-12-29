# 更新记录

## 0.1.0 · 首个整合版本

### ImageJ 中文版

- 基于 ImageJ 1.54u9 整理常用菜单、测量对话框和工具提示，共 258 个词条。可用 `-Dimagej.english=true` 回到英文界面。
- 修正点击“测量”时中文标签被当成命令执行的问题。菜单回归覆盖真实 AWT 事件、英文命令和选区读数。
- 新增“插件 → 导出到 lab_bridge…”，保留三个灰度平面的原始位深和全幅像素，并检查重复通道、尺寸和输出目录。

### lab_bridge

- 统一 `demo`、`prepare`、`pack`、`summarize` 四个命令，支持 ImageJ 输出目录、独立通道和多页 TIFF。
- 提供不依赖模型的合成演示，支持选用已校验的本地 cyto3 权重。
- 工作台支持边界修订、近界队列、暂停和撤销。可下载 JSON、逐细胞 CSV 及 HTML 审计单。
- 按动物聚合视野，区分细胞池化和视野等权，分别处理像素模式及物理标尺模式。

### 文档与分发

- 提供[使用手册](docs/guide.md)、实拍截图、操作动图、四份模拟归档和示例映射。
- 提供 Python 与 PowerShell 打包入口、JAR、wheel、整合 ZIP、SHA-256 清单，以及单元、跨语言和浏览器测试。
- 项目新增部分使用 [MIT](LICENSE)，保留 [ImageJ 声明](imagej/LICENSE.txt)及[第三方声明](imagej/THIRD_PARTY_NOTICES.txt)。
