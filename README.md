# CrystalCheck

**CrystalCheck** is an open-source toolkit for validating and analysing computational
materials-science calculations. The initial release supports basic VASP and Quantum
ESPRESSO (`pw.x`) input/output inspection.

> Status: early development (`0.1.0`). Do not treat its checks as a substitute for
> reviewing the original calculation, convergence tests, or scientific judgement.

## Features in v0.1.0

- Detect common VASP and Quantum ESPRESSO calculation files.
- Basic POSCAR structural validation.
- Basic Quantum ESPRESSO input validation.
- Extract final total energy, Fermi energy and convergence indicators from OUTCAR
  and `pw.x` output.
- Export a JSON report.

## Installation

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

pip install -e ".[dev]"
```

Optional scientific stack:

```bash
pip install -e ".[science,viz,dev]"
```

## Usage

Inspect a VASP directory:

```bash
crystalcheck inspect ./examples/vasp
```

Inspect a Quantum ESPRESSO directory:

```bash
crystalcheck inspect ./examples/qe
```

Write a JSON report:

```bash
crystalcheck inspect ./calculation --json report.json
```

## Scope and limitations

The first release uses conservative text parsing. It does not run VASP or Quantum
ESPRESSO, validate pseudopotential quality, establish physical correctness, or
certify convergence. A missing convergence marker is reported as `unknown`, not
automatically as failure. Energy values are reported in eV; QE `! total energy`
values are converted from Ry to eV.

## Roadmap

- [ ] Robust XML parsing for `vasprun.xml`
- [ ] QE XML and schema-aware input parsing
- [ ] Structure symmetry analysis using spglib
- [ ] Band structure and DOS readers
- [ ] SOC and magnetic analysis
- [ ] HTML/PDF reports
- [ ] Desktop and web interfaces

## Contributing

Please open an issue before large changes. Add tests and document the source format
for every parser feature. See `CONTRIBUTING.md`.

## License

MIT. See `LICENSE`.
