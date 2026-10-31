"""Run all checks, the experiment, and an independent repeat-run comparison."""

import hashlib
import json
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    """Persist machine-readable evidence rather than manually entered claims."""
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    commands = [
        [sys.executable, "-m", "ruff", "check", "."],
        [sys.executable, "-m", "ruff", "format", "--check", "."],
        [
            sys.executable,
            "-m",
            "pytest",
            "--cov=ice3311_networks",
            "--cov-report=term-missing",
            "--cov-report=json:.cache/coverage.json",
            "--junitxml=results/test-results.xml",
        ],
        [sys.executable, "-m", "ice3311_networks.experiment"],
    ]
    with (output / "validation.log").open("w", encoding="utf-8") as log:
        for command in commands:
            print("$", " ".join(command[2:]), flush=True)
            completed = subprocess.run(
                command, cwd=ROOT, text=True, capture_output=True, check=False
            )
            log.write("$ " + " ".join(command[2:]) + "\n")
            log.write(completed.stdout + completed.stderr)
            log.flush()
            print(completed.stdout, end="")
            if completed.returncode:
                raise RuntimeError(f"Validation command failed: {command[2:]}\n{completed.stderr}")
        with tempfile.TemporaryDirectory(prefix="ice3311-repeat-") as temporary:
            repeated = Path(temporary)
            subprocess.run(
                [sys.executable, "-m", "ice3311_networks.experiment", "--output", str(repeated)],
                cwd=ROOT,
                text=True,
                check=True,
            )
            hashes = {}
            for path in sorted(repeated.iterdir()):
                original_hash = hashlib.sha256((output / path.name).read_bytes()).hexdigest()
                repeated_hash = hashlib.sha256(path.read_bytes()).hexdigest()
                if original_hash != repeated_hash:
                    raise RuntimeError(f"Repeat-run mismatch: {path.name}")
                hashes[path.name] = original_hash
            log.write(f"Repeat run: {len(hashes)} result files match byte for byte.\n")
    suites = ET.parse(output / "test-results.xml").getroot().findall("testsuite")
    try:
        coverage = json.loads((cache / "coverage.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError("Cannot read the generated coverage evidence.") from error
    summary = {
        "tests": sum(int(suite.attrib["tests"]) for suite in suites),
        "failures": sum(int(suite.attrib["failures"]) for suite in suites),
        "errors": sum(int(suite.attrib["errors"]) for suite in suites),
        "skipped": sum(int(suite.attrib["skipped"]) for suite in suites),
        "coverage_percent": coverage["totals"]["percent_covered"],
        "models_coverage_percent": coverage["files"]["src/ice3311_networks/models.py"]["summary"][
            "percent_covered"
        ],
        "metrics_coverage_percent": coverage["files"]["src/ice3311_networks/metrics.py"]["summary"][
            "percent_covered"
        ],
        "ruff_check": "passed",
        "ruff_format": "passed",
        "repeat_run_identical": True,
        "artifact_sha256": hashes,
    }
    if summary["failures"] or summary["errors"] or summary["skipped"]:
        raise RuntimeError("Tests were not all executed successfully.")
    (output / "validation.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Verified {summary['tests']} tests; {len(hashes)} repeat-run files are identical.")


if __name__ == "__main__":
    main()
