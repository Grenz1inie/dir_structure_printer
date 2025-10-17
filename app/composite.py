"""文件系统节点的组合模式实现。"""
from abc import ABC, abstractmethod
import os

class Node(ABC):
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def is_dir(self) -> bool:
        pass

class FileLeaf(Node):
    def __init__(self, path: str, relpath: str):
        self.path = path
        self._relpath = relpath

    def name(self) -> str:
        return os.path.basename(self.path)

    def is_dir(self) -> bool:
        return False

    def relpath(self) -> str:
        return self._relpath

    def __repr__(self):
        return f"FileLeaf({self._relpath})"

class DirectoryComposite(Node):
    def __init__(self, path: str, relpath: str):
        self.path = path
        self._relpath = relpath
        self.children = []  # list of Node

    def add(self, node: Node):
        self.children.append(node)

    def name(self) -> str:
        return os.path.basename(self.path) or self.path

    def is_dir(self) -> bool:
        return True

    def relpath(self) -> str:
        return self._relpath

    def sort_children(self, key=None, reverse=False, dirs_first=True):
        # key 是一个可调用对象或 None；默认：按名称字母顺序
        if dirs_first:
            self.children.sort(key=lambda n: (not n.is_dir(), key(n) if key else n.name()), reverse=reverse)
        else:
            self.children.sort(key=lambda n: (key(n) if key else n.name()), reverse=reverse)

    def __repr__(self):
        return f"DirectoryComposite({self._relpath}, children={len(self.children)})"
