# CivilKit 🏗️

Small, tested civil-engineering calculation helpers in pure Python —
built for students and engineers who need quick, reliable numbers for
beams, sections, concrete mixes, rebar, and earth pressure.

> ⚠️ For education and preliminary estimates only. Always verify
> designs against the governing code and a licensed engineer.

## Install

```bash
pip install civilkit
```

## Quick start

```python
from civilkit import beams, concrete, rebar, soil

# Simply supported beam, 10 kN/m over a 6 m span
r = beams.simply_supported_udl(w=10, length=6)
print(r.max_moment)          # 45.0 kN*m

# Material quantities for 2 m3 of M20 nominal-mix concrete
q = concrete.nominal_mix_quantities("M20", 2.0)
print(q.cement_bags, q.sand_m3, q.aggregate_m3)

# Rebar: unit weight of a 16 mm bar
print(rebar.bar_weight_kg_per_m(16))   # ~1.58 kg/m

# Rankine active thrust on a 3 m wall, phi = 30 degrees
print(soil.active_thrust_kn_per_m(18, 3, 30))  # 27.0 kN/m
```

## Command line

```bash
civilkit beam --w 10 --span 6
civilkit mix --grade M20 --volume 2
civilkit rebar --diameter 16 --count 4
civilkit soil --phi 30 --height 3
```

## Modules

| Module | What it does |
|---|---|
| `civilkit.beams` | Reactions, shear, moment, deflection for common beam/load cases |
| `civilkit.sections` | Area, moment of inertia, section modulus (rectangle, circle, tube) |
| `civilkit.concrete` | Nominal mix proportions and material quantities (M5–M25) |
| `civilkit.rebar` | Bar area, unit weight, bars required, spacing |
| `civilkit.soil` | Rankine active/passive earth pressure |
| `civilkit.design` | ACI 318 design: flexure (singly/doubly reinforced), shear, columns + P-M interaction |
| `civilkit.footings` | Isolated square footing sizing |
| `civilkit.diagrams` | Shear/moment diagram data |
| `civilkit.hydraulics` | Manning open-channel flow |
| `civilkit.loads` | ASCE 7 LRFD load combinations |
| `civilkit.surveying` | Bearings, azimuths, traverse coordinates |
| `civilkit.geotech` | Terzaghi bearing capacity |
| `civilkit.transportation` | Horizontal curves, stopping sight distance |
| `civilkit.estimating` | Earthwork volumes, brick take-off |
| `civilkit.retaining` | Retaining walls: Rankine thrust + surcharge, overturning/sliding/bearing checks |
| `civilkit.units` | Imperial → SI conversions |

## Roadmap

- [x] ACI 318 flexural design helpers (singly reinforced beams)
- [x] Short column axial capacity + P-M interaction diagram data
- [x] Footing sizing (isolated square; combined next)
- [x] Shear force / bending moment diagram data + ASCII rendering
- [x] Shear force / bending moment diagrams (matplotlib, `pip install civilkit[plot]`)
- [x] Arabic documentation for Saudi university students ([README.ar.md](README.ar.md))
- [x] Shear design (ACI 318)
- [x] Doubly reinforced beams (ACI 318)
- [x] Publish to PyPI ([pypi.org/project/civilkit](https://pypi.org/project/civilkit/))

## Contributing

Issues and pull requests are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).
Every formula should come with a test and a reference (textbook or code clause).

## License

MIT — see [LICENSE](LICENSE).
