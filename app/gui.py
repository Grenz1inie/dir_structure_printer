"""目录打印器的 PyQt GUI。"""
import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QFileDialog, QVBoxLayout, QHBoxLayout,
                             QLabel, QPushButton, QTextEdit, QSpinBox, QComboBox,
                             QLineEdit, QGroupBox, QMessageBox)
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
        self.setWindowTitle('目录打印器 - 组合模式 (PyQt)')
        self.resize(900, 700)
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
        self.depth_spin = QSpinBox()
        self.depth_spin.setMinimum(-1)
        self.depth_spin.setMaximum(999)
        self.depth_spin.setValue(-1)
        self.depth_spin.setToolTip('-1 表示无限')
        opts.addWidget(QLabel('最大深度（-1 表示无限）：'))
        opts.addWidget(self.depth_spin)

        self.order_combo = QComboBox()
        self.order_combo.addItems(['先显示目录', '先显示文件'])
        opts.addWidget(QLabel('顺序：'))
        opts.addWidget(self.order_combo)

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(['升序', '降序'])
        opts.addWidget(QLabel('排序：'))
        opts.addWidget(self.sort_combo)

        layout.addLayout(opts)

        # Pattern editors group
        patt_group = QHBoxLayout()

        left_group = QGroupBox('排除模式（.gitignore 风格）')
        left_layout = QVBoxLayout()
        self.exclude_edit = QTextEdit('\n'.join(self.config.get('exclude_patterns', [])))
        left_layout.addWidget(self.exclude_edit)
        left_group.setLayout(left_layout)

        right_group = QGroupBox('折叠模式（打印但不展开的目录）')
        right_layout = QVBoxLayout()
        self.collapse_edit = QTextEdit('\n'.join(self.config.get('collapse_patterns', [])))
        right_layout.addWidget(self.collapse_edit)
        right_group.setLayout(right_layout)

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
        btn_open_config = QPushButton('打开配置文件')
        btn_open_config.clicked.connect(self.open_config_file)
        btns.addWidget(btn_print)
        btns.addWidget(btn_export)
        btns.addWidget(btn_save)
        btns.addWidget(btn_open_config)
        layout.addLayout(btns)

        # Output and logs
        mid = QHBoxLayout()
        self.output_text = QTextEdit()
        self.output_text.setReadOnly(False)
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        # left side: output + copy button
        left_v = QVBoxLayout()
        left_v.addWidget(self.output_text)
        btn_copy = QPushButton('复制输出')
        btn_copy.clicked.connect(self.copy_output)
        left_v.addWidget(btn_copy)
        mid.addLayout(left_v, 3)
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
        QMessageBox.information(self, '已保存', f'配置已保存至: {path}')

    def open_config_file(self):
        # 打开文件选择器，让用户选择要打开的配置文件
        path, _ = QFileDialog.getOpenFileName(self, '选择配置文件', os.path.abspath('.'), 'JSON files (*.json);;All files (*)')
        if path:
            try:
                if sys.platform.startswith('win'):
                    os.startfile(path)
                else:
                    # Linux / macOS 打开文件
                    os.system(f"xdg-open '{path}' || open '{path}'")
            except Exception:
                QMessageBox.warning(self, '错误', f'无法打开文件：{path}')

    def do_print(self):
        root = self.dir_input.text()
        if not os.path.isdir(root):
            QMessageBox.warning(self, '无效', '请选择一个有效的目录')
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
            QMessageBox.warning(self, '无输出', '没有可导出的内容。请先运行“打印”。')
            return
        path, _ = QFileDialog.getSaveFileName(self, '保存输出', 'dir_print.txt', 'Text files (*.txt);;All files (*)')
        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(txt)
            self.logger.info(f'输出已导出到: {path}')
            QMessageBox.information(self, '已导出', f'输出已导出到：{path}')

    def copy_output(self):
        """Copy current output text to the clipboard and inform the user."""
        txt = self.output_text.toPlainText()
        if not txt.strip():
            QMessageBox.warning(self, '无输出', '当前没有输出可供复制。')
            return
        cb = QApplication.clipboard()
        cb.setText(txt)
        QMessageBox.information(self, '已复制', '输出已复制到剪贴板。')
