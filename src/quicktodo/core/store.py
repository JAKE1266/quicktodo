"""待办 JSON 存储(临时文件 + 原子替换,与项目集其他工具同款做法)。"""

from __future__ import annotations

import json
import os
from datetime import datetime
from pathlib import Path

from quicktodo.core.model import Todo, sort_todos

DEFAULT_PATH = Path.home() / ".quicktodo" / "todos.json"


class TodoStore:
    """一个 JSON 文件对应的待办存储。"""

    def __init__(self, path=None):
        self.path = Path(path) if path else DEFAULT_PATH
        self.data = {"todos": [], "next_id": 1}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"待办文件损坏,不是合法 JSON:{self.path}({exc})") from exc
        todos = [Todo.from_dict(item) for item in raw.get("todos", [])]
        self.data = {"todos": todos, "next_id": int(raw.get("next_id", 1))}

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "todos": [t.to_dict() for t in self.data["todos"]],
            "next_id": self.data["next_id"],
        }
        tmp = self.path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)

    def add(self, text: str, priority: str = "中",
            created: datetime | None = None) -> Todo:
        """新增一条待办并落盘。"""
        todo = Todo(id=self.data["next_id"], text=text, priority=priority,
                    done=False,
                    created=(created or datetime.now()).replace(microsecond=0)
                    .isoformat(sep=" "))
        self.data["todos"].append(todo)
        self.data["next_id"] = todo.id + 1
        self.save()
        return todo

    def find(self, todo_id: int) -> Todo:
        for todo in self.data["todos"]:
            if todo.id == int(todo_id):
                return todo
        raise ValueError(f"未找到 ID 为 {todo_id} 的待办")

    def mark_done(self, todo_id: int, done: bool = True) -> Todo:
        """标记完成 / 撤销(undo)。目标不存在时抛 ``ValueError``。"""
        todo = self.find(todo_id)
        if todo.done == done:
            state = "已完成" if done else "待办"
            raise ValueError(f"ID {todo_id} 本来就是{state}状态")
        todo.done = done
        self.save()
        return todo

    def remove(self, todo_id: int) -> Todo:
        todo = self.find(todo_id)
        self.data["todos"].remove(todo)
        self.save()
        return todo

    def clear_done(self) -> int:
        """清除全部已完成条目,返回清除数量。"""
        done_items = [t for t in self.data["todos"] if t.done]
        if done_items:
            self.data["todos"] = [t for t in self.data["todos"] if not t.done]
            self.save()
        return len(done_items)

    def todos(self, *, only_open: bool = False, only_done: bool = False) -> list:
        """按展示排序返回;``only_open`` / ``only_done`` 过滤状态。"""
        result = list(self.data["todos"])
        if only_open:
            result = [t for t in result if not t.done]
        if only_done:
            result = [t for t in result if t.done]
        return sort_todos(result)
