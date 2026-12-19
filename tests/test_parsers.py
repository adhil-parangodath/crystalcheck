from pathlib import Path

from crystalcheck.adapters.qe.parser import RY_TO_EV, parse_pw_output
from crystalcheck.adapters.vasp.parser import parse_outcar, validate_poscar


def test_vasp_outcar_parser(tmp_path: Path):
    p = tmp_path / "OUTCAR"
    p.write_text(" free  energy   TOTEN  =      -10.500 eV\n E-fermi :  2.250 eV\n reached required accuracy\n")
    result = parse_outcar(p)
    assert result.engine == "vasp"
    assert result.total_energy_ev == -10.5
    assert result.fermi_energy_ev == 2.25
    assert result.converged is True


def test_qe_output_parser(tmp_path: Path):
    p = tmp_path / "pw.out"
    p.write_text("!    total energy              =   -2.00000000 Ry\n the Fermi energy is    3.5000 ev\n")
    result = parse_pw_output(p)
    assert result.engine == "qe"
    assert abs(result.total_energy_ev - (-2 * RY_TO_EV)) < 1e-8
    assert result.fermi_energy_ev == 3.5


def test_poscar_basic_validation(tmp_path: Path):
    p = tmp_path / "POSCAR"
    p.write_text("""Si
1.0
5.43 0 0
0 5.43 0
0 0 5.43
Si
2
Direct
0 0 0
0.25 0.25 0.25
""")
    valid, issues = validate_poscar(p)
    assert valid
    assert issues[0].code == "POSCAR_OK"
