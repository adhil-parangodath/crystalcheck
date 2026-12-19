
# CrystalCheck

**A Python toolkit for validating and analysing computational materials science calculations.**

CrystalCheck aims to provide a unified interface for inspecting calculation inputs and outputs from:

- VASP
- Quantum ESPRESSO

The project is under active early-stage development.

## Current capabilities

| Feature | VASP | Quantum ESPRESSO |
|---|---|---|
| Basic input validation | POSCAR | pw.x input |
| Total energy extraction | OUTCAR | pw.x output |
| Fermi energy extraction | OUTCAR | pw.x output |
| Basic convergence detection | Yes | Yes |
| JSON report | Yes | Yes |

These checks are preliminary. A successful validation does not establish that a calculation is physically correct, converged to the user's desired precision, or scientifically reliable.

## Installation

Requires Python 3.11 or later.

Clone the repository:

```bash
git clone https://github.com/adhil-parangodath/crystalcheck.git
cd crystalcheck
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install:

```bash
python -m pip install -e ".[dev]"
```

## Usage

Inspect a VASP calculation directory containing POSCAR and OUTCAR:

```bash
crystalcheck examples/vasp
```

Inspect a Quantum ESPRESSO directory containing pw.in and pw.out:

```bash
crystalcheck examples/qe
```

Export a JSON report:

```bash
crystalcheck examples/vasp --json vasp_report.json
```

## Development and testing

Run the test suite:

```bash
pytest -v
```

## Project architecture

```text
crystalcheck/
├── src/
│   └── crystalcheck/
│       ├── adapters/
│       │   ├── vasp/
│       │   └── qe/
│       ├── core/
│       └── cli.py
├── tests/
├── examples/
├── docs/
└── .github/
    └── workflows/
```

The architecture separates engine-specific parsers from shared result and validation models.

## Planned development

- More robust VASP and Quantum ESPRESSO parsers
- Structure validation and symmetry analysis
- Calculation convergence diagnostics
- Band structure and density of states analysis
- Magnetic-property analysis
- Scientific data export and visualization

## Scientific limitations

CrystalCheck is not a replacement for VASP, Quantum ESPRESSO, or expert scientific validation.

Its reports depend on the availability and format of calculation files. Parser coverage is currently limited, and extracted values should be checked against the original simulation output.

## Contributing

Contributions, bug reports, test cases and suggestions are welcome.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
