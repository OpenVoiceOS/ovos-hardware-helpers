# AGENTS.md

`ovos-hardware-helpers` is a library of base classes for LED, fan and switch drivers of OpenVoiceOS, with LED animations.

## Map

| Path | Content |
| :--- | :--- |
| `ovos_hardware_helpers/led/__init__.py` | `AbstractLed` and `eval_color()` |
| `ovos_hardware_helpers/led/animations.py` | `LedAnimation`, the seven animations, the `animations` dictionary and `BLACK` |
| `ovos_hardware_helpers/fan.py` | `AbstractFan` |
| `ovos_hardware_helpers/switches.py` | `AbstractSwitches` |
| `ovos_hardware_helpers/version.py` | The version. The release workflow writes it |
| `test/unittests/test_hardware.py` | Unit tests with mock drivers |
| `docs/` | User pages. `docs/check_examples.py` compares the member tables, the animation arguments, the step times and the example imports with the source. It does not compare the other columns of the animation tables: read `animations.py` for those |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python -e . pytest pytest-cov ruff==0.15.22 mypy
.venv/bin/python -m pytest test/unittests --cov=ovos_hardware_helpers --cov-report=term-missing
.venv/bin/ruff check .
.venv/bin/mypy .
python3 docs/check_examples.py
```

The pytest, ruff and mypy commands come from the shared workflows that the files in `.github/workflows/` call.

| Workflow file | What it runs |
| :--- | :--- |
| `test.yml` | The tests, with a minimum coverage of 90 percent |
| `build_tests.yml` | A package build, an install of it and the tests |
| `lint.yml` | `ruff check .` |
| `type-check.yml` | `mypy .` |
| `license_tests.yml`, `pipaudit.yml` | Checks of dependency licenses and known vulnerabilities |
| `release_workflow.yml` | After a merge to `dev` that changes more than documentation: version, changelog, a GitHub prerelease and a PyPI upload. The PyPI version has no alpha suffix, because `VERSION` in `version.py` leaves it out. The upload fails when PyPI already has that version. Thus a later alpha of the same version number does not reach PyPI |

## Rules

- Open a pull request against `dev`, with a conventional commit title.
- Do not edit `ovos_hardware_helpers/version.py` or `CHANGELOG.md`.
- The base classes do not inherit from `abc.ABC`. The tests make instances of `AbstractLed`, `AbstractFan` and `AbstractSwitches`.
- The tests expect these results: `AbstractFan.get_cpu_temp()` gives `-1.0`, and `animations` holds the seven names.
- A change to a class, a method, an argument or a delay also changes the page in `docs/`. Then run `docs/check_examples.py`.
- `ovos-plugin-manager` imports these base classes in `ovos_plugin_manager.hardware`. Treat their names and signatures as a public contract.
