"""quicktodo —— 零依赖的待办清单命令行工具(优先级 / 完成撤销 / JSON 原子存储)。

::

    from quicktodo import TodoStore

    store = TodoStore()
    store.add("写周报", priority="高")
"""

from quicktodo.core.model import PRIORITIES, Todo
from quicktodo.core.store import TodoStore

__version__ = "1.0.1"

__all__ = ["PRIORITIES", "Todo", "TodoStore", "__version__"]
