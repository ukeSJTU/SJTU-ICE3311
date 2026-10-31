# 智能物联网：ER 与 BA 网络编程作业

使用 Python 手写网络生成、聚集系数、度分布及 BFS，不依赖 NetworkX。
原始课程讲义保留在根目录，不纳入 Git。

## 环境与运行

需要 uv；项目固定使用 Python 3.12，依赖版本记录在 `uv.lock`。

```bash
uv sync --locked
uv run ice3311-networks
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run python scripts/build_report.py
```

报告导出额外需要系统安装 Pandoc、Typst，以及可用的中文字体。
具体文件说明、实验参数和报告入口将在完成实验后补充。
