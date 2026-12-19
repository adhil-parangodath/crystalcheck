import re
from pathlib import Path

from crystalcheck.core.models import CalculationResult, ValidationIssue

RY_TO_EV = 13.605693122994


def validate_qe_input(path: Path) -> tuple[bool, list[ValidationIssue]]:
    text = path.read_text(errors="replace")
    required = ("&CONTROL", "&SYSTEM", "&ELECTRONS", "ATOMIC_SPECIES",
                "ATOMIC_POSITIONS", "K_POINTS", "CELL_PARAMETERS")
    missing = [token for token in required if token.lower() not in text.lower()]
    issues = []
    if missing:
        issues.append(ValidationIssue(
            severity="warning", code="QE_INPUT_MISSING_SECTIONS",
            message="Could not find common QE input sections: " + ", ".join(missing)
        ))
        return False, issues
    issues.append(ValidationIssue(severity="info", code="QE_INPUT_OK",
                                  message="Common pw.x input sections were found."))
    return True, issues


def parse_pw_output(path: Path) -> CalculationResult:
    text = path.read_text(errors="replace")
    energies = re.findall(r"!\s+total energy\s*=\s*([-+0-9.Ee]+)\s+Ry", text, re.IGNORECASE)
    fermi = re.findall(r"the Fermi energy is\s+([-+0-9.Ee]+)\s+ev", text, re.IGNORECASE)
    if not fermi:
        fermi = re.findall(r"highest occupied level\s*\(ev\)\s*:\s*([-+0-9.Ee]+)",
                           text, re.IGNORECASE)
    lower = text.lower()
    converged = True if "convergence has been achieved" in lower else None
    if "convergence not achieved" in lower or "error in routine" in lower:
        converged = False

    issues = []
    if not energies:
        issues.append(ValidationIssue(severity="warning", code="ENERGY_NOT_FOUND",
                                      message="No QE '! total energy = ... Ry' value found."))
    return CalculationResult(
        engine="qe",
        source=str(path),
        total_energy_ev=float(energies[-1]) * RY_TO_EV if energies else None,
        fermi_energy_ev=float(fermi[-1]) if fermi else None,
        converged=converged,
        issues=issues,
        metadata={"energy_source": "pw.x total energy", "original_energy_unit": "Ry",
                  "reported_energy_unit": "eV"},
    )
