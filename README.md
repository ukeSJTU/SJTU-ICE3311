# er-ba-models

Assignment 2：ER 随机网络与 BA 无标度网络。

Python 3.12 + uv。网络生成、优先连接抽样、聚集系数、度分布、BFS 和力导向布局均为手写实现，不依赖 NetworkX。

## 安装与运行

从课程工作区进入本次作业目录：

```bash
cd assignment-2
uv sync --locked
uv run er-ba-models
```

程序默认将网络数据、统计结果和图片生成到 `results/`，该目录不纳入版本管理。可以指定其他输出目录：

```bash
uv run er-ba-models --output /path/to/results
```

## 测试与检查

```bash
uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run ty check
```

完整验证（包含 ty 类型检查、测试覆盖率和两次独立运行的一致性检查）：

```bash
uv run python scripts/validate.py
```

## 代码结构

```text
src/er_ba_models/
  models.py          ER、BA、加权无放回抽样与图校验
  metrics.py         度分布、聚集系数、BFS 与统计汇总
  visualization.py   力导向布局、网络可视化与度分布图
  experiment.py      参数、命令入口及 CSV/JSON 导出
 tests/              已知答案、边界、结构与端到端测试
 scripts/validate.py 完整验证入口
 pyproject.toml      uv 项目配置
 uv.lock             依赖锁定
```

## 固定参数

- 两种网络均为 500 个节点的无向、无权简单图。
- ER：`p=6/499`，期望平均度为 6；实际平均度允许随机波动。
- BA：以完全图 `K7` 初始化，每个新节点按旧节点度加权，无放回连接 3 个旧节点；最终 1500 条边，实际平均度为 6。
- ER、BA 模型随机种子分别为 3311、3312，绘图随机数流独立。
- 网络聚集系数采用全部节点局部系数的平均，度小于 2 的节点取 0；全局传递性单独计算。
- 不连通图的全体节点对平均距离在 JSON 中以 `null` 表示，另存可达节点对平均距离。

Git 仓库与 Python 虚拟环境均位于本目录。原始课程讲义位于上一级目录，不修改、不纳入本作业仓库。
