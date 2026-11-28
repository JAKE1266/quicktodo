"""待办 JSON 存储(跨进程锁 + 唯一临时文件 + 原子替换)。"""

from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime
import json
import os
from pathlib import Path
import tempfile
import time

from quicktodo.core.model import Todo, sort_todos

if os.name == "nt":
    import msvcrt
else:
    import fcntl

DEFAULT_PATH = Path.home() / ".quicktodo" / "todos.json"


class TodoStore:
    """一个 JSON 文件对应的待办存储。"""

    def __init__(self, path=None):
        self.path = Path(path) if path else DEFAULT_PATH
        self.data = {"todos": [], "next_id": 1}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            self.data = {"todos": [], "next_id": 1}
            return
        try:
            raw = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise ValueError(f"待办文件损坏,不是合法 JSON:{self.path}({exc})") from exc
        todos = [Todo.from_dict(item) for item in raw.get("todos", [])]
        self.data = {"todos": todos, "next_id": int(raw.get("next_id", 1))}

    @contextmanager
    def _locked(self, *, reload: bool = False):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        lock_path = self.path.with_name(self.path.name + ".lock")
        with lock_path.open("a+b") as lock_file:
            lock_file.seek(0, os.SEEK_END)
            if lock_file.tell() == 0:
                lock_file.write(b"\0")
                lock_file.flush()
            lock_file.seek(0)
            if os.name == "nt":
                while True:
                    try:
                        msvcrt.locking(lock_file.fileno(), msvcrt.LK_NBLCK, 1)
                        break
                    except OSError:
                        time.sleep(0.01)
            else:
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)
            try:
                if reload:
                    self._load()
                yield
            finally:
                lock_file.seek(0)
                if os.name == "nt":
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)

    def _write(self) -> None:
        payload = {
            "todos": [t.to_dict() for t in self.data["todos"]],
            "next_id": self.data["next_id"],
        }
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.path.parent,
                prefix=f".{self.path.name}.", suffix=".tmp", delete=False,
            ) as tmp_file:
                tmp_path = Path(tmp_file.name)
                json.dump(payload, tmp_file, ensure_ascii=False, indent=2)
                tmp_file.write("\n")
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            os.replace(tmp_path, self.path)
            tmp_path = None
            if os.name != "nt":
                dir_fd = os.open(self.path.parent, os.O_RDONLY)
                try:
                    os.fsync(dir_fd)
                finally:
                    os.close(dir_fd)
        finally:
            if tmp_path is not None:
                tmp_path.unlink(missing_ok=True)

    def save(self) -> None:
        with self._locked():
            self._write()

    def add(self, text: str, priority: str = "中",
            created: datetime | None = None) -> Todo:
        """新增一条待办并落盘。"""
        with self._locked(reload=True):
            todo = Todo(id=self.data["next_id"], text=text, priority=priority,
                        done=False,
                        created=(created or datetime.now()).replace(microsecond=0)
                        .isoformat(sep=" "))
            self.data["todos"].append(todo)
            self.data["next_id"] = todo.id + 1
            self._write()
        return todo

    def find(self, todo_id: int) -> Todo:
        for todo in self.data["todos"]:
            if todo.id == int(todo_id):
                return todo
        raise ValueError(f"未找到 ID 为 {todo_id} 的待办")

    def mark_done(self, todo_id: int, done: bool = True) -> Todo:
        """标记完成 / 撤销(undo)。目标不存在时抛 ``ValueError``。"""
        with self._locked(reload=True):
            todo = self.find(todo_id)
            if todo.done == done:
                state = "已完成" if done else "待办"
                raise ValueError(f"ID {todo_id} 本来就是{state}状态")
            todo.done = done
            self._write()
        return todo

    def remove(self, todo_id: int) -> Todo:
        with self._locked(reload=True):
            todo = self.find(todo_id)
            self.data["todos"].remove(todo)
            self._write()
        return todo

    def clear_done(self) -> int:
        """清除全部已完成条目,返回清除数量。"""
        with self._locked(reload=True):
            done_items = [t for t in self.data["todos"] if t.done]
            if done_items:
                self.data["todos"] = [t for t in self.data["todos"] if not t.done]
                self._write()
        return len(done_items)

    def todos(self, *, only_open: bool = False, only_done: bool = False) -> list:
        """按展示排序返回;``only_open`` / ``only_done`` 过滤状态。"""
        result = list(self.data["todos"])
        if only_open:
            result = [t for t in result if not t.done]
        if only_done:
            result = [t for t in result if t.done]
        return sort_todos(result)
