"""Check the self-written layout without a graph visualization package."""

import numpy as np
import pytest

from ice3311_networks.visualization import force_layout


@pytest.mark.parametrize("graph", [[set()], [set(), set()], [{1}, {0, 2}, {1}]])
def test_layout_is_finite_reproducible_and_does_not_mutate_graph(graph):
    original = [neighbors.copy() for neighbors in graph]
    first = force_layout(graph, seed=9, iterations=5)
    second = force_layout(graph, seed=9, iterations=5)
    assert first.shape == (len(graph), 2)
    assert np.isfinite(first).all()
    assert np.max(np.abs(first)) <= 1.0
    np.testing.assert_array_equal(first, second)
    assert graph == original


@pytest.mark.parametrize("graph,iterations", [([], 3), ([set()], 0)])
def test_layout_rejects_empty_graph_or_invalid_iterations(graph, iterations):
    with pytest.raises(ValueError):
        force_layout(graph, seed=0, iterations=iterations)
