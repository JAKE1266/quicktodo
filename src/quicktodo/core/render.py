"""列表渲染与统计(对齐借助同系列微库 cjktable)。"""

from __future__ import annotations

from quicktodo._vendor.cjktable import table as cjk_table

from quicktodo.core.model import Todo


def render_list(todos: list) -> str:
    """待办列表 → 对齐表格(ID / 状态 / 优先级 / 任务 / 创建时间)。"""
    if not todos:
        return "(没有待办)"
    rows = []
    for todo in todos:
        state = "✔ 完成" if todo.done else "待办"
        rows.append([todo.id, state, todo.priority, todo.text, todo.created])
    return cjk_table(["ID", "状态", "优先级", "任务", "创建时间"], rows,
                     aligns=["right", "left", "left", "left", "left"],
                     max_col_width=40)


def render_stats(todos: list) -> dict:
    """按状态与优先级汇总,返回可 JSON 化的字典。"""
    open_items = [t for t in todos if not t.done]
    by_priority: dict = {}
    for todo in open_items:
        by_priority[todo.priority] = by_priority.get(todo.priority, 0) + 1
    return {
        "total": len(todos),
        "open": len(open_items),
        "done": len(todos) - len(open_items),
        "open_by_priority": {p: by_priority.get(p, 0) for p in ("高", "中", "低")
                             if by_priority.get(p)},
    }


def render_stats_text(stats: dict) -> str:
    lines = [f"总数 {stats['total']}(待办 {stats['open']} / 已完成 {stats['done']})"]
    for priority, count in stats["open_by_priority"].items():
        lines.append(f"  待办-{priority}: {count}")
    return "\n".join(lines)
