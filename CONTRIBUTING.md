# Contributing

1. Open an issue describing the problem or proposed feature.
2. Create a focused branch.
3. Add or update tests, including representative input/output fixtures where possible.
4. Run `pytest` and `ruff check .`.
5. Submit a pull request explaining the scientific and technical rationale.

Parser changes must document which program version/output format was tested. Avoid
silently guessing units or marking a calculation converged without an explicit signal.
