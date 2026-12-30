# Changelog

## 0.9.0 — 2026-12-30
- `civilkit.retaining`: Rankine active/passive pressure with surcharge,
  active thrust + line of action, gravity-wall overturning / sliding /
  eccentricity / base-pressure checks (8 new tests, 44 total).

## 0.8.0 — 2026-12-24
- `civilkit.diagrams.plot_diagrams`: matplotlib shear-force / bending-moment
  plots (optional `civilkit[plot]` extra; core stays dependency-free).

## 0.7.0 — 2026-12-22
- Doubly reinforced beam design (ACI 318) in `civilkit.design`:
  capacity with compression steel, required tension/compression steel.
  Closes issue #4.
- Column P-M interaction diagram data (ACI 318) in `civilkit.design`.
  Closes issue #5.
- Published on PyPI: `pip install civilkit` (Trusted Publishing).

## 0.6.0 — 2026-12-21
- Hazen-Williams pipe head loss in `civilkit.hydraulics`.
- `civilkit.estimating`: earthwork volumes, brick take-off.
- Updated design tests (geotech, transportation, hydraulics, estimating).

## 0.5.0 — 2026-12-21
- `civilkit.geotech`: Terzaghi bearing capacity.
- `civilkit.transportation`: horizontal curves, stopping sight distance.
- Community health files: code of conduct, issue templates.

## 0.4.0 — 2026-12-21
- `civilkit.loads`: ASCE 7 LRFD load combinations + governing combo.
- Short column axial capacity (ACI 318, tied/spiral) in `civilkit.design`.
- `civilkit.surveying`: azimuth/bearing conversion, traverse coordinates.

## 0.3.0 — 2026-12-21
- ACI 318 one-way shear design (Vc, Vs, stirrup spacing) in `civilkit.design`.
- `civilkit.diagrams`: shear/moment diagram data + ASCII rendering.
- `civilkit.hydraulics`: Manning open-channel flow.
- Closes issues #1 and #2.

## 0.2.0 — 2026-12-21
- `civilkit.design`: ACI 318 flexural design (beta1, balanced/minimum
  steel, moment capacity with phi from epsilon_t, required steel).
- `civilkit.footings`: isolated square footing sizing and moment at
  the column face.
- Arabic README (`README.ar.md`) for Saudi university students.
- Tests for all new modules.

## 0.1.0 — 2026-12-21
- Initial release: beams, sections, concrete nominal mixes, rebar,
  Rankine earth pressure, unit conversions, CLI, CI.
