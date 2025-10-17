"""简单的配置工具：用于排除/折叠模式。

默认配置文件现在保存在项目根目录下的 `dirprinter_config.json`，如果需要可以传入自定义路径。
"""
import os, json

DEFAULT_CONFIG = {
    'exclude_patterns': [],
    'collapse_patterns': []
}

def load_config(path=None):
    if path is None:
        # 默认放到项目根目录（main.py 所在目录）的 dirprinter_config.json
        pkg_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        path = os.path.join(pkg_root, 'dirprinter_config.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(cfg, path=None):
    if path is None:
        # 默认放到项目根目录（main.py 所在目录）的 dirprinter_config.json
        pkg_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        path = os.path.join(pkg_root, 'dirprinter_config.json')
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return path
