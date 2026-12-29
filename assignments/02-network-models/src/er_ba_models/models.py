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
