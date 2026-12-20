"""Command-line interface: `civilkit beam|mix|rebar|soil ...`"""
import argparse

from . import beams, concrete, rebar, soil


def main(argv=None):
    parser = argparse.ArgumentParser(prog="civilkit", description="Civil engineering calculators")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("beam", help="Simply supported beam, UDL (kN/m, m)")
    p.add_argument("--w", type=float, required=True, help="UDL in kN/m")
    p.add_argument("--span", type=float, required=True, help="Span in m")

    p = sub.add_parser("mix", help="Nominal concrete mix quantities")
    p.add_argument("--grade", default="M20", help="e.g. M15, M20, M25")
    p.add_argument("--volume", type=float, required=True, help="Wet volume in m3")

    p = sub.add_parser("rebar", help="Rebar area and unit weight")
    p.add_argument("--diameter", type=float, required=True, help="Bar diameter in mm")
    p.add_argument("--count", type=int, default=1)

    p = sub.add_parser("soil", help="Rankine active earth pressure")
    p.add_argument("--phi", type=float, required=True, help="Friction angle, degrees")
    p.add_argument("--height", type=float, required=True, help="Wall height in m")
    p.add_argument("--gamma", type=float, default=18.0, help="Soil unit weight kN/m3")

    args = parser.parse_args(argv)

    if args.command == "beam":
        r = beams.simply_supported_udl(args.w, args.span)
        print(f"Reaction each end: {r.reaction_left:.2f} kN")
        print(f"Max shear:         {r.max_shear:.2f} kN")
        print(f"Max moment:        {r.max_moment:.2f} kN*m")
    elif args.command == "mix":
        q = concrete.nominal_mix_quantities(args.grade, args.volume)
        print(f"{q.grade} for {q.wet_volume_m3} m3 wet concrete:")
        print(f"  Cement:    {q.cement_bags:.1f} bags ({q.cement_kg:.0f} kg)")
        print(f"  Sand:      {q.sand_m3:.2f} m3")
        print(f"  Aggregate: {q.aggregate_m3:.2f} m3")
    elif args.command == "rebar":
        area = rebar.bar_area_mm2(args.diameter) * args.count
        weight = rebar.bar_weight_kg_per_m(args.diameter) * args.count
        print(f"{args.count} x {args.diameter:g} mm bars: area {area:.0f} mm2, {weight:.2f} kg/m")
    elif args.command == "soil":
        ka = soil.rankine_active_coefficient(args.phi)
        thrust = soil.active_thrust_kn_per_m(args.gamma, args.height, args.phi)
        print(f"Ka = {ka:.3f}, active thrust = {thrust:.1f} kN per metre run")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
