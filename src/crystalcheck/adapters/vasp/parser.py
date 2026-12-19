from pathlib import Path
import re
from crystalcheck.core.models import CalculationResult, ValidationIssue


def validate_poscar(path: Path) -> tuple[bool, list[ValidationIssue]]:
    issues: list[ValidationIssue] = []
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError as exc:
        return False, [ValidationIssue(severity="error", code="POSCAR_READ", message=str(exc))]

    if len(lines) < 8:
        return False, [ValidationIssue(severity="error", code="POSCAR_SHORT",
                                       message="POSCAR has fewer than 8 lines.")]

    try:
        scale = float(lines[1].split()[0])
        lattice = [[float(x) for x in lines[i].split()[:3]] for i in range(2, 5)]
        if any(len(row) != 3 for row in lattice):
            raise ValueError("Each lattice vector must contain three numbers.")
        if scale == 0:
            raise ValueError("POSCAR scale factor cannot be zero.")
        species_or_counts = lines[5].split()
        # VASP 5 format has symbols on line 6 and counts on line 7.
        counts_line = lines[6].split()
        if not counts_line or not all(re.fullmatch(r"\d+", x) for x in counts_line):
            # VASP 4 format: line 6 is counts.
            counts_line = species_or_counts
        counts = [int(x) for x in counts_line]
        if not counts or any(n < 0 for n in counts):
            raise ValueError("Atom counts are missing or invalid.")
        coord_idx = 6 if counts_line is species_or_counts else 7
        if lines[coord_idx].strip().lower().startswith("s"):
            coord_idx += 1
        if coord_idx >= len(lines):
            raise ValueError("Coordinate mode is missing.")
        mode = lines[coord_idx].strip().lower()
        if not (mode.startswith("d") or mode.startswith("c") or mode.startswith("k")):
            raise ValueError("Coordinate mode must be Direct or Cartesian.")
        n_atoms = sum(counts)
        if len(lines) < coord_idx + 1 + n_atoms:
            raise ValueError(f"Expected {n_atoms} atomic coordinate lines.")
        for row in lattice:
            if not all(math_isfinite(x) for x in row):
                raise ValueError("Lattice contains non-finite values.")
    except (ValueError, IndexError) as exc:
        issues.append(ValidationIssue(severity="error", code="POSCAR_INVALID", message=str(exc)))
        return False, issues

    issues.append(ValidationIssue(severity="info", code="POSCAR_OK",
                                  message=f"Basic POSCAR checks passed; {sum(counts)} atoms."))
    return True, issues


def math_isfinite(value: float) -> bool:
    return value == value and abs(value) != float("inf")


def parse_outcar(path: Path) -> CalculationResult:
    text = path.read_text(errors="replace")
    energies = re.findall(r"\s*free\s+energy\s+TOTEN\s*=\s*([-+0-9.Ee]+)", text)
    fermi = re.findall(r"E-fermi\s*:\s*([-+0-9.Ee]+)", text)
    converged = None
    if "reached required accuracy" in text.lower():
        converged = True
    elif "aborting loop because EDIFF is reached" in text:
        converged = True
    elif "ZBRENT: fatal error" in text or "VERY BAD NEWS" in text:
        converged = False

    issues = []
    if not energies:
        issues.append(ValidationIssue(severity="warning", code="ENERGY_NOT_FOUND",
                                      message="No TOTEN value found in OUTCAR."))
    return CalculationResult(
        engine="vasp",
        source=str(path),
        total_energy_ev=float(energies[-1]) if energies else None,
        fermi_energy_ev=float(fermi[-1]) if fermi else None,
        converged=converged,
        issues=issues,
        metadata={"energy_source": "OUTCAR TOTEN", "energy_unit": "eV"},
    )
