"""待办数据模型与排序规则。

优先级用中文表示(「高」「中」「低」),排序权重:高 = 0 < 中 = 1 < 低 = 2;
列表展示时未完成在前(按优先级升序、创建时间升序),已完成在后。
"""

from __future__ import annotations

from dataclasses import dataclass

PRIORITIES = ("高", "中", "低")
_PRIORITY_RANK = {"高": 0, "中": 1, "低": 2}


def priority_rank(priority: str) -> int:
    return _PRIORITY_RANK[priority]


@dataclass
class Todo:
    """一条待办:``done`` 为完成标记,``created`` 为创建时间(ISO 字符串)。"""

    id: int
    text: str
    priority: str = "中"
    done: bool = False
    created: str = ""

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or self.id < 1:
            raise ValueError(f"ID 必须为正整数:{self.id!r}")
        self.text = str(self.text).strip()
        if not self.text:
            raise ValueError("任务内容不能为空")
        if self.priority not in PRIORITIES:
            raise ValueError(f"优先级只能是 {'/'.join(PRIORITIES)}:{self.priority!r}")
        self.done = bool(self.done)
        self.created = str(self.created)

    def to_dict(self) -> dict:
        return {"id": self.id, "text": self.text, "priority": self.priority,
                "done": self.done, "created": self.created}

    @classmethod
    def from_dict(cls, data: dict) -> "Todo":
        try:
            return cls(id=int(data["id"]), text=str(data["text"]),
                       priority=str(data.get("priority", "中")),
                       done=bool(data.get("done", False)),
                       created=str(data.get("created", "")))
        except KeyError as exc:
            raise ValueError(f"待办数据缺少字段:{exc}") from exc


def sort_todos(todos: list) -> list:
    """展示排序:未完成在前(优先级 高>中>低,同级按创建时间),已完成在后。"""
    return sorted(
        todos,
        key=lambda t: (t.done, priority_rank(t.priority), t.created, t.id),
    )
