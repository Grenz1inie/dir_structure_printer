# 目录打印器 (PyQt)

这是一个基于 PyQt 的桌面 GUI 小工具，使用组合模式（Composite Pattern）构建目录/文件的树形结构并将其以可读的树形文本输出。工具适合用于快速查看目录结构、导出目录列表或作为其他自动化脚本的输入。

## 功能
- 使用组合模式（DirectoryComposite / FileLeaf）表示文件系统节点。
- 在 GUI 中编辑并保存排除（exclude）和折叠（collapse）模式（支持 gitignore 风格的 glob）。
- 支持自然排序（数字与字母混合的友好排序），可选择升序或降序。
- 可设置递归最大深度（-1 表示无限）。
- 支持将输出导出为文本文件或复制到系统剪贴板。
- 在 GUI 中实时显示日志信息，便于调试和查看运行状态。

## 要求
- Python 3.8 及以上
- PyQt5（通过 pip 安装：`pip install PyQt5`）

（建议在虚拟环境中安装依赖以避免污染全局环境。）

## 快速开始（开发者）
1. 克隆仓库并进入项目目录：

	git clone <repo-url>
	cd dir_structure_printer

2. 安装依赖：

	pip install -r requirements.txt

3. 运行：

	python main.py

在 GUI 中选择根目录，调整最大深度、排序方式和模式，点击“打印”即可在输出框查看树形结构，或点击“导出输出”保存为文本文件。

## 使用说明（要点）
- 排除模式（exclude patterns）：使用 gitignore 风格的 glob，例如 `*.pyc`、`node_modules/`。
- 折叠模式（collapse patterns）：匹配目录但不展开其子项，例如 `venv/`，会打印该目录名但不列出其内容。
- 最大深度：设置递归深度，填 -1 表示无限深度。

## 打包与发布（PyInstaller）
如果你想把程序打包为独立可执行文件（Windows 下的 .exe），可以使用 PyInstaller。下面是常见的步骤：

1. 安装 PyInstaller：

	pip install pyinstaller

2. 在项目根目录运行（本项目入口脚本为 `main.py`）：

	pyinstaller -F -w main.py

参数说明：
- `-F` / `--onefile`：生成单个可执行文件。
- `-w` / `--windowed`：不显示控制台窗口（适用于 GUI 应用）。

注意：如果你的入口脚本名为 `app.py`（或其他名字），可以把命令中的 `main.py` 替换为 `app.py`，例如你提到的：

```
pyinstaller -F -w app.py
```

额外提示：
- 如果需要打包额外的数据文件（例如图标或配置模板），请参考 PyInstaller 的 `--add-data` 文档或写一个 spec 文件来包含这些资源。

## 目录结构
- `main.py`：程序入口
- `app/gui.py`：PyQt GUI 界面代码
- `app/composite.py`：组合模式类（DirectoryComposite、FileLeaf）
- `app/printer.py`：构建树与生成输出的逻辑
- `app/config.py`：配置加载/保存工具
- `app/logger_widget.py`：把日志输出到 QTextEdit 的 handler
- `requirements.txt`：依赖列表

## 贡献与许可
欢迎提交 issue 与 PR，改进功能或修复 bug。本项目默认为 MIT 许可（请根据需要添加 LICENSE 文件）。

