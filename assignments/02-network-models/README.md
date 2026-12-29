# ER 随机网络与 BA 无标度网络的生成及结构特征分析

姓名：吕明熹　　学号：523030910081

## 1. 实验目的

本实验通过 Python 编程生成 ER 随机网络和 BA 无标度网络，两类网络均设置为 500 个节点，目标平均度为 6。在此基础上，绘制网络结构图，计算聚集系数，并统计和绘制度分布，比较随机连边与择优连接两种机制形成的网络有何不同。

## 2. 模型原理与程序实现

### 2.1 ER 随机网络

ER 模型 $G(N,p)$ 包含 $N$ 个节点，每对不同节点以概率 $p$ 独立连边。本实验采用无向简单图，不允许自环和重边。

根据讲义中的平均度公式：

$$
\langle k\rangle=p(N-1)
$$

设置：

$$
N=500,\qquad p=\frac{6}{499}\approx0.01202405
$$

生成算法如下：

1. 初始化 500 个节点，每个节点的邻居集合为空；
2. 遍历所有节点对 $(i,j)$，其中 $0\le i<j<N$；
3. 对每个节点对生成随机数 $r\in[0,1)$；
4. 若 $r<p$，则添加无向边 $(i,j)$，同时更新两个端点的邻居集合。

每个无序节点对只判断一次，因此不会生成自环或重复边。对应实现为 `models.py` 中的 `generate_er` 函数。

ER 网络的理论度分布为二项分布：

$$
P_{\mathrm{ER}}(k)=\binom{N-1}{k}p^k(1-p)^{N-1-k}
$$

在节点数较大、连边概率较小时，可近似为泊松分布：

$$
P_{\mathrm{ER}}(k)\approx\frac{\langle k\rangle^k}{k!}e^{-\langle k\rangle}
$$

程序在度分布图中叠加二项分布理论曲线，作为实验结果的对照。

### 2.2 BA 无标度网络

BA 模型通过“增长”和“择优连接”两个机制构建网络：

- **增长**：每一步加入一个新节点，并将其连接到已有节点；
- **择优连接**：已有节点的度越大，被新节点选中的概率越高。

择优连接的基本概率为：

$$
\Pi(i)=\frac{k_i}{\sum_j k_j}
$$

其中，$k_i$ 为已有节点 $i$ 的度。

本实验以包含 7 个节点的完全图 $K_7$ 为初始网络，每个新节点与 3 个不同的已有节点相连，直至网络达到 500 个节点。相应参数为：

$$
m_0=7,\qquad m=3,\qquad N=500
$$

最终边数与平均度为：

$$
M=\binom{7}{2}+3(500-7)=1500,\qquad
\langle k\rangle=\frac{2M}{N}=6
$$

对应实现为 `models.py` 中的 `generate_ba` 和 `weighted_targets` 函数。具体流程如下：

1. 构建初始完全图，并记录各节点的度；
2. 加入一个新节点，读取当前已有节点的度数作为抽样权重；
3. 在总权重范围内生成随机整数，通过累积权重确定目标节点；
4. 将已选节点的抽样权重置零，再从剩余节点中抽取，直至得到 3 个不同目标；
5. 添加这 3 条无向边并更新度数，重复上述过程。

该方法采用按度加权的无放回抽样，避免新节点向同一已有节点重复连边。

BA 网络的大网络极限理论度分布为：

$$
P_{\mathrm{BA}}(k)=\frac{2m(m+1)}{k(k+1)(k+2)},\qquad k\ge m
$$

当 $m=3$ 时：

$$
P_{\mathrm{BA}}(k)=\frac{24}{k(k+1)(k+2)}\sim k^{-3}
$$

程序将这一理论分布绘制为 BA 双对数度分布图中的参考曲线。

### 2.3 网络存储与基本统计

网络使用邻接集合结构 `list[set[int]]` 存储。列表下标表示节点编号，每个集合保存该节点的所有邻居。对于无向边 $(i,j)$，同时将 $j$ 加入节点 $i$ 的邻居集合，将 $i$ 加入节点 $j$ 的邻居集合。

设节点 $i$ 的邻居集合为 $\Gamma(i)$，则：

$$
k_i=|\Gamma(i)|,\qquad
M=\frac{1}{2}\sum_{i=1}^{N}k_i,\qquad
\langle k\rangle=\frac{1}{N}\sum_{i=1}^{N}k_i=\frac{2M}{N}
$$

集合结构能够直接判断两个节点是否相邻，便于后续统计邻居之间的连边数量。

### 2.4 聚集系数计算

按照讲义中“所有节点聚集系数的平均”这一定义，计算网络聚集系数。

对于节点 $i$，设其度为 $k_i$，邻居之间实际存在的边数为 $e_i$，则局部聚集系数为：

$$
C_i=
\begin{cases}
\dfrac{2e_i}{k_i(k_i-1)}, & k_i\ge2\\
0, & k_i<2
\end{cases}
$$

网络聚集系数为：

$$
C=\frac{1}{N}\sum_{i=1}^{N}C_i
$$

程序对每个节点执行以下步骤：

1. 取得其邻居列表，并计算邻居数量 $k_i$；
2. 遍历邻居中的所有无序节点对；
3. 判断每对邻居之间是否存在边，累加得到 $e_i$；
4. 计算 $C_i$，最后对所有节点取平均。

对于度小于 2 的节点，局部聚集系数取 0，并计入网络平均值。该部分由 `metrics.py` 中的 `clustering_coefficients` 函数实现。

程序还统计三角形数量及全局传递性，作为辅助指标。设三角形数量为 $\Delta$，则：

$$
T=\frac{3\Delta}{\sum_i\binom{k_i}{2}}
$$

每个三角形会分别出现在其三个顶点的邻居连边统计中，因此将所有节点的 $e_i$ 求和后除以 3，即可得到 $\Delta$。本报告中的“网络聚集系数 $C$”均指局部聚集系数的算术平均，全局传递性单独记为 $T$。

### 2.5 度分布计算与绘图

设度为 $k$ 的节点数量为 $n_k$，则经验度分布为：

$$
P(k)=\frac{n_k}{N}
$$

程序逐个统计节点度数，将各度值的出现次数除以总节点数，得到归一化的度分布。没有节点出现的度值也保留，概率记为 0。对应实现为 `metrics.py` 中的 `degree_distribution` 函数。

绘图包括：

1. ER 度分布柱状图及二项分布理论曲线；
2. BA 度分布柱状图；
3. BA 双对数度分布散点图及理论参考曲线。

双对数图仅绘制 $k>0$ 且 $P(k)>0$ 的数据点。

网络可视化采用自行实现的力导向布局，通过节点间斥力和边的引力迭代调整坐标。布局只用于展示，不改变边与节点的连接关系。节点面积与颜色随度数变化，便于观察高度节点。

### 2.6 实验参数与程序组织

| 参数 | ER 网络 | BA 网络 |
|---|---|---|
| 节点数 $N$ | 500 | 500 |
| 目标平均度 | 6 | 6 |
| 连边设置 | $p=6/499$ | 每个新增节点连接 $m=3$ 个已有节点 |
| 初始网络 | 500 个无边节点 | 完全图 $K_7$ |
| 网络生成随机种子 | 3311 | 3312 |
| 布局随机种子 | 3313 | 3314 |
| 布局迭代次数 | 180 | 180 |

网络生成与布局分别使用独立的随机数发生器，固定种子以便复现实验。

| 文件 | 主要功能 |
|---|---|
| `models.py` | 图结构检查、ER 生成、BA 生成、按度加权抽样 |
| `metrics.py` | 度分布、聚集系数、三角形等统计；另实现 BFS 连通性与距离计算 |
| `visualization.py` | 力导向布局、网络图和度分布图绘制 |
| `experiment.py` | 参数配置、实验调度、结果校验与文件导出 |

程序在计算过程中检查邻接关系对称性、节点编号合法性、自环、握手定理、度分布概率归一化及聚集系数取值范围，并校验 BA 网络的边数与平均度。导出的结果包含原始边表及逐节点统计，便于复核。

## 3. 实验结果与分析

### 3.1 网络可视化

![ER 随机网络与 BA 无标度网络可视化对比](results/network_comparison.png)

**图 1　ER 随机网络与 BA 无标度网络的结构对比。** 左侧为 ER 网络，右侧为 BA 网络；节点面积和颜色表示度数，颜色数值分别参照各子图的色条。

ER 网络中的节点大小较为接近，高度节点与其他节点的差异相对有限，整体连接结构较为均匀。BA 网络中则可以观察到少数面积较大、颜色较亮的节点，它们连接了较多邻居，形成明显的枢纽节点。

统计结果显示，ER 网络最大度为 17，BA 网络最大度为 62。BA 最大度约为其平均度的 10.3 倍，表明少数节点具有显著高于一般节点的连接能力。这与择优连接机制一致：较高度节点更容易获得新连接，从而形成连接数量不均衡的网络结构。

### 3.2 网络聚集系数与基本统计

本次运行得到的主要统计结果如下。

| 指标 | ER 随机网络 | BA 无标度网络 |
|---|---:|---:|
| 节点数 $N$ | 500 | 500 |
| 边数 $M$ | 1495 | 1500 |
| 平均度 $\langle k\rangle$ | 5.98 | 6.00 |
| 网络聚集系数 $C$ | 0.01214912 | 0.05561323 |
| 全局传递性 $T$ | 0.01211849 | 0.03727971 |
| 三角形数量 $\Delta$ | 36 | 220 |
| 最小度 | 0 | 3 |
| 最大度 | 17 | 62 |

ER 网络的聚集系数为 0.01214912，与连边概率 $p\approx0.01202405$ 接近。这与 ER 模型的独立连边机制一致：一个节点的两个邻居之间是否相连，仍由相同的连边概率决定。

BA 网络的聚集系数为 0.05561323，本次实验中高于 ER 网络。BA 网络包含 220 个三角形，而 ER 网络包含 36 个，表明二者在邻居间连边及局部闭合结构方面存在明显差异。

两类网络的节点数相同、平均度接近，但聚集系数、三角形数量和最大度仍有较大区别。因此，平均度只能描述总体连接数量，不能单独反映网络的局部组织方式与节点间的连接差异。

### 3.3 度分布对比

![ER 与 BA 网络的度分布及 BA 双对数视图](results/degree_distribution.png)

**图 2　两类网络的度分布。** 左图为 ER 经验度分布与二项分布理论曲线，中图为 BA 经验度分布，右图为 BA 双对数视图及理论参考曲线。

#### 3.3.1 ER 网络度分布

ER 网络的度分布主要集中在平均度附近，呈现单峰形态。本次样本中，度为 5 的节点有 96 个，度为 6 的节点有 80 个，度为 7 的节点有 71 个，合计占全部节点的 49.4%。

图中经验分布与二项分布理论曲线的整体形态相符：平均度附近的节点最多，度过小或过大的节点数量较少。这反映了 ER 网络中各节点具有相同的连边机会，节点之间的度差异相对有限。

#### 3.3.2 BA 网络度分布

BA 网络中低度节点占比较高，度增大时节点数量总体减少，同时保留少量高度节点，形成明显长尾。本次度为 3 的节点有 181 个，占 36.2%；度为 4 的节点有 121 个，占 24.2%。两类节点合计占 60.4%，而最高度达到 62。

这一分布与 BA 模型的生成机制相对应：新节点加入时具有 3 条边；随着网络增长，部分已有节点持续通过择优连接获得新边，逐步形成少数枢纽节点与多数低度节点并存的结构。

在双对数视图中，经验分布总体随度增大而下降，体现出长尾特征。图中虚线为 $m=3$ 时的理论参考分布，其尾部满足 $P(k)\sim k^{-3}$，用于对照 BA 模型的理论衰减趋势。

#### 3.3.3 两类模型的结构差异

| 比较方面 | ER 随机网络 | BA 无标度网络 |
|---|---|---|
| 网络生成机制 | 各节点对独立随机连边 | 增长与择优连接 |
| 度分布形态 | 集中于平均度附近，呈单峰 | 低度节点多，具有长尾 |
| 节点连接差异 | 相对较小 | 较大，存在明显枢纽节点 |
| 本次网络聚集系数 | 0.01214912 | 0.05561323 |

由此可见，网络连接规则不仅决定边的形成方式，也影响最终的度分布和局部结构。ER 的均匀随机连接形成相对集中的度分布，BA 的择优连接则使连接向部分节点集中，形成更强的度异质性。

## 4. 实验总结

本实验使用 Python 自行实现了 ER 随机网络与 BA 无标度网络的生成算法，并完成了规模为 500、目标平均度为 6 的网络构建、可视化、聚集系数计算及度分布绘制。

实验结果表明，ER 网络的度分布集中在平均度附近，聚集系数与连边概率接近；BA 网络中多数节点具有较低的度，同时存在少数高度枢纽节点，呈现明显的长尾度分布。本次 BA 网络的聚集系数和三角形数量均高于 ER 网络。

通过对比可以看出，即使节点规模和平均度接近，不同的网络生成机制仍会产生显著不同的结构特征。度分布与聚集系数能够分别从节点连接差异和邻居间局部闭合程度两个角度，对网络结构进行补充描述。

## 5. 附录

### 5.1 运行环境与运行方法

本次实验环境如下：

| 软件 | 版本 |
|---|---|
| Python | 3.12.14 |
| NumPy | 2.5.4 |
| Matplotlib | 3.11.2 |

在已安装 uv 的环境中，进入项目目录后运行：

```bash
cd assignments/02-network-models
uv sync --frozen
uv run er-ba-models --output results
```

也可以使用同一环境中的 Python 模块入口：

```bash
uv run python -m er_ba_models.experiment --output results
```

终端输出的主要统计为：

```text
ER: N=500, M=1495, <k>=5.980000, C=0.01214912, transitivity=0.01211849
BA: N=500, M=1500, <k>=6.000000, C=0.05561323, transitivity=0.03727971
```

所有结果保存至指定输出目录，默认目录为 `results/`：

| 输出文件 | 内容 |
|---|---|
| `network_comparison.png` | 两类网络的可视化对比 |
| `degree_distribution.png` | ER、BA 度分布及 BA 双对数视图 |
| `results.json` | 模型参数、软件版本、源码校验值和完整统计结果 |
| `er_edges.csv`、`ba_edges.csv` | 网络边表 |
| `er_nodes.csv`、`ba_nodes.csv` | 各节点的度与局部聚集系数 |
| `er_degree_distribution.csv`、`ba_degree_distribution.csv` | 各度值的节点数量及概率 |
| `er_layout.csv`、`ba_layout.csv` | 绘图使用的节点坐标 |

`results/` 为自动生成目录，未纳入版本管理；首次获取项目后运行上述命令即可生成图表与数据。

### 5.2 完整源代码

以下按源文件列出完整程序。各文件保存于 `src/er_ba_models/`，保留模块结构即可运行。正文与源码附录由同一 Markdown 文档统一排版并导出 PDF。

#### 5.2.1 网络模型：`models.py`

```python
"""Simple undirected graphs and handwritten ER / BA generators.

Only Python's basic pseudorandom-number generator is used for sampling.
"""

from random import Random

# Each edge {i, j} appears twice: j in graph[i] and i in graph[j].
type Graph = list[set[int]]


def validate_graph(graph: Graph) -> None:
    """Reject empty graphs, self-loops, invalid endpoints and asymmetric edges."""
    if not graph:
        raise ValueError("A graph must contain at least one node.")
    n = len(graph)
    for i, neighbors in enumerate(graph):
        for j in neighbors:
            if not isinstance(j, int) or not 0 <= j < n or i == j:
                raise ValueError("Endpoints must be distinct valid node indices.")
            if i not in graph[j]:
                raise ValueError("An undirected graph must have symmetric adjacency.")


def generate_er(n: int, p: float, rng: Random) -> Graph:
    """Sample G(n,p): test each unordered pair once, independently.

    Expected mean degree is (n-1)*p; the realized edge count is not fixed.
    Time O(n^2); storage O(n+M).
    """
    if n < 1 or not 0.0 <= p <= 1.0:
        raise ValueError("Require n >= 1 and 0 <= p <= 1.")
    graph: Graph = [set() for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                graph[i].add(j)
                graph[j].add(i)
    return graph


def weighted_targets(degrees: list[int], m: int, rng: Random) -> list[int]:
    """Draw m distinct indices with degree-proportional weights.

    A roulette-wheel draw uses an integer ticket in [1, total weight].
    Selected indices receive zero weight. Degrees are a frozen snapshot,
    taken before the new node arrives. No graph-library sampler is used.
    """
    if any(k < 0 for k in degrees) or not 1 <= m <= sum(k > 0 for k in degrees):
        raise ValueError("Need nonnegative weights and m positive-weight targets.")
    weights = degrees.copy()
    total = sum(weights)
    targets: list[int] = []
    for _ in range(m):
        ticket = rng.randint(1, total)
        cumulative = 0
        for node, weight in enumerate(weights):
            cumulative += weight
            if ticket <= cumulative:
                targets.append(node)
                total -= weight
                weights[node] = 0
                break
    return targets


def generate_ba(n: int, m: int, m0: int, rng: Random) -> Graph:
    """Grow a BA graph from the complete seed K_m0.

    Each arriving node attaches to m distinct old nodes. For this task,
    m=3 and m0=7 give M=21+3*(500-7)=1500, hence mean degree exactly 6.
    Time O(m*n^2) for the transparent linear-search sampler.
    """
    if not 1 <= m < m0 <= n:
        raise ValueError("Require 1 <= m < m0 <= n.")
    graph: Graph = [set() for _ in range(n)]
    degrees = [0] * n
    for i in range(m0):
        for j in range(i + 1, m0):
            graph[i].add(j)
            graph[j].add(i)
            degrees[i] += 1
            degrees[j] += 1
    for new_node in range(m0, n):
        targets = weighted_targets(degrees[:new_node], m, rng)
        for old_node in targets:
            graph[new_node].add(old_node)
            graph[old_node].add(new_node)
            degrees[new_node] += 1
            degrees[old_node] += 1
    return graph
```

#### 5.2.2 指标计算：`metrics.py`

```python
"""Handwritten degree, clustering, component and shortest-path statistics."""

from collections import deque
from dataclasses import dataclass

from er_ba_models.models import Graph, validate_graph


@dataclass(frozen=True)
class NetworkStatistics:
    """JSON-friendly measurements; None denotes infinite all-pairs distance."""

    node_count: int
    edge_count: int
    mean_degree: float
    degrees: list[int]
    degree_counts: dict[int, int]
    degree_probabilities: dict[int, float]
    local_clustering: list[float]
    mean_clustering: float
    transitivity: float
    triangle_count: int
    component_sizes: list[int]
    reachable_pairs: int
    reachable_mean_distance: float | None
    all_pairs_mean_distance: float | None


def degree_distribution(degrees: list[int]) -> tuple[dict[int, int], dict[int, float]]:
    """Count n_k explicitly and return P(k)=n_k/N, including empty bins."""
    if not degrees or any(k < 0 for k in degrees):
        raise ValueError("A nonempty list of nonnegative degrees is required.")
    counts = dict.fromkeys(range(max(degrees) + 1), 0)
    for degree in degrees:
        counts[degree] += 1
    probabilities = {k: count / len(degrees) for k, count in counts.items()}
    return counts, probabilities


def clustering_coefficients(graph: Graph) -> tuple[list[float], int, float]:
    """Enumerate unordered neighbor pairs, never call a clustering routine.

    Return local coefficients, triangle count, and global transitivity.
    Nodes with degree < 2 get coefficient 0 and remain in the network mean.
    Each triangle is counted at its three vertices. If no connected triple
    exists, transitivity is defined as 0. Time O(sum_i k_i^2).
    """
    local: list[float] = []
    triangle_incidents = 0
    connected_triples = 0
    for neighbors in graph:
        ordered = sorted(neighbors)
        degree = len(ordered)
        possible = degree * (degree - 1) // 2
        closed = 0
        for a in range(degree):
            for b in range(a + 1, degree):
                if ordered[b] in graph[ordered[a]]:
                    closed += 1
        local.append(closed / possible if possible else 0.0)
        triangle_incidents += closed
        connected_triples += possible
    triangles = triangle_incidents // 3
    transitivity = triangle_incidents / connected_triples if connected_triples else 0.0
    return local, triangles, transitivity


def bfs_distances(graph: Graph, source: int) -> list[int]:
    """Find unweighted shortest distances; -1 means unreachable, not zero."""
    if not 0 <= source < len(graph):
        raise ValueError("Source must be a valid node index.")
    distances = [-1] * len(graph)
    distances[source] = 0
    queue = deque([source])
    while queue:
        node = queue.popleft()
        for neighbor in sorted(graph[node]):
            if distances[neighbor] == -1:
                distances[neighbor] = distances[node] + 1
                queue.append(neighbor)
    return distances


def measure_network(graph: Graph) -> NetworkStatistics:
    """Validate and measure a graph, including optional BFS-based indicators.

    Visit all sources: O(N*(N+M)) graph traversal, plus neighbor ordering.
    Average distances count each unordered distinct pair exactly once.
    """
    validate_graph(graph)
    n = len(graph)
    degrees = [len(neighbors) for neighbors in graph]
    counts, probabilities = degree_distribution(degrees)
    local, triangles, transitivity = clustering_coefficients(graph)
    seen: set[int] = set()
    component_sizes: list[int] = []
    total_distance = 0
    reachable_pairs = 0
    for source in range(n):
        distances = bfs_distances(graph, source)
        if source not in seen:
            component = {i for i, distance in enumerate(distances) if distance >= 0}
            seen.update(component)
            component_sizes.append(len(component))
        for target in range(source + 1, n):
            if distances[target] >= 0:
                total_distance += distances[target]
                reachable_pairs += 1
    reachable_mean = total_distance / reachable_pairs if reachable_pairs else None
    # A single node has no distinct pair; its mean distance is undefined.
    all_pairs_mean = reachable_mean if len(component_sizes) == 1 else None
    return NetworkStatistics(
        node_count=n,
        edge_count=sum(degrees) // 2,
        mean_degree=sum(degrees) / n,
        degrees=degrees,
        degree_counts=counts,
        degree_probabilities=probabilities,
        local_clustering=local,
        mean_clustering=sum(local) / n,
        transitivity=transitivity,
        triangle_count=triangles,
        component_sizes=sorted(component_sizes, reverse=True),
        reachable_pairs=reachable_pairs,
        reachable_mean_distance=reachable_mean,
        all_pairs_mean_distance=all_pairs_mean,
    )
```

#### 5.2.3 可视化：`visualization.py`

```python
"""Drawing only: handwritten force layout and empirical degree plots."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Run on servers or terminals without a display.

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator, NullFormatter

from er_ba_models.metrics import NetworkStatistics
from er_ba_models.models import Graph


def force_layout(graph: Graph, seed: int, iterations: int = 180) -> np.ndarray:
    """A small Fruchterman-Reingold-style layout, not a graph generator.

    Pairwise repulsion and edge attraction affect coordinates only. Layout
    randomness is separate from model randomness. Cost O(iterations*N^2).
    """
    n = len(graph)
    if n == 0 or iterations < 1:
        raise ValueError("Need at least one node and one iteration.")
    positions = np.random.default_rng(seed).uniform(-1.0, 1.0, (n, 2))
    edges = np.array([(i, j) for i, ns in enumerate(graph) for j in sorted(ns) if i < j])
    ideal = math.sqrt(4.0 / n)
    for step in range(iterations):
        delta = positions[:, None, :] - positions[None, :, :]
        squared_distance = np.maximum(np.sum(delta * delta, axis=2), 1e-6)
        displacement = np.sum(delta * (ideal**2 / squared_distance)[:, :, None], axis=1)
        if edges.size:
            edge_delta = positions[edges[:, 0]] - positions[edges[:, 1]]
            lengths = np.linalg.norm(edge_delta, axis=1)
            attraction = edge_delta * (lengths / ideal)[:, None]
            np.add.at(displacement, edges[:, 0], -attraction)
            np.add.at(displacement, edges[:, 1], attraction)
        displacement -= 0.15 * positions  # Weak gravity retains isolated nodes.
        norms = np.maximum(np.linalg.norm(displacement, axis=1), 1e-9)
        temperature = 0.12 * (1.0 - step / iterations)
        positions += displacement / norms[:, None] * np.minimum(norms, temperature)[:, None]
        positions -= positions.mean(axis=0)
        # Bound the drawing area so an isolated node cannot shrink the main component.
        positions = np.clip(positions, -1.0, 1.0)
    return positions / max(np.max(np.abs(positions)).item(), 1e-9)


def save_network_figure(
    graphs: dict[str, Graph],
    statistics: dict[str, NetworkStatistics],
    output: Path,
    layout_seed: int,
) -> None:
    """Draw all nodes and edges; node area increases with degree."""
    fig, axes = plt.subplots(1, 2, figsize=(12, 6), constrained_layout=True)
    for index, (name, graph) in enumerate(graphs.items()):
        ax = axes[index]
        stats = statistics[name]
        positions = force_layout(graph, layout_seed + index)
        np.savetxt(output / f"{name.lower()}_layout.csv", positions, delimiter=",", header="x,y")
        segments = [positions[[i, j]] for i, ns in enumerate(graph) for j in sorted(ns) if i < j]
        ax.add_collection(LineCollection(segments, colors="#728196", linewidths=0.25, alpha=0.25))
        nodes = ax.scatter(
            positions[:, 0],
            positions[:, 1],
            s=7 + 1.8 * np.array(stats.degrees),
            c=stats.degrees,
            cmap="viridis",
            vmin=0,
            edgecolors="white",
            linewidths=0.18,
            zorder=2,
        )
        fig.colorbar(nodes, ax=ax, shrink=0.62, label="Degree")
        ax.set_title(
            f"{name}: N={stats.node_count}, M={stats.edge_count}\n"
            f"mean degree={stats.mean_degree:.3f}, C={stats.mean_clustering:.4f}"
        )
        ax.set_aspect("equal")
        ax.set_xlim(-1.1, 1.1)
        ax.set_ylim(-1.1, 1.1)
        ax.axis("off")
    fig.savefig(output / "network_comparison.png", dpi=300)
    plt.close(fig)


def save_degree_figure(statistics: dict[str, NetworkStatistics], output: Path, p: float) -> None:
    """Plot normalized empirical PMFs; theoretical curves are references only."""
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), constrained_layout=True)
    for ax, name, color in zip(axes[:2], ["ER", "BA"], ["#2374ab", "#b45c26"], strict=True):
        stats = statistics[name]
        k = list(stats.degree_probabilities)
        probability = np.array(list(stats.degree_probabilities.values()))
        ax.bar(k, probability, color=color, alpha=0.75, label="Empirical P(k)")
        if name == "ER":
            n = stats.node_count
            theory = [math.comb(n - 1, x) * p**x * (1 - p) ** (n - 1 - x) for x in k]
            ax.plot(k, theory, "o-", color="#d4483b", markersize=3, label="Binomial theory")
        ax.set(title=f"{name}: degree distribution", xlabel="Degree k", ylabel="P(k)")
        ax.legend(fontsize=8)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ba = statistics["BA"]
    positive = [(k, pk) for k, pk in ba.degree_probabilities.items() if k > 0 and pk > 0]
    axes[2].loglog(
        *zip(*positive, strict=True), "o", markersize=4, color="#b45c26", label="Empirical P(k)"
    )
    k_ref = np.arange(3, max(ba.degrees) + 1)
    # Large-network BA stationary PMF, for m=3; asymptotic tail is k^-3.
    axes[2].loglog(
        k_ref,
        24 / (k_ref * (k_ref + 1) * (k_ref + 2)),
        "--",
        color="#333333",
        label="BA m=3 reference",
    )
    axes[2].set(title="BA: log-log view", xlabel="Degree k (log)", ylabel="P(k) (log)")
    axes[2].legend(fontsize=8)
    axes[2].set_xticks([3, 10, 30], labels=["3", "10", "30"])
    axes[2].xaxis.set_minor_formatter(NullFormatter())
    for ax in axes:
        ax.grid(alpha=0.2, axis="y")
        ax.set_axisbelow(True)
    fig.savefig(output / "degree_distribution.png", dpi=300)
    plt.close(fig)
```

#### 5.2.4 实验入口：`experiment.py`

```python
"""Run the fixed coursework experiment and persist auditable results."""

import argparse
import csv
import hashlib
import json
import platform
from dataclasses import asdict
from importlib.metadata import version
from pathlib import Path
from random import Random

from er_ba_models.metrics import NetworkStatistics, measure_network
from er_ba_models.models import Graph, generate_ba, generate_er
from er_ba_models.visualization import save_degree_figure, save_network_figure

NODE_COUNT = 500
TARGET_MEAN_DEGREE = 6
ER_PROBABILITY = TARGET_MEAN_DEGREE / (NODE_COUNT - 1)
ER_SEED = 3311
BA_SEED = 3312
LAYOUT_SEED = 3313


def check_statistics(stats: NetworkStatistics) -> None:
    """Fail loudly if general graph identities or probability checks fail."""
    if sum(stats.degrees) != 2 * stats.edge_count:
        raise RuntimeError("Handshake identity failed.")
    if abs(sum(stats.degree_probabilities.values()) - 1.0) > 1e-12:
        raise RuntimeError("Degree probabilities are not normalized.")
    if not all(0.0 <= c <= 1.0 for c in stats.local_clustering):
        raise RuntimeError("A clustering coefficient is out of range.")
    if sum(stats.component_sizes) != stats.node_count:
        raise RuntimeError("Component sizes do not sum to the node count.")


def export_graph(name: str, graph: Graph, stats: NetworkStatistics, output: Path) -> None:
    """Write sorted edge and per-node measurements as UTF-8 CSV files."""
    with (output / f"{name.lower()}_edges.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["source", "target"])
        for i, neighbors in enumerate(graph):
            writer.writerows((i, j) for j in sorted(neighbors) if i < j)
    with (output / f"{name.lower()}_nodes.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["node", "degree", "local_clustering"])
        writer.writerows(
            (i, k, c)
            for i, (k, c) in enumerate(zip(stats.degrees, stats.local_clustering, strict=True))
        )
    with (output / f"{name.lower()}_degree_distribution.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(["degree", "count", "probability"])
        writer.writerows(
            (k, count, stats.degree_probabilities[k]) for k, count in stats.degree_counts.items()
        )


def run_experiment(output: Path) -> dict:
    """Generate once with predefined seeds, measure, verify, export and plot."""
    output.mkdir(parents=True, exist_ok=True)
    graphs = {
        "ER": generate_er(NODE_COUNT, ER_PROBABILITY, Random(ER_SEED)),
        "BA": generate_ba(NODE_COUNT, m=3, m0=7, rng=Random(BA_SEED)),
    }
    statistics = {name: measure_network(graph) for name, graph in graphs.items()}
    for name, stats in statistics.items():
        check_statistics(stats)
        export_graph(name, graphs[name], stats, output)
    if statistics["BA"].edge_count != 1500 or statistics["BA"].mean_degree != 6.0:
        raise RuntimeError("The finite BA seed correction failed.")
    save_network_figure(graphs, statistics, output, LAYOUT_SEED)
    save_degree_figure(statistics, output, ER_PROBABILITY)
    source_dir = Path(__file__).parent
    source_hashes = {
        path.name: hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(source_dir.glob("*.py"))
    }
    result = {
        "parameters": {
            "n": NODE_COUNT,
            "target_mean_degree": TARGET_MEAN_DEGREE,
            "er_p": ER_PROBABILITY,
            "er_seed": ER_SEED,
            "ba_seed": BA_SEED,
            "ba_m": 3,
            "ba_m0": 7,
            "layout_seed": LAYOUT_SEED,
            "layout_iterations": 180,
        },
        "environment": {
            "python": platform.python_version(),
            "numpy": version("numpy"),
            "matplotlib": version("matplotlib"),
        },
        "source_sha256": source_hashes,
        "networks": {name: asdict(stats) for name, stats in statistics.items()},
        "distance_convention": "null: no finite all-pairs mean (disconnected or no distinct pair)",
    }
    (output / "results.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    return result


def main() -> None:
    """Command-line entry point installed by uv."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output", type=Path, default=Path("results"), help="Output directory (default: results)"
    )
    args = parser.parse_args()
    result = run_experiment(args.output)
    for name, stats in result["networks"].items():
        print(
            f"{name}: N={stats['node_count']}, M={stats['edge_count']}, "
            f"<k>={stats['mean_degree']:.6f}, C={stats['mean_clustering']:.8f}, "
            f"transitivity={stats['transitivity']:.8f}"
        )
    print(f"Saved results to {args.output.resolve()}")


if __name__ == "__main__":
    main()
```
