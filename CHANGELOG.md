# 更新日志

本项目遵循 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/) 格式,
版本号遵循 [语义化版本](https://semver.org/lang/zh-CN/)。

## [1.0.0] - 2026-11-28

### 新增
- `add` 新增待办(优先级 高/中/低,创建时间自动记录)
- `list` 待办表格:未完成在前(优先级 高>中>低)、已完成在后;`--open`/`--done` 过滤
- `done` / `undo` 完成与撤销(可批量);重复操作有明确提示
- `rm` 删除;`clear-done` 清除全部已完成条目
- `stats` 统计(总数/待办/已完成/按优先级);`--json` 全子命令支持
- JSON 原子存储(临时文件 + 原子替换);`--store` 自定义路径
- 列表渲染复用同系列微库 cjktable(CJK 对齐)
- 17 个单元测试;GitHub Actions 三系统 × 三 Python 版本 CI(全流程冒烟)
