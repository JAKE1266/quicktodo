# quicktodo

> 零依赖的待办清单:优先级排序、完成可撤销、JSON 原子存储。
> 与 [CashBook](https://github.com/JAKE1266/cashbook)(记账)、
> [pomo](https://github.com/JAKE1266/pomo)(番茄钟)组成个人效率三件套。

![Python](https://img.shields.io/badge/python-3.9%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![Dependencies](https://img.shields.io/badge/dependencies-0-blue)
![Tests](https://img.shields.io/badge/tests-20%20passing-success)

## ✨ 特性

- 🎯 **优先级**:高 / 中 / 低;列表未完成在前(高>中>低),已完成收尾
- ↩️ **完成可撤销**:`done` 后反悔?`undo` 一条命令恢复
- 🧹 **批量与清理**:`done 1 2 3` 批量完成;`clear-done` 一键清掉已完成
- 💾 **并发安全存储**:跨进程文件锁 + 写前重载 + fsync 临时文件 + 原子替换;`--store` 随意分库
- 🖥 **中文友好**:内置 CJK 排版与 UTF-8 标准流,老旧终端也能正确输出
- 📤 **`--json`**:`list` / `stats` 均支持结构化输出
- 🧪 **20 个单元测试**;GitHub Actions 在仓库外安装真实 wheel,三系统 × 三 Python 版本冒烟

## 📦 安装

```bash
python -m pip install .

# 或直接从源码安装为命令
python -m pip install git+https://github.com/JAKE1266/quicktodo.git
quicktodo --help
```

运行时不依赖 cjktable 或其他第三方包;CJK 排版代码及其 MIT 许可证已内置在
`quicktodo._vendor` 中,离线安装也可正常工作。

## 🚀 快速上手

```bash
quicktodo add "写周报" -p 高
quicktodo add "买牛奶"
quicktodo list                     # 未完成在前
quicktodo done 1 2                 # 批量完成
quicktodo list --done              # 只看已完成
quicktodo undo 1                   # 反悔
quicktodo rm 3                     # 删除
quicktodo clear-done               # 清除全部已完成
quicktodo stats                    # 统计
```

### 效果预览

```
ID  状态    优先级  任务      创建时间
--  ------  ------  --------  -------------------
 1  待办    高      写周报    2026-11-28 17:54:17
 3  待办    低      整理归档  2026-11-28 17:54:18
 2  ✔ 完成  中      买牛奶    2026-11-28 17:54:18

待办 2 / 已完成 1 / 总数 3
```

## ❓ 常见问题

**Q: 数据存哪?**
默认 `~/.quicktodo/todos.json`,纯本地;`--store` 可按项目/场景分库。

**Q: done 之后反悔了?**
`quicktodo undo ID` 恢复为待办;已完成的条目排列表尾并打 ✔。

**Q: 重复 done 同一 ID 会怎样?**
明确提示"本来就是已完成状态"并以退出码 1 结束,不会静默通过。

**Q: 想发布到 PyPI?**
`quicktodo` 是占位名,发布前请在 `pyproject.toml` 换一个未被占用的名字。

## 📁 项目结构

```
quicktodo/
├── .github/workflows/ci.yml   # CI:真实 wheel × 三系统 × Python 3.9/3.11/3.13
├── src/quicktodo/
│   ├── _vendor/cjktable/      # 内置 CJK 排版及许可证
│   ├── core/
│   │   ├── model.py           # Todo 模型 + 优先级排序规则
│   │   ├── store.py           # 并发锁、fsync、原子写入、CRUD、undo
│   │   └── render.py          # 列表与统计渲染
│   └── cli.py                 # 命令行入口
├── tests/                     # 20 个单元测试 + 已安装发行包冒烟
└── pyproject.toml
```

## 🧪 开发与测试

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

## 🗺 路线图

- [ ] 截止日期与到期提醒
- [ ] `--sort created|priority` 排序切换
- [ ] 与 pomo 联动:对某条待办直接开番茄钟

## 📄 许可证

[MIT](LICENSE) —— 可自由使用、修改与分发。

---

*同系列项目:[PyToolBox](https://github.com/JAKE1266/py-toolbox) 多功能工具箱 · [CashBook](https://github.com/JAKE1266/cashbook) 命令行记账本 · [gitdash](https://github.com/JAKE1266/gitdash) Git 终端仪表盘 · [DevBox](https://github.com/JAKE1266/devbox) 前端开发工具箱 · [csvq](https://github.com/JAKE1266/csvq) SQL 查 CSV · [cjktable](https://github.com/JAKE1266/cjktable) CJK 排版微库 · [duviz](https://github.com/JAKE1266/duviz) 磁盘占用可视化 · [httpoke](https://github.com/JAKE1266/httpoke) HTTP 调试工具 · [mdown](https://github.com/JAKE1266/mdown) Markdown→HTML · [msite](https://github.com/JAKE1266/msite) 静态文档站 · [crony](https://github.com/JAKE1266/crony) cron 表达式解析 · [pomo](https://github.com/JAKE1266/pomo) 番茄钟 · [termplot](https://github.com/JAKE1266/termplot) 终端数据图表 · [filewatch](https://github.com/JAKE1266/filewatch) 目录变更监控 · [packpeek](https://github.com/JAKE1266/packpeek) 压缩包检查与安全解压 · [statline](https://github.com/JAKE1266/statline) 统计摘要 · [difftool](https://github.com/JAKE1266/difftool) 文本差异 · [wordfreq](https://github.com/JAKE1266/wordfreq) 词频统计 · [hexview](https://github.com/JAKE1266/hexview) 十六进制查看器 · [envcheck](https://github.com/JAKE1266/envcheck) .env 校验 · [ipcalc](https://github.com/JAKE1266/ipcalc) 子网计算器 · [quickjournal](https://github.com/JAKE1266/quickjournal) 速记日志 · [csv2md](https://github.com/JAKE1266/csv2md) CSV→Markdown · [namecase](https://github.com/JAKE1266/namecase) 命名风格转换 · [dirsinc](https://github.com/JAKE1266/dirsinc) 目录增量同步 · [stopwatch](https://github.com/JAKE1266/stopwatch) 正计时秒表 · [wordwrap](https://github.com/JAKE1266/wordwrap) 按显示宽度换行 · [mdtoc](https://github.com/JAKE1266/mdtoc) Markdown 目录生成 · [checksum](https://github.com/JAKE1266/checksum) 批量校验和 · [gitignore-gen](https://github.com/JAKE1266/gitignore-gen) .gitignore 模板 · [filefind](https://github.com/JAKE1266/filefind) 文件搜索 · [filedupe](https://github.com/JAKE1266/filedupe) 重复文件查找 · [passgen](https://github.com/JAKE1266/passgen) 密码/口令生成 · [logparse](https://github.com/JAKE1266/logparse) 访问日志分析 · [batchrename](https://github.com/JAKE1266/batchrename) 批量重命名 · [srttool](https://github.com/JAKE1266/srttool) SRT 字幕工具 · [unitconv](https://github.com/JAKE1266/unitconv) 单位换算 · [csvlint](https://github.com/JAKE1266/csvlint) CSV 数据校验 · [datecalc](https://github.com/JAKE1266/datecalc) 日期计算 · [jsonfmt](https://github.com/JAKE1266/jsonfmt) JSON 格式化 · [colortool](https://github.com/JAKE1266/colortool) 颜色换算与对比度 · [codec](https://github.com/JAKE1266/codec) 编解码工具 · [emoji](https://github.com/JAKE1266/emoji) emoji 处理*
