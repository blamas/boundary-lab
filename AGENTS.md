# Boundary Lab agent guide

Boundary Lab is a free, open-source loudspeaker enclosure design application. It
loads Gmsh geometry plus `.blab.json` physical-system projects and solves exterior
BEM or coupled FEM-BEM-LEM electroacoustic models. Python application code is in
`src/blab`; BEAT Engine is a pinned external dependency maintained at
https://github.com/JWSound/BEAT_Engine. Use `python -m beat_engine paths` to find
installed Julia assets; keep numerical implementation changes in the engine repo.

Use the headless project workflow for automated diagnosis. Start with
`blab project validate <project.blab.json> --json`, then run
`blab project solve`; arbitrary complex-pressure probes and result artifacts are
documented in [the advanced CLI workflow](docs/advanced/cli-workflow.md#headless-project-workflow).
The default selects BEAT CUDA when it is functional and otherwise uses BEAT CPU.
Validate before launching a potentially expensive solve, keep mesh paths relative
to the project, and do not commit generated `runs/` artifacts.

Keep reusable solve preparation free of Qt; the GUI and CLI should call the same
core contracts. Preserve complex per-excitation results, following the
[phasor convention](docs/advanced/Phasor%20Convention.md), and record enough
provenance to reproduce a run. Use Python 3.11+ and run focused tests with
`python -m pytest <test-file>`. Without a working Qt stack, set
`BLAB_SKIP_GUI_TESTS=1` to leave the GUI test modules out of collection. Before
pushing, run the same Ruff checks as CI:

```sh
python -m ruff check .
python -m ruff format --check pyproject.toml scripts src tests
```
