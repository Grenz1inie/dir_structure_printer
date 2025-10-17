"""从文件系统构建组合树并根据选项打印。"""
import os
import fnmatch
import re
from .composite import DirectoryComposite, FileLeaf

def parse_patterns(text):
    # gitignore 风格的简单解析器：忽略空行和注释 '#'
    patterns = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s or s.startswith('#'):
            continue
        patterns.append(s)
    return patterns

def match_any(relpath, patterns):
    # relpath：POSIX 风格的相对路径（带 /）。模式：glob 风格。
    for p in patterns:
        # 支持以 '!' 开头的简单否定
        neg = p.startswith('!')
        pat = p[1:] if neg else p
        # 使用 fnmatch 与 unix 风格分隔符
        if fnmatch.fnmatch(relpath, pat) or fnmatch.fnmatch(os.path.basename(relpath), pat):
            return (not neg)
    return False

def build_tree(root_path, exclude_patterns=None, collapse_patterns=None):
    if exclude_patterns is None:
        exclude_patterns = []
    if collapse_patterns is None:
        collapse_patterns = []
    root_path = os.path.abspath(root_path)
    root = DirectoryComposite(root_path, '.')
    for dirpath, dirnames, filenames in os.walk(root_path):
        # 计算相对路径
        rel = os.path.relpath(dirpath, root_path).replace('\\', '/')
        if rel == '.':
            rel = '.'
        # 通过就地修改 dirnames 来跳过排除的目录
        # 注意：确定要移除的索引
        # 构建要添加的目录和文件列表
        # 对于目录：添加 DirectoryComposite 节点（但扩展稍后控制）
        # 我们只为每个目录的直接子项创建节点
        parent = find_node_by_rel(root, rel)
        if parent is None:
            continue
        # 目录
        for d in sorted(dirnames):
            child_rel = os.path.join(rel, d).replace('\\', '/').lstrip('./')
            child_rel = child_rel if child_rel else d
            # 检查排除
            if match_any(child_rel, exclude_patterns):
                # 从 dirnames 中移除，以便 os.walk 不遍历
                try:
                    dirnames.remove(d)
                except ValueError:
                    pass
                continue
            node = DirectoryComposite(os.path.join(dirpath, d), child_rel)
            parent.add(node)
        # 文件
        for f in sorted(filenames):
            child_rel = os.path.join(rel, f).replace('\\', '/').lstrip('./')
            if match_any(child_rel, exclude_patterns):
                continue
            node = FileLeaf(os.path.join(dirpath, f), child_rel)
            parent.add(node)
    return root

def find_node_by_rel(root, rel):
    # rel 使用 '.' 表示根；子项使用不带前导 './' 的路径
    if rel in ('.', './', ''):
        return root
    # 广度优先搜索
    queue = [root]
    while queue:
        node = queue.pop(0)
        if node.is_dir() and node.relpath().replace('\\','/') == rel:
            return node
        if node.is_dir():
            for c in node.children:
                if c.is_dir():
                    queue.append(c)
    return None

def print_tree(node, root_path, max_depth=None, current_depth=0,
               dirs_first=True, sort_reverse=False, exclude_patterns=None,
               collapse_patterns=None, line_prefix=''):
    """返回使用树分支表示的打印结构的行列表。

    使用 ├──、└── 和 │ 等字符绘制分支。根节点
    不带前导分支打印。子节点使用连接器打印，
    目录以 '/' 结尾。折叠模式和 max_depth 按以前方式尊重。
    """
    if exclude_patterns is None:
        exclude_patterns = []
    if collapse_patterns is None:
        collapse_patterns = []

    lines = []

    def natural_key(s: str):
        """返回适合字符串自然排序的键（包含数字）。

        示例：'file2' -> ['file', 2, ''] 使得 file2 < file10。
        """
        parts = re.split(r'(\d+)', s)
        return [int(p) if p.isdigit() else p.lower() for p in parts]

    def keyfn(n):
        return natural_key(n.name())

    def walk(n, prefix, depth):
        # 使用树连接器打印 n 的子项
        if not n.is_dir():
            return
        # 当前节点的深度检查（我们已经在其父项中打印了 n）
        if max_depth is not None and depth >= max_depth:
            return
        if match_any(n.relpath(), collapse_patterns):
            return

        children = n.children.copy()
        if dirs_first:
            children.sort(key=lambda x: (not x.is_dir(), keyfn(x)), reverse=sort_reverse)
        else:
            children.sort(key=keyfn, reverse=sort_reverse)

        for i, child in enumerate(children):
            is_last = (i == len(children) - 1)
            connector = '└── ' if is_last else '├── '
            name = child.name() + ('/' if child.is_dir() else '')
            lines.append(f"{prefix}{connector}{name}")
            if child.is_dir():
                # 仅在未折叠且在深度内时递归
                if max_depth is not None and depth + 1 >= max_depth:
                    continue
                if match_any(child.relpath(), collapse_patterns):
                    continue
                new_prefix = prefix + ('    ' if is_last else '│   ')
                walk(child, new_prefix, depth + 1)

    # 根行
    root_name = node.name() + ('/' if node.is_dir() else '')
    lines.append(root_name)
    # 然后遍历子项
    walk(node, '', current_depth)
    return lines
