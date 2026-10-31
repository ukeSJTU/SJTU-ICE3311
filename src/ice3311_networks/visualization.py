"""Drawing only: handwritten force layout and empirical degree plots."""

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # Run on servers or terminals without a display.

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.collections import LineCollection
from matplotlib.ticker import MaxNLocator, NullFormatter

from ice3311_networks.metrics import NetworkStatistics
from ice3311_networks.models import Graph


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
