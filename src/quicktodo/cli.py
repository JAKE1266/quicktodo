"""quicktodo 命令行入口。

::

    quicktodo add "写周报" -p 高
    quicktodo list                  # 默认只看待办
    quicktodo list --done           # 只看已完成
    quicktodo done 1 3              # 批量完成
    quicktodo undo 3                # 撤销完成
    quicktodo rm 2
    quicktodo clear-done            # 清除全部已完成
    quicktodo stats
"""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core.render import render_list, render_stats, render_stats_text
from .core.store import DEFAULT_PATH, TodoStore


def cmd_add(args) -> int:
    store = TodoStore(args.store)
    todo = store.add(args.text, priority=args.priority)
    print(f"[OK] 已添加 [ID {todo.id}]({todo.priority}) {todo.text}")
    return 0


def cmd_list(args) -> int:
    store = TodoStore(args.store)
    todos = store.todos(only_open=args.open, only_done=args.done)
    if args.json:
        print(json.dumps({"count": len(todos),
                          "todos": [t.to_dict() for t in todos]},
                         ensure_ascii=False, indent=2))
        return 0
    print(render_list(todos))
    counts = render_stats(store.todos())
    print(f"\n待办 {counts['open']} / 已完成 {counts['done']} / 总数 {counts['total']}")
    return 0


def cmd_done(args) -> int:
    store = TodoStore(args.store)
    done_ids = []
    for todo_id in args.ids:
        try:
            todo = store.mark_done(todo_id, done=True)
            done_ids.append(todo.id)
            print(f"[OK] 已完成 [ID {todo.id}] {todo.text}")
        except ValueError as exc:
            print(f"[!] {exc}", file=sys.stderr)
    return 0 if done_ids else 1


def cmd_undo(args) -> int:
    store = TodoStore(args.store)
    undone = []
    for todo_id in args.ids:
        try:
            todo = store.mark_done(todo_id, done=False)
            undone.append(todo.id)
            print(f"[OK] 已撤销 [ID {todo.id}] {todo.text}")
        except ValueError as exc:
            print(f"[!] {exc}", file=sys.stderr)
    return 0 if undone else 1


def cmd_rm(args) -> int:
    store = TodoStore(args.store)
    removed = []
    for todo_id in args.ids:
        try:
            todo = store.remove(todo_id)
            removed.append(todo.id)
            print(f"[OK] 已删除 [ID {todo.id}] {todo.text}")
        except ValueError as exc:
            print(f"[!] {exc}", file=sys.stderr)
    return 0 if removed else 1


def cmd_clear_done(args) -> int:
    store = TodoStore(args.store)
    count = store.clear_done()
    print(f"[OK] 已清除 {count} 个已完成条目")
    return 0


def cmd_stats(args) -> int:
    store = TodoStore(args.store)
    todos = store.todos()
    summary = render_stats(todos)
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    print(render_stats_text(summary))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="quicktodo",
        description="quicktodo —— 零依赖的待办清单:优先级 / 完成撤销 / JSON 原子存储",
    )
    parser.add_argument("--version", action="version", version=f"quicktodo {__version__}")
    parser.add_argument("--store", default=None,
                        help=f"待办文件路径(默认 {DEFAULT_PATH})")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("add", help="新增待办")
    p.add_argument("text", help="任务内容")
    p.add_argument("-p", "--priority", choices=("高", "中", "低"), default="中",
                   help="优先级(默认 中)")
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("list", help="查看待办(未完成在前,已完成在后)")
    p.add_argument("--open", action="store_true", help="只看未完成")
    p.add_argument("--done", action="store_true", help="只看已完成")
    p.add_argument("--json", action="store_true", help="以 JSON 输出")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("done", help="标记完成(可批量)")
    p.add_argument("ids", nargs="+", type=int, metavar="ID")
    p.set_defaults(func=cmd_done)

    p = sub.add_parser("undo", help="撤销完成")
    p.add_argument("ids", nargs="+", type=int, metavar="ID")
    p.set_defaults(func=cmd_undo)

    p = sub.add_parser("rm", help="删除待办(可批量)")
    p.add_argument("ids", nargs="+", type=int, metavar="ID")
    p.set_defaults(func=cmd_rm)

    p = sub.add_parser("clear-done", help="清除全部已完成条目")
    p.set_defaults(func=cmd_clear_done)

    p = sub.add_parser("stats", help="统计(总数/待办/已完成/按优先级)")
    p.add_argument("--json", action="store_true", help="以 JSON 输出")
    p.set_defaults(func=cmd_stats)

    return parser


def _configure_standard_streams() -> None:
    for stream in (sys.stdin, sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")


def main(argv=None) -> int:
    _configure_standard_streams()
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        return args.func(args)
    except KeyboardInterrupt:
        print("\n已取消。")
        return 130
    except BrokenPipeError:
        return 0
    except (ValueError, TypeError, OSError) as exc:
        print(f"错误:{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
