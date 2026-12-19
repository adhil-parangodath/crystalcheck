# Architecture

CrystalCheck uses a layered design:

- **Interfaces:** CLI now; desktop and web later.
- **Application:** orchestration and project discovery.
- **Adapters:** code-specific VASP and Quantum ESPRESSO parsers.
- **Core:** engine-neutral Pydantic models and errors.
- **Validation:** structural, input and convergence checks.
- **Analysis:** bands, DOS, magnetism and SOC (planned).
- **Reporting:** JSON now; HTML/PDF planned.

Adapters must normalise physical quantities into documented units. The current
normalised total-energy unit is eV. Unknown values remain `None`; parsers must not
invent results or infer convergence from incomplete output.
