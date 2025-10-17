# 目录打印器 (PyQt)

这是一个基于 PyQt 的 GUI 应用程序，实现 **组合模式** 来打印目录结构。

功能特性
- 组合模式实现 (DirectoryComposite 和 FileLeaf)。
- 打印目录或文件名；打印目录时列出其包含的节点。
- 排序选项（字母升序/降序）和顺序（先目录或先文件）。
- 指定递归深度（默认：无限）。
- 排除模式（gitignore 风格）以跳过打印的文件/目录。
- 折叠模式（gitignore 风格）以打印目录名称但不展开它。
- 嵌入式编辑器用于排除和折叠模式；保存/加载配置。
- 输出日志显示在 GUI 中并保存到日志文件。

要求
- Python 3.8+
- PyQt5 (`pip install PyQt5`)

快速开始
1. 安装依赖：`pip install -r requirements.txt`
2. 运行 `python main.py`

包中的文件：
- main.py：启动器
- app/gui.py：PyQt GUI
- app/composite.py：组合模式类 (DirectoryComposite, FileLeaf)
- app/printer.py：构建树和生成打印输出的逻辑
- app/config.py：模式的简单配置保存/加载
- app/logger_widget.py：写入 QTextEdit 的日志处理器
- requirements.txt
- README.md（此文件）

注意事项
- 模式编辑器接受 gitignore 风格的 glob 模式。以 '#' 开头的行是注释。
- 折叠模式：匹配目录的模式，将被打印但不展开。
- 排除模式：文件/目录的模式，完全不打印。
