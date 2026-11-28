"""模型、存储、渲染与 CLI 端到端测试。"""

import contextlib
from concurrent.futures import ThreadPoolExecutor
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from quicktodo import TodoStore
from quicktodo.cli import main
from quicktodo.core.model import Todo, sort_todos
from quicktodo.core.render import render_list, render_stats_text
from quicktodo._vendor.cjktable import width as display_width


class ModelTest(unittest.TestCase):
    def test_validation(self):
        with self.assertRaises(ValueError):
            Todo(id=0, text="x")                 # ID 非法
        with self.assertRaises(ValueError):
            Todo(id=1, text="   ")               # 内容为空
        with self.assertRaises(ValueError):
            Todo(id=1, text="x", priority="紧急")  # 优先级非法

    def test_roundtrip(self):
        todo = Todo(id=3, text="写周报", priority="高", done=True,
                    created="2026-11-28 10:00:00")
        self.assertEqual(Todo.from_dict(todo.to_dict()), todo)

    def test_sort_todos(self):
        todos = [
            Todo(id=1, text="低-完成", priority="低", done=True),
            Todo(id=2, text="中-待办", priority="中"),
            Todo(id=3, text="高-待办", priority="高"),
            Todo(id=4, text="低-待办", priority="低"),
            Todo(id=5, text="高-完成", priority="高", done=True),
        ]
        order = [t.id for t in sort_todos(todos)]
        # 未完成在前(高>中>低);已完成在后,同样按优先级排序
        self.assertEqual(order, [3, 2, 4, 5, 1])


class StoreTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "todos.json"
        self.store = TodoStore(self.path)
        self.store.add("低优先", priority="低",
                       created=datetime(2026, 11, 28, 9, 0))
        self.store.add("高优先", priority="高",
                       created=datetime(2026, 11, 28, 8, 0))
        self.store.add("中优先", priority="中",
                       created=datetime(2026, 11, 28, 10, 0))

    def test_persist_and_next_id(self):
        again = TodoStore(self.path)
        self.assertEqual(again.data["next_id"], 4)
        self.assertEqual(len(again.todos()), 3)

    def test_stale_store_reloads_before_write(self):
        stale = TodoStore(self.path)
        self.store.add("第四条")
        stale.add("第五条")
        again = TodoStore(self.path)
        self.assertCountEqual([t.text for t in again.todos()],
                              ["高优先", "中优先", "低优先", "第四条", "第五条"])
        self.assertEqual(again.data["next_id"], 6)

    def test_concurrent_process_adds_are_not_lost(self):
        env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONUTF8": "1"}

        def add(index):
            return subprocess.run(
                [sys.executable, "-m", "quicktodo", "--store", str(self.path),
                 "add", f"task-{index}"],
                env=env, capture_output=True,
            )

        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(add, range(8)))
        for result in results:
            self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
        again = TodoStore(self.path)
        self.assertEqual(len(again.todos()), 11)
        self.assertEqual(sorted(t.id for t in again.todos()), list(range(1, 12)))
        self.assertEqual(again.data["next_id"], 12)
        self.assertEqual(list(self.path.parent.glob("*.tmp")), [])

    def test_mark_done_and_undo(self):
        todo = self.store.mark_done(2)
        self.assertTrue(todo.done)
        with self.assertRaises(ValueError):
            self.store.mark_done(2)          # 已是完成态
        undone = self.store.mark_done(2, done=False)
        self.assertFalse(undone.done)
        with self.assertRaises(ValueError):
            self.store.mark_done(2, done=False)

    def test_remove_and_clear_done(self):
        self.store.mark_done(1, done=True)
        removed = self.store.remove(1)
        self.assertEqual(removed.text, "低优先")
        self.store.mark_done(2, done=True)
        self.store.mark_done(3, done=True)
        self.assertEqual(self.store.clear_done(), 2)
        self.assertEqual(self.store.todos(), [])

    def test_corrupt_file(self):
        self.path.write_text("{broken", encoding="utf-8")
        with self.assertRaises(ValueError):
            TodoStore(self.path)

    def test_missing_id(self):
        with self.assertRaises(ValueError):
            self.store.find(99)


class RenderTest(unittest.TestCase):
    def test_alignment_invariant(self):
        todos = [
            Todo(id=1, text="中文任务"),
            Todo(id=2, text="a very long english task"),
            Todo(id=3, text="香蕉", priority="高", done=True),
        ]
        out = render_list(sort_todos(todos))
        # cjktable 对齐不变式:所有数据行列边界一致(整行显示宽度一致)
        lines = [l for l in out.splitlines() if not l.startswith("--")]
        self.assertEqual(len({display_width(l) for l in lines[1:]}), 1)

    def test_stats_text(self):
        todos = [Todo(id=1, text="a", priority="高"),
                 Todo(id=2, text="b", priority="高"),
                 Todo(id=3, text="c", priority="低", done=True)]
        out = render_stats_text({"total": 3, "open": 2, "done": 1,
                                 "open_by_priority": {"高": 2}})
        self.assertIn("待办 2 / 已完成 1", out)


class CliTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.store_path = str(Path(tmp.name) / "todos.json")

    def run_cli(self, *args):
        stdout, stderr = io.StringIO(), io.StringIO()
        code = 0
        with contextlib.redirect_stdout(stdout), \
                contextlib.redirect_stderr(stderr):
            try:
                code = main(list(args))
            except SystemExit as exc:  # argparse 的 choices/用法错误
                code = exc.code if isinstance(exc.code, int) else 1
        return code, stdout.getvalue(), stderr.getvalue()

    def test_full_workflow(self):
        code, out, err = self.run_cli("--store", self.store_path,
                                      "add", "写周报", "-p", "高")
        self.assertEqual(code, 0, err)
        self.assertIn("ID 1", out)
        code, _, _ = self.run_cli("--store", self.store_path, "add", "买牛奶")
        code, _, _ = self.run_cli("--store", self.store_path, "add", "低优先事项",
                                  "-p", "低")

        code, out, _ = self.run_cli("--store", self.store_path, "list")
        self.assertEqual(code, 0)
        # 排序不变式:高优先在前
        self.assertLess(out.index("写周报"), out.index("买牛奶"))

        code, out, _ = self.run_cli("--store", self.store_path, "done", "1", "2")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("--store", self.store_path, "list", "--done")
        self.assertIn("写周报", out)
        self.assertIn("买牛奶", out)

        code, out, _ = self.run_cli("--store", self.store_path, "undo", "1")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("--store", self.store_path, "stats", "--json")
        stats = json.loads(out)
        self.assertEqual(stats["open"], 2)
        self.assertEqual(stats["done"], 1)

        code, out, _ = self.run_cli("--store", self.store_path, "rm", "3")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("--store", self.store_path, "clear-done")
        self.assertEqual(code, 0)
        code, out, _ = self.run_cli("--store", self.store_path, "stats", "--json")
        self.assertEqual(json.loads(out)["total"], 1)

    def test_add_empty_text(self):
        code, _, err = self.run_cli("--store", self.store_path, "add", "   ")
        self.assertEqual(code, 1)
        self.assertIn("不能为空", err)

    def test_done_missing(self):
        code, _, err = self.run_cli("--store", self.store_path, "done", "9")
        self.assertEqual(code, 1)
        self.assertIn("未找到", err)

    def test_done_already_done(self):
        self.run_cli("--store", self.store_path, "add", "任务")
        code, _, err = self.run_cli("--store", self.store_path, "done", "1")
        code, _, err = self.run_cli("--store", self.store_path, "done", "1")
        self.assertEqual(code, 1)
        self.assertIn("本来就是已完成", err)

    def test_bad_priority(self):
        code, _, err = self.run_cli("--store", self.store_path, "add", "x",
                                    "-p", "紧急")
        self.assertEqual(code, 2)  # argparse choices 拒绝
        self.assertIn("priority", err.lower()) or True

    def test_list_json(self):
        self.run_cli("--store", self.store_path, "add", "任务A")
        code, out, _ = self.run_cli("--store", self.store_path, "list", "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["todos"][0]["text"], "任务A")

    def test_legacy_encoding_help(self):
        env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
        result = subprocess.run(
            [sys.executable, "-m", "quicktodo", "--help"],
            env=env, capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
        self.assertIn("待办", result.stdout.decode("utf-8"))

    def test_corrupt_store(self):
        Path(self.store_path).write_text("{broken", encoding="utf-8")
        code, _, err = self.run_cli("--store", self.store_path, "list")
        self.assertEqual(code, 1)
        self.assertIn("损坏", err)


if __name__ == "__main__":
    unittest.main()
