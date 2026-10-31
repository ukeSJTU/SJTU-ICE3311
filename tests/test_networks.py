"""Known-answer tests and invariants without any network-analysis library."""

import ast
import json
import math
from dataclasses import asdict
from pathlib import Path
from random import Random

import pytest

from ice3311_networks.experiment import check_statistics, export_graph
from ice3311_networks.metrics import (
    bfs_distances,
    clustering_coefficients,
    degree_distribution,
    measure_network,
)
from ice3311_networks.models import (
    generate_ba,
    generate_er,
    validate_graph,
    weighted_targets,
)


def test_lecture_example_distinguishes_clustering_definitions():
    # First lecture, PDF p.62: triangle 0-1-2 plus a leaf 3 on node 1.
    graph = [{1, 2}, {0, 2, 3}, {0, 1}, {1}]
    stats = measure_network(graph)
    assert stats.local_clustering == pytest.approx([1, 1 / 3, 1, 0])
    assert stats.mean_clustering == pytest.approx(7 / 12)
    assert stats.transitivity == pytest.approx(3 / 5)
    assert stats.triangle_count == 1
    # The slide prints 3/4 for definition 2, but its drawing has FIVE triples.
    # Degree sequence [2,3,2,1] gives 1+3+1+0=5, not 4.
    assert stats.mean_clustering != stats.transitivity


@pytest.mark.parametrize("n", [1, 2, 7])
def test_er_empty_and_complete(n):
    empty = generate_er(n, 0.0, Random(0))
    complete = generate_er(n, 1.0, Random(0))
    assert all(not ns for ns in empty)
    assert sum(map(len, complete)) == n * (n - 1)
    validate_graph(empty)
    validate_graph(complete)
    if n > 2:
        assert measure_network(complete).mean_clustering == 1.0


@pytest.mark.parametrize("n,p", [(0, 0.5), (2, -0.1), (2, 1.1), (2, float("nan"))])
def test_er_rejects_invalid_parameters(n, p):
    with pytest.raises(ValueError):
        generate_er(n, p, Random(0))


def test_er_visits_each_unordered_pair_once():
    # Independent reconstruction from the same primitive RNG stream.
    n, p = 8, 0.3
    rng = Random(19)
    expected = {(i, j) for i in range(n) for j in range(i + 1, n) if rng.random() < p}
    graph = generate_er(n, p, Random(19))
    actual = {(i, j) for i, ns in enumerate(graph) for j in ns if i < j}
    assert actual == expected


def test_er_ensemble_matches_binomial_edge_expectation():
    n, p, repetitions = 40, 0.15, 100
    edges = [sum(map(len, generate_er(n, p, Random(seed)))) / 2 for seed in range(repetitions)]
    expected = math.comb(n, 2) * p
    standard_error = math.sqrt(math.comb(n, 2) * p * (1 - p) / repetitions)
    assert abs(sum(edges) / repetitions - expected) < 4 * standard_error


@pytest.mark.parametrize("n,m,m0", [(10, 1, 2), (30, 3, 4), (500, 3, 7)])
def test_ba_edge_count_seed_and_arrival_degree(n, m, m0):
    graph = generate_ba(n, m, m0, Random(3312))
    validate_graph(graph)
    assert sum(map(len, graph)) // 2 == math.comb(m0, 2) + m * (n - m0)
    assert all(j in graph[i] for i in range(m0) for j in range(i + 1, m0))
    assert all(sum(j < i for j in graph[i]) == m for i in range(m0, n))
    assert all(len(neighbors) >= m for neighbors in graph)
    if n == 500:
        assert sum(map(len, graph)) / n == 6.0


@pytest.mark.parametrize("n,m,m0", [(10, 0, 3), (10, 3, 3), (2, 1, 3)])
def test_ba_rejects_invalid_parameters(n, m, m0):
    with pytest.raises(ValueError):
        generate_ba(n, m, m0, Random(0))


def test_weighted_sampling_is_not_uniform_and_does_not_replace():
    rng = Random(77)
    high_degree_draws = sum(weighted_targets([1, 9], 1, rng) == [1] for _ in range(10000))
    assert 8800 < high_degree_draws < 9200
    for _ in range(100):
        targets = weighted_targets([0, 1, 5, 9], 3, rng)
        assert len(set(targets)) == 3
        assert set(targets) == {1, 2, 3}
    original = [1, 2, 3]
    weighted_targets(original, 2, rng)
    assert original == [1, 2, 3]


@pytest.mark.parametrize("weights,m", [([0, 0], 1), ([1, -1], 1), ([1, 0], 2)])
def test_weighted_sampling_rejects_invalid_weights(weights, m):
    with pytest.raises(ValueError):
        weighted_targets(weights, m, Random(0))


def test_disconnected_graph_and_bfs_distance_conventions():
    graph = [{1}, {0, 2}, {1}, set()]
    assert bfs_distances(graph, 0) == [0, 1, 2, -1]
    stats = measure_network(graph)
    assert stats.component_sizes == [3, 1]
    assert stats.reachable_pairs == 3
    assert stats.reachable_mean_distance == pytest.approx(4 / 3)
    assert stats.all_pairs_mean_distance is None
    assert stats.mean_clustering == 0.0
    assert stats.transitivity == 0.0
    assert json.loads(json.dumps(asdict(stats), allow_nan=False))["all_pairs_mean_distance"] is None


def test_singleton_and_connected_path():
    singleton = measure_network([set()])
    assert singleton.all_pairs_mean_distance is None
    assert singleton.reachable_mean_distance is None
    path = measure_network([{1}, {0, 2}, {1}])
    assert path.all_pairs_mean_distance == pytest.approx(4 / 3)
    with pytest.raises(ValueError):
        bfs_distances([{1}, {0}], 2)


@pytest.mark.parametrize("graph", [[], [{0}], [{1}, set()], [{2}, set()], [{-1}]])
def test_invalid_graphs_are_rejected(graph):
    with pytest.raises(ValueError):
        validate_graph(graph)


def test_degree_distribution_zero_bins_and_normalization():
    counts, probabilities = degree_distribution([0, 1, 1, 3])
    assert counts == {0: 1, 1: 2, 2: 0, 3: 1}
    assert probabilities == {0: 0.25, 1: 0.5, 2: 0.0, 3: 0.25}
    for invalid in [[], [-1]]:
        with pytest.raises(ValueError):
            degree_distribution(invalid)


def test_triangle_free_cycle():
    local, triangles, transitivity = clustering_coefficients([{1, 3}, {0, 2}, {1, 3}, {0, 2}])
    assert local == [0.0] * 4
    assert triangles == 0
    assert transitivity == 0.0


def test_generators_are_reproducible():
    assert generate_er(20, 0.3, Random(3311)) == generate_er(20, 0.3, Random(3311))
    assert generate_ba(20, 3, 7, Random(3312)) == generate_ba(20, 3, 7, Random(3312))


def test_csv_exports_and_sanity_checks(tmp_path):
    graph = [{1, 2}, {0, 2}, {0, 1}]
    stats = measure_network(graph)
    check_statistics(stats)
    export_graph("toy", graph, stats, tmp_path)
    assert (tmp_path / "toy_edges.csv").read_text().splitlines() == [
        "source,target",
        "0,1",
        "0,2",
        "1,2",
    ]
    assert len((tmp_path / "toy_nodes.csv").read_text().splitlines()) == 4


def test_runtime_imports_have_no_network_library():
    root = Path(__file__).resolve().parents[1] / "src" / "ice3311_networks"
    forbidden = {"networkx", "igraph", "graph_tool", "scipy"}
    for path in root.glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            if isinstance(node, ast.Import):
                assert all(alias.name.split(".")[0] not in forbidden for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                assert (node.module or "").split(".")[0] not in forbidden
