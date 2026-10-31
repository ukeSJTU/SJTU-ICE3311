"""End-to-end export checks and defensive consistency checks."""

import csv
import hashlib
import json
from dataclasses import replace
from pathlib import Path

import pytest
from PIL import Image

from ice3311_networks.experiment import check_statistics, main
from ice3311_networks.metrics import measure_network


@pytest.mark.parametrize(
    "changes",
    [
        {"edge_count": 99},
        {"degree_probabilities": {1: 0.5}},
        {"local_clustering": [2.0, 0.0]},
        {"component_sizes": [99]},
    ],
)
def test_defensive_checks_detect_corruption(changes):
    valid = measure_network([{1}, {0}])
    with pytest.raises(RuntimeError):
        check_statistics(replace(valid, **changes))


def test_full_cli_writes_correct_graphs_figures_and_provenance(tmp_path, monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["ice3311-networks", "--output", str(tmp_path)])
    main()
    result = json.loads((tmp_path / "results.json").read_text())
    assert "ER: N=500" in capsys.readouterr().out
    assert result["parameters"]["er_p"] == 6 / 499
    assert result["networks"]["BA"]["mean_degree"] == 6.0
    for name, stats in result["networks"].items():
        graph = [set() for _ in range(500)]
        with (tmp_path / f"{name.lower()}_edges.csv").open() as handle:
            rows = list(csv.DictReader(handle))
        assert len(rows) == stats["edge_count"]
        assert len({(row["source"], row["target"]) for row in rows}) == len(rows)
        for row in rows:
            i, j = int(row["source"]), int(row["target"])
            assert i < j
            graph[i].add(j)
            graph[j].add(i)
        reconstructed = measure_network(graph)
        assert reconstructed.degrees == stats["degrees"]
        assert reconstructed.mean_clustering == stats["mean_clustering"]
        assert reconstructed.component_sizes == stats["component_sizes"]
        assert len((tmp_path / f"{name.lower()}_nodes.csv").read_text().splitlines()) == 501
        assert len((tmp_path / f"{name.lower()}_layout.csv").read_text().splitlines()) == 501
    for filename in ["network_comparison.png", "degree_distribution.png"]:
        with Image.open(tmp_path / filename) as image:
            assert image.width >= 3000
            image.verify()
    source = Path(__file__).resolve().parents[1] / "src" / "ice3311_networks"
    for filename, expected_hash in result["source_sha256"].items():
        assert hashlib.sha256((source / filename).read_bytes()).hexdigest() == expected_hash
