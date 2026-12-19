from typing import Literal

from pydantic import BaseModel, Field


class ValidationIssue(BaseModel):
    severity: Literal["info", "warning", "error"]
    code: str
    message: str


class CalculationResult(BaseModel):
    engine: Literal["vasp", "qe", "unknown"]
    source: str
    total_energy_ev: float | None = None
    fermi_energy_ev: float | None = None
    converged: bool | None = None
    structure_valid: bool | None = None
    issues: list[ValidationIssue] = Field(default_factory=list)
    metadata: dict[str, str | int | float | bool | None] = Field(default_factory=dict)
