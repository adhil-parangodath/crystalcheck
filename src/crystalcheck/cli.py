import json
from pathlib import Path
from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from crystalcheck.adapters.qe.parser import parse_pw_output, validate_qe_input
from crystalcheck.adapters.vasp.parser import parse_outcar, validate_poscar

app = typer.Typer(help="Validate and inspect VASP and Quantum ESPRESSO calculations.")
console = Console()


@app.command()
def inspect(
    directory: Annotated[
        Path,
        typer.Argument(exists=True, file_okay=False, help="Calculation directory."),
    ],
    json_output: Annotated[
        Path | None,
        typer.Option("--json", help="Write JSON report."),
    ] = None,
):
    """Detect a DFT engine and perform basic input/output checks."""
    result = None
    issues = []
    poscar = directory / "POSCAR"
    outcar = directory / "OUTCAR"
    qe_input = directory / "pw.in"
    qe_output = directory / "pw.out"

    if poscar.exists() or outcar.exists():
        engine = "vasp"
        if poscar.exists():
            valid, found = validate_poscar(poscar)
            issues.extend(found)
        else:
            valid = None
            issues.append({"severity": "warning", "code": "POSCAR_MISSING",
                           "message": "POSCAR not found."})
        if outcar.exists():
            result = parse_outcar(outcar)
        else:
            issues.append({"severity": "warning", "code": "OUTCAR_MISSING",
                           "message": "OUTCAR not found; output properties unavailable."})
    elif qe_input.exists() or qe_output.exists():
        engine = "qe"
        if qe_input.exists():
            valid, found = validate_qe_input(qe_input)
            issues.extend(found)
        else:
            valid = None
            issues.append({"severity": "warning", "code": "QE_INPUT_MISSING",
                           "message": "pw.in not found."})
        if qe_output.exists():
            result = parse_pw_output(qe_output)
        else:
            issues.append({"severity": "warning", "code": "QE_OUTPUT_MISSING",
                           "message": "pw.out not found; output properties unavailable."})
    else:
        console.print("[red]Could not identify VASP or QE files in this directory.[/red]")
        raise typer.Exit(2)

    payload = result.model_dump() if result else {
        "engine": engine, "source": str(directory), "total_energy_ev": None,
        "fermi_energy_ev": None, "converged": None, "issues": []
    }
    payload["structure_valid"] = valid if engine == "vasp" else None
    payload["issues"] = [*payload.get("issues", []), *[
        x.model_dump() if hasattr(x, "model_dump") else x for x in issues
    ]]

    table = Table(title=f"CrystalCheck — {engine.upper()}")
    table.add_column("Property")
    table.add_column("Result")
    table.add_row("Total energy (eV)", str(payload.get("total_energy_ev")))
    table.add_row("Fermi energy (eV)", str(payload.get("fermi_energy_ev")))
    table.add_row("Converged", str(payload.get("converged")))
    table.add_row("Structure valid", str(payload.get("structure_valid")))
    console.print(table)
    for issue in payload["issues"]:
        severity = issue.get("severity", "info")
        console.print(f"[yellow]{severity.upper()}[/yellow] {issue.get('code')}: {issue.get('message')}")

    if json_output:
        json_output.write_text(json.dumps(payload, indent=2) + "\n")
        console.print(f"[green]JSON report written to {json_output}[/green]")


if __name__ == "__main__":
    app()
