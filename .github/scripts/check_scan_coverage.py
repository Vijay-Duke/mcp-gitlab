"""Reject reports missing any dependency or version in the universal uv lock."""

import argparse
import json
import tomllib
from pathlib import Path


def verify(scanner, lock, report):
    expected = {
        (pkg["name"], pkg["version"])
        for pkg in lock["package"]
        if pkg["source"].get("editable") != "."
    }
    if not expected:
        raise ValueError("No dependencies in uv.lock")

    if scanner == "trivy":
        covered = {
            (pkg["Name"], pkg["Version"])
            for result in report["Results"]
            if result["Type"] == "uv" and result["Target"] == "uv.lock"
            for pkg in result["Packages"]
        }
    else:
        covered = {
            (pkg["name"], pkg["version"])
            for pkg in report["components"]
            if (pkg.get("purl") or "").startswith("pkg:pypi/")
        }

    missing = expected - covered
    if missing:
        raise ValueError(f"{scanner} missed locked dependencies: {sorted(missing)}")
    print(f"{scanner} covered all {len(expected)} locked dependency versions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("scanner", choices=("trivy", "grype"))
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    verify(args.scanner, tomllib.loads(Path("uv.lock").read_text()), json.loads(args.report.read_text()))
