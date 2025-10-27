"""简单的配置工具：用于排除/折叠模式。

默认配置文件位置：打包后（PyInstaller）放在可执行文件同目录，开发时放在项目根目录下的 `dirprinter_config.json`。
"""
import os
import json
import sys

DEFAULT_CONFIG = {
    'exclude_patterns': [],
    'collapse_patterns': []
}

def load_config(path=None):
    if path is None:
        # 如果是被 PyInstaller 打包（frozen），把配置放到可执行文件所在目录；
        # 否则放到项目根目录（main.py 所在目录）
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        path = os.path.join(base_dir, 'dirprinter_config.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(cfg, path=None):
    if path is None:
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        path = os.path.join(base_dir, 'dirprinter_config.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return path
