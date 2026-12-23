"""Air-only example projects compile to the same engine request as without porous materials.

Each digest is the SHA-256 of the compiled request (`system_solve_request_to_dict`, keys sorted), floats
rounded, with mesh paths made relative to the example directory (derived meshes: to the working directory, whose
``runs/`` receives them), generated at 5fefb98 with project frequencies and regenerated for upstream
v0.5.1 (c3d290b, no porous code), which compiles the same requests as this branch.
A change here means air-only requests changed on the wire; regenerate only for an intended change.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest

from blab.headless import load_headless_project, load_headless_solve_spec, prepare_headless_solve
from blab.system_contract import system_solve_request_to_dict

EXAMPLES = Path(__file__).parents[1] / "examples"
AIR_ONLY_REQUEST_SHA256 = {
    "2x12_CRAM": "52779d6a142aa3189404f507d6a7107cff53d896845fba4296fabad802db60d5",
    "F2B_FLH": "7fae16012583dba95d683b7b23d20937e7d9f1966ceb455b3ab80dcd37dad735",
    "Multi_region_SAWMOD": "cdde0ed0737c4f87a9589efae93b0f77e6b878fb73950fd5847b64f633279f4b",
    "S218BP": "d3a8927520eb744411a6980a29a43db35ccc18c6f63c88e215fc41ddf5b2e91b",
    "SKRAM": "00971b717686ba95975c4ea6b6210d951be110d3336c8df580ca60400752aedc",
    "Simple_Sealed": "4dcaa4b58e87cc7b3acd241badf0894c5c5d6f4fd55240ed8969e17773332db0",
    "Vented_Sub": "d1fe46fec86ebbd6cc9e303b3386a6378a1fb5458313a6b9ed49c73b13e8d62f",
    "compression_driver": "8dd5b763f1f64ef0a7efaa943a5a04b39f6d12901ce83987869b63730e787b1b",
}


def _relative_mesh_paths(value, directories: tuple[Path, ...]):
    if isinstance(value, dict):
        return {key: _relative_mesh_paths(item, directories) for key, item in value.items()}
    if isinstance(value, list):
        return [_relative_mesh_paths(item, directories) for item in value]
    if isinstance(value, str) and value.endswith(".msh") and Path(value).is_absolute():
        path = Path(value).resolve()
        directory = next(directory for directory in directories if path.is_relative_to(directory))
        return path.relative_to(directory).as_posix()
    return value


def _rounded(value):
    # The last digits of computed floats, and differences near zero, depend on the platform.
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_rounded(item) for item in value]
    if isinstance(value, float):
        return round(float(f"{value:.7g}"), 10) + 0.0
    return value


def compiled_request_sha256(path: Path) -> str:
    prepared = prepare_headless_solve(
        load_headless_project(path), load_headless_solve_spec(None), backend_id="beat_cpu"
    )
    directories = (path.parent.resolve(), Path.cwd().resolve())
    request = _relative_mesh_paths(system_solve_request_to_dict(prepared.request), directories)
    return hashlib.sha256(json.dumps(_rounded(request), sort_keys=True).encode()).hexdigest()


@pytest.mark.parametrize("example", sorted(AIR_ONLY_REQUEST_SHA256))
def test_air_only_example_compiles_to_the_pre_porous_request(
    example: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)  # derived (stitched) meshes go to ./runs, not into the checkout
    (path,) = (EXAMPLES / example).glob("*.blab.json")

    assert compiled_request_sha256(path) == AIR_ONLY_REQUEST_SHA256[example]
