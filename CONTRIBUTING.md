# Contributing to CivilKit

Thanks for helping! CivilKit aims to be a trustworthy set of
civil-engineering formulas that students can read and verify.

## Guidelines

1. **Cite your formula.** Link a textbook, code clause (ACI, Eurocode,
   SBC), or a reputable reference in the docstring or PR description.
2. **Add a test** with a hand-checked expected value in `tests/`.
3. **State your units** in every function docstring.
4. Keep functions small, pure, and dependency-free (standard library only).
5. Run `python -m pytest -q` before opening a pull request.

## Good first issues

- Add a beam load case (e.g. triangular distributed load)
- Add a section shape (I-beam, T-section)
- Improve documentation or add worked examples
