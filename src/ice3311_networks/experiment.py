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

from ice3311_networks.metrics import NetworkStatistics, measure_network
from ice3311_networks.models import Graph, generate_ba, generate_er
from ice3311_networks.visualization import save_degree_figure, save_network_figure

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
