"""目录打印器的 PyQt GUI。"""
import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QFileDialog, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTextEdit, QSpinBox, QComboBox,
                             QLineEdit, QGroupBox, QSizePolicy)
from PyQt5.QtCore import Qt
from .printer import parse_patterns, build_tree, print_tree
from .config import load_config, save_config
from .logger_widget import QTextEditLogger
import logging


def run_app():
    app = QApplication(sys.argv)
    win = MainWindow()
    win.show()
    sys.exit(app.exec_())


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('目录结构打印器')
        self.resize(1500, 1200)
        self.config_path = None
        self.config = load_config()
        self._build_ui()
        # logging
        self.logger = logging.getLogger('dirprinter')
        self.logger.setLevel(logging.DEBUG)
        self.log_handler = QTextEditLogger(self.log_text)
        fmt = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        self.log_handler.setFormatter(fmt)
        if not self.logger.handlers:
            self.logger.addHandler(self.log_handler)

    def _build_ui(self):
        layout = QVBoxLayout()

        # Top: directory chooser and options
        top = QHBoxLayout()
        self.dir_input = QLineEdit(os.path.expanduser('~'))
        btn_browse = QPushButton('选择目录')
        btn_browse.clicked.connect(self.choose_dir)
        top.addWidget(QLabel('根目录：'))
        top.addWidget(self.dir_input)
        top.addWidget(btn_browse)
        layout.addLayout(top)

        opts = QHBoxLayout()
        opts.setAlignment(Qt.AlignLeft)
        
        opts.addWidget(QLabel('最大深度（-1 表示无限）：'))
        self.depth_spin = QSpinBox()
        self.depth_spin.setMinimum(-1)
        self.depth_spin.setMaximum(999)
        self.depth_spin.setValue(-1)
        self.depth_spin.setToolTip('-1 表示无限')
        opts.addWidget(self.depth_spin)
        
        # 组间添加固定间距（避免与下一组太近）
        opts.addSpacing(80)

        opts.addWidget(QLabel('顺序：'))
        self.order_combo = QComboBox()
        self.order_combo.addItems(['先显示目录', '先显示文件'])
        opts.addWidget(self.order_combo)
        
        # 组间添加固定间距（避免与下一组太近）
        opts.addSpacing(80)

        opts.addWidget(QLabel('排序：'))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['升序', '降序'])
        opts.addWidget(self.sort_combo)

        # 可选：在最右侧添加一个"弹性空间"，避免窗口拉伸时控件被强行分散
        # （如果不加，窗口过宽时控件会被拉宽；加了之后，空白会被挤到最右侧，控件保持左对齐紧凑）
        # opts.addStretch(1)

        layout.addLayout(opts)

        # Pattern editors group（保持较小高度，避免占用主窗口空间）
        patt_group = QHBoxLayout()

        left_group = QGroupBox('排除的目录或文件（.gitignore 格式，换行分隔）')
        left_layout = QVBoxLayout()
        self.exclude_edit = QTextEdit()
        self.exclude_edit.setPlainText('\n'.join(self.config.get('exclude_patterns', [])))
        left_layout.addWidget(self.exclude_edit)
        left_group.setLayout(left_layout)
        # 让模式编辑区域高度受限，避免垂直方向占用过多空间
        left_group.setMaximumHeight(220)
        left_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        right_group = QGroupBox('不展开的目录（仅填写完目录名，换行分隔）')
        right_layout = QVBoxLayout()
        self.collapse_edit = QTextEdit()
        self.collapse_edit.setPlainText('\n'.join(self.config.get('collapse_patterns', [])))
        right_layout.addWidget(self.collapse_edit)
        right_group.setLayout(right_layout)
        right_group.setMaximumHeight(220)
        right_group.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        patt_group.addWidget(left_group)
        patt_group.addWidget(right_group)
        layout.addLayout(patt_group)

        # Buttons
        btns = QHBoxLayout()
        btn_print = QPushButton('打印')
        btn_print.clicked.connect(self.do_print)
        btn_export = QPushButton('导出输出到文件')
        btn_export.clicked.connect(self.export_output)
        btn_save = QPushButton('保存配置')
        btn_save.clicked.connect(self.save_patterns)
        btn_load_config = QPushButton('载入配置文件')
        btn_load_config.clicked.connect(self.load_config_file)
        btns.addWidget(btn_print)
        btns.addWidget(btn_export)
        btns.addWidget(btn_save)
        btns.addWidget(btn_load_config)
        layout.addLayout(btns)

        # Output and logs —— 使输出（打印窗口）成为主体，日志和其它控件适当缩小但不变形
        mid = QHBoxLayout()
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(False)
        # 输出优先扩展
        self.output_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        # 给输出设置合适的最小尺寸，保证在窗口较小时仍能可读
        self.output_text.setMinimumSize(600, 420)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        # 日志区域不需要过宽，限制最大宽度以免压缩输出区域
        self.log_text.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Expanding)
        self.log_text.setMinimumWidth(220)
        self.log_text.setMaximumWidth(520)

        # left side: output + copy button（输出占主要空间）
        left_v = QVBoxLayout()
        left_v.addWidget(self.output_text, 5)
        btn_copy = QPushButton('复制输出')
        btn_copy.clicked.connect(self.copy_output)
        btn_copy.setFixedWidth(120)
        btn_copy.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        # 将按钮放在右侧，避免水平拉伸导致变形
        left_v.addWidget(btn_copy, 0, alignment=Qt.AlignRight)

        # left（输出）和 right（日志） 的伸缩比：让输出占更大比重
        mid.addLayout(left_v, 8)
        mid.addWidget(self.log_text, 2)
        layout.addLayout(mid)

        self.setLayout(layout)

    def choose_dir(self):
        d = QFileDialog.getExistingDirectory(self, '选择目录', self.dir_input.text())
        if d:
            self.dir_input.setText(d)

    def save_patterns(self):
        cfg = {
            'exclude_patterns': [ln for ln in self.exclude_edit.toPlainText().splitlines() if ln.strip() and not ln.strip().startswith('#')],
            'collapse_patterns': [ln for ln in self.collapse_edit.toPlainText().splitlines() if ln.strip() and not ln.strip().startswith('#')]
        }
        path = save_config(cfg)
        self.config = cfg
        self.logger.info(f'配置已保存至: {path}')

    def load_config_file(self):
        """载入配置文件：让用户选择配置文件，加载后更新UI中的排除和折叠模式"""
        # 获取当前目录作为默认打开位置
        if getattr(sys, 'frozen', False):
            default_dir = os.path.dirname(sys.executable)
        else:
            default_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        
        path, _ = QFileDialog.getOpenFileName(
            self, 
            '载入配置文件', 
            default_dir, 
            'JSON files (*.json);;All files (*)'
        )
        if path:
            try:
                cfg = load_config(path)
                self.config = cfg
                # 更新UI中的文本框
                self.exclude_edit.setPlainText('\n'.join(cfg.get('exclude_patterns', [])))
                self.collapse_edit.setPlainText('\n'.join(cfg.get('collapse_patterns', [])))
                self.logger.info(f'配置已从 {path} 载入')
            except Exception as e:
                self.logger.error(f'无法载入配置文件 {path}: {str(e)}')

    def do_print(self):
        root = self.dir_input.text()
        if not os.path.isdir(root):
            self.logger.warning(f'无效的目录: {root}')
            return
        exclude = parse_patterns(self.exclude_edit.toPlainText())
        collapse = parse_patterns(self.collapse_edit.toPlainText())
        self.logger.info(f'正在构建目录树：{root}')
        tree = build_tree(root, exclude_patterns=exclude, collapse_patterns=collapse)
        max_depth = None if self.depth_spin.value() == -1 else self.depth_spin.value()
        # Use pure natural name sorting (ignore directories-first/files-first)
        dirs_first = False
        sort_reverse = (self.sort_combo.currentIndex() == 1)
        self.logger.info(f'打印选项: 最大深度={max_depth}, 目录优先={dirs_first}, 倒序={sort_reverse}')
        lines = print_tree(tree, root, max_depth=max_depth, dirs_first=dirs_first, sort_reverse=sort_reverse,
                           exclude_patterns=exclude, collapse_patterns=collapse)
        self.output_text.clear()
        self.output_text.append('\n'.join(lines))
        self.logger.info('打印完成。行数: %d' % len(lines))

    def export_output(self):
        txt = self.output_text.toPlainText()
        if not txt.strip():
            self.logger.warning('没有可导出的内容，请先运行"打印"')
            return
        path, _ = QFileDialog.getSaveFileName(self, '保存输出', 'dir_print.txt', 'Text files (*.txt);;All files (*)')
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(txt)
            self.logger.info(f'输出已导出到: {path}')

    def copy_output(self):
        """Copy current output text to the clipboard and inform the user."""
        txt = self.output_text.toPlainText()
        if not txt.strip():
            self.logger.warning('当前没有输出可供复制')
            return
        cb = QApplication.clipboard()
        cb.setText(txt)
        self.logger.info('输出已复制到剪贴板')
