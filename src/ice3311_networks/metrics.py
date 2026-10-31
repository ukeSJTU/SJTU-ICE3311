"""Handwritten degree, clustering, component and shortest-path statistics."""

from collections import deque
from dataclasses import dataclass

from ice3311_networks.models import Graph, validate_graph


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
