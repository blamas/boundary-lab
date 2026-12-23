from pathlib import Path

PACKAGING = Path(__file__).resolve().parents[1] / "packaging"


def _pinned_packages(name: str) -> set[str]:
    lines = (PACKAGING / name).read_text(encoding="utf-8").splitlines()
    return {line.split("==")[0] for line in lines if line and not line.startswith("#")}


def test_macos_and_windows_runtimes_pin_the_same_packages() -> None:
    assert _pinned_packages("requirements-macos.txt") == _pinned_packages("requirements-win.txt")
