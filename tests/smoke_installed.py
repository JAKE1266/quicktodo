import json
import os
from importlib.metadata import distribution
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile

import quicktodo
from quicktodo import TodoStore


dist = distribution("quicktodo")
assert dist.version == quicktodo.__version__ == "1.0.1"
assert dist.metadata["Requires-Python"] == ">=3.9"
assert not dist.requires
assert dist.read_text("top_level.txt").split() == ["quicktodo"]
assert Path(quicktodo.__file__).resolve() == Path(
    dist.locate_file("quicktodo/__init__.py")).resolve()
assert any(
    ep.group == "console_scripts"
    and ep.name == "quicktodo"
    and ep.value == "quicktodo.cli:main"
    for ep in dist.entry_points
)
assert dist.locate_file("quicktodo/_vendor/cjktable/LICENSE").is_file()

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    store_path = root / "todos.json"
    store = TodoStore(store_path)
    first = store.add("写周报", priority="高")
    second = store.add("买牛奶")
    store.mark_done(first.id)
    again = TodoStore(store_path)
    assert [t.text for t in again.todos()] == ["买牛奶", "写周报"]
    assert again.data["next_id"] == second.id + 1

    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "-m", "quicktodo", "--store", str(store_path),
         "list", "--json"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    data = json.loads(result.stdout.decode("utf-8"))
    assert data["count"] == 2
    assert "写周报" in result.stdout.decode("utf-8")

    script = Path(sysconfig.get_path("scripts")) / (
        "quicktodo.exe" if os.name == "nt" else "quicktodo")
    assert script.is_file(), script
    result = subprocess.run(
        [str(script), "--store", str(store_path), "stats", "--json"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert json.loads(result.stdout.decode("utf-8"))["total"] == 2

print("quicktodo 1.0.1 installed wheel smoke test passed")
