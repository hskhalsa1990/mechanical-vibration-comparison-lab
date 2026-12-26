"""Command-line interface for Mechanical Vibration Comparison Lab (v4.1)."""
import argparse
import json
import sys
import numpy as np

from sdof import Oscillator, design_isolator, optimal_tmd_den_hartog
from continuous import beam_modal_analysis, campbell_diagram_data, plate_modal_analysis
from signals import fft_spectrum, find_spectral_peaks, load_vibration_csv, psd_welch, signal_metrics
from identification import extract_decay_parameters, extract_frf_half_power
from diagnostics import acceleration_to_velocity_rms, bearing_fault_frequencies, iso_20816_severity, match_bearing_faults
from balancing import single_plane_balance, two_plane_balance
from order_tracking import order_tracking_analysis, simulate_runup_signal
from nonlinear import coulomb_friction_oscillator_rk4, duffing_backbone_curve, duffing_oscillator_rk4
from fem import cantilever_beam_fem, portal_frame_fem, simply_supported_beam_fem
from reporting import compare_two_designs, generate_comparison_pdf_report
from visualization_3d import generate_all_3d_assets
from dashboard_export import export_interactive_dashboard


def _cmd_sdof(args):
    osc = Oscillator(args.mass, args.stiffness, args.damping)
    try:
        bw = osc.half_power_bandwidth()
    except ValueError:
        bw = None
    payload = {
        "mass_kg": osc.mass,
        "stiffness_n_per_m": osc.stiffness,
        "damping_n_s_per_m": osc.damping,
        "wn_rad_s": round(osc.wn, 6),
        "fn_hz": round(osc.fn, 6),
        "zeta": round(osc.zeta, 6),
        "wd_rad_s": round(osc.wd, 6),
        "q_factor": None if np.isinf(osc.q_factor) else round(osc.q_factor, 4),
        "peak_magnification": None if np.isinf(osc.peak_magnification) else round(osc.peak_magnification, 4),
        "settling_time_2pct_s": None if np.isinf(osc.settling_time()) else round(osc.settling_time(), 4),
        "half_power_bandwidth_hz": None if bw is None else round(bw[2], 6),
    }
    print(json.dumps(payload, indent=2))


def _cmd_isolator(args):
    freq_hz = args.rpm / 60.0 if args.rpm is not None else args.freq_hz
    result = design_isolator(args.mass, freq_hz, args.target_t, args.zeta)
    print(json.dumps({k: round(v, 6) for k, v in result.items()}, indent=2))


def _cmd_tmd(args):
    result = optimal_tmd_den_hartog(args.mass, args.stiffness, args.mass_ratio)
    print(json.dumps({k: round(v, 6) for k, v in result.items()}, indent=2))


def _cmd_beam(args):
    res = beam_modal_analysis(args.length, args.E, args.I, args.rho_l, boundary=args.boundary, num_modes=args.modes)
    print(json.dumps({"boundary": args.boundary, "frequencies_hz": [round(float(v), 4) for v in res["fn_hz"]]}, indent=2))


def _cmd_plate(args):
    res = plate_modal_analysis(args.lx, args.ly, args.thickness, args.E, args.rho, poissons_ratio=args.nu, num_modes=args.modes)
    print(json.dumps({"modes": [{"m": m, "n": n, "freq_hz": round(float(f), 4)} for (m, n), f in zip(res["mode_indices"], res["fn_hz"])]}, indent=2))


def _cmd_campbell(args):
    res = campbell_diagram_data(args.fn, np.linspace(0.0, args.max_rpm, 300), orders=args.orders, gyroscopic_split=args.gyro_split)
    print(json.dumps({"crossings": res["crossings"]}, indent=2))


def _cmd_bearing(args):
    res = bearing_fault_frequencies(args.rpm, args.balls, args.ball_dia, args.pitch_dia, args.angle)
    print(json.dumps(res, indent=2))


def _cmd_iso20816(args):
    if args.csv_file:
        _, x, fs = load_vibration_csv(args.csv_file, time_col=args.time_col, value_col=args.value_col)
        v_rms = acceleration_to_velocity_rms(x, fs)
    else:
        v_rms = args.vel_rms
    print(json.dumps(iso_20816_severity(v_rms, machine_class=args.machine_class), indent=2))


def _cmd_identify_decay(args):
    t, x, _ = load_vibration_csv(args.csv_file, time_col=args.time_col, value_col=args.value_col)
    res = extract_decay_parameters(t, x)
    print(json.dumps({
        "fn_hz": round(res["fn_hz"], 6),
        "fd_hz": round(res["fd_hz"], 6),
        "zeta": round(res["zeta"], 6),
        "log_decrement": round(res["log_decrement"], 6),
        "num_peaks": res["num_peaks"],
        "fit_r_squared": round(res["fit_r_squared"], 6),
    }, indent=2))


def _cmd_balance1(args):
    res = single_plane_balance(
        (args.v0_amp, args.v0_deg),
        (args.vt_amp, args.vt_deg),
        (args.mt_mass, args.mt_deg),
    )
    print(json.dumps({
        "correction_mass": round(res["correction_mass"], 4),
        "correction_angle_deg": round(res["correction_angle_deg"], 2),
        "influence_magnitude": round(res["influence_magnitude"], 6),
        "predicted_residual": round(res["predicted_residual"], 6),
    }, indent=2))


def _cmd_fem(args):
    if args.structure == "cantilever":
        fem = cantilever_beam_fem(length=args.length, num_elements=args.elements)
    elif args.structure == "simply_supported":
        fem = simply_supported_beam_fem(length=args.length, num_elements=args.elements)
    else:
        fem = portal_frame_fem(width=args.length, height=args.height)
    res = fem.solve_modal(num_modes=args.modes)
    print(json.dumps({"structure": args.structure, "frequencies_hz": [round(float(v), 4) for v in res["fn_hz"]]}, indent=2))


def _cmd_compare_pdf(args):
    a = Oscillator(args.m1, args.k1, args.c1)
    b = Oscillator(args.m2, args.k2, args.c2)
    comp = compare_two_designs(a, b, operating_freq_hz=args.op_freq)
    pdf_path = generate_comparison_pdf_report(a, b, output_pdf=args.output, operating_freq_hz=args.op_freq)
    print(json.dumps({"pdf_report": pdf_path, "deltas": comp["deltas"]}, indent=2))


def _cmd_analyze(args):
    t, x, fs = load_vibration_csv(args.csv_file, time_col=args.time_col, value_col=args.value_col)
    metrics = signal_metrics(x)
    freqs, amp = fft_spectrum(x, fs, window=args.window)
    peaks = find_spectral_peaks(freqs, amp, num_peaks=args.peaks)
    _, psd = psd_welch(x, fs, segment_length=min(256, len(x)))
    v_rms = acceleration_to_velocity_rms(x, fs)
    iso = iso_20816_severity(v_rms)
    out = {
        "samples": int(len(x)),
        "duration_s": round(float(t[-1] - t[0]), 6),
        "sample_rate_hz": round(fs, 4),
        "metrics": {k: round(v, 6) for k, v in metrics.items()},
        "top_peaks": [{k: round(v, 6) for k, v in p.items()} for p in peaks],
        "psd_peak_value": round(float(np.max(psd)), 8),
        "iso_20816": iso,
    }
    print(json.dumps(out, indent=2))


def _cmd_render3d(args):
    files = generate_all_3d_assets(output_dir=args.output_dir, include_gifs=not args.no_gifs)
    print(json.dumps({"generated_files": files}, indent=2))


def _cmd_dashboard(args):
    out_path = export_interactive_dashboard(args.output)
    print(f"Generated interactive dashboard: {out_path}")


def build_parser():
    parser = argparse.ArgumentParser(description="Mechanical Vibration Comparison Lab CLI (v4.1)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_sdof = sub.add_parser("sdof", help="Compute SDOF modal & damping parameters")
    p_sdof.add_argument("--mass", type=float, required=True)
    p_sdof.add_argument("--stiffness", type=float, required=True)
    p_sdof.add_argument("--damping", type=float, default=0.0)
    p_sdof.set_defaults(func=_cmd_sdof)

    p_iso = sub.add_parser("isolator", help="Design passive vibration isolator")
    p_iso.add_argument("--mass", type=float, required=True)
    grp = p_iso.add_mutually_exclusive_group(required=True)
    grp.add_argument("--freq-hz", type=float)
    grp.add_argument("--rpm", type=float)
    p_iso.add_argument("--target-t", type=float, default=0.1)
    p_iso.add_argument("--zeta", type=float, default=0.05)
    p_iso.set_defaults(func=_cmd_isolator)

    p_tmd = sub.add_parser("tmd", help="Compute Den Hartog optimal TMD parameters")
    p_tmd.add_argument("--mass", type=float, required=True)
    p_tmd.add_argument("--stiffness", type=float, required=True)
    p_tmd.add_argument("--mass-ratio", type=float, default=0.05)
    p_tmd.set_defaults(func=_cmd_tmd)

    p_beam = sub.add_parser("beam", help="Analytical Euler-Bernoulli beam modal frequencies")
    p_beam.add_argument("--length", type=float, default=1.0)
    p_beam.add_argument("--E", type=float, default=2.0e11)
    p_beam.add_argument("--I", type=float, default=8.333e-8)
    p_beam.add_argument("--rho-l", type=float, default=0.785)
    p_beam.add_argument("--boundary", choices=["simply_supported", "cantilever", "fixed_fixed", "pinned_fixed"], default="cantilever")
    p_beam.add_argument("--modes", type=int, default=4)
    p_beam.set_defaults(func=_cmd_beam)

    p_plate = sub.add_parser("plate", help="Analytical simply-supported rectangular plate modes")
    p_plate.add_argument("--lx", type=float, default=0.6)
    p_plate.add_argument("--ly", type=float, default=0.45)
    p_plate.add_argument("--thickness", type=float, default=0.004)
    p_plate.add_argument("--E", type=float, default=2.0e11)
    p_plate.add_argument("--rho", type=float, default=7850.0)
    p_plate.add_argument("--nu", type=float, default=0.3)
    p_plate.add_argument("--modes", type=int, default=6)
    p_plate.set_defaults(func=_cmd_plate)

    p_camp = sub.add_parser("campbell", help="Compute Campbell critical speed crossings")
    p_camp.add_argument("--fn", type=float, nargs="+", required=True)
    p_camp.add_argument("--max-rpm", type=float, default=4000.0)
    p_camp.add_argument("--orders", type=float, nargs="+", default=[1.0, 2.0, 3.0])
    p_camp.add_argument("--gyro-split", type=float, default=0.0)
    p_camp.set_defaults(func=_cmd_campbell)

    p_brg = sub.add_parser("bearing", help="Calculate BPFO, BPFI, BSF, and FTF bearing frequencies")
    p_brg.add_argument("--rpm", type=float, required=True)
    p_brg.add_argument("--balls", type=int, default=9)
    p_brg.add_argument("--ball-dia", type=float, default=12.0)
    p_brg.add_argument("--pitch-dia", type=float, default=52.0)
    p_brg.add_argument("--angle", type=float, default=0.0)
    p_brg.set_defaults(func=_cmd_bearing)

    p_208 = sub.add_parser("iso20816", help="ISO 20816-3 / legacy ISO 10816-1 vibration severity classification")
    src = p_208.add_mutually_exclusive_group(required=True)
    src.add_argument("--vel-rms", type=float, help="Broadband RMS velocity (mm/s)")
    src.add_argument("--csv-file", help="Acceleration CSV file to integrate (10-1000 Hz)")
    p_208.add_argument("--time-col", type=int, default=0)
    p_208.add_argument("--value-col", type=int, default=1)
    p_208.add_argument("--machine-class", default="class_2", help="Legacy ISO 10816-1 (class_1..class_4) or ISO 20816-3 (group1_rigid, group1_flexible, group2_rigid, group2_flexible)")
    p_208.set_defaults(func=_cmd_iso20816)

    p_dec = sub.add_parser("identify-decay", help="Extract fn and damping from measured free-decay CSV")
    p_dec.add_argument("csv_file")
    p_dec.add_argument("--time-col", type=int, default=0)
    p_dec.add_argument("--value-col", type=int, default=1)
    p_dec.set_defaults(func=_cmd_identify_decay)

    p_b1 = sub.add_parser("balance1", help="Single-plane rotor balancing calculator")
    p_b1.add_argument("--v0-amp", type=float, required=True)
    p_b1.add_argument("--v0-deg", type=float, required=True)
    p_b1.add_argument("--vt-amp", type=float, required=True)
    p_b1.add_argument("--vt-deg", type=float, required=True)
    p_b1.add_argument("--mt-mass", type=float, required=True)
    p_b1.add_argument("--mt-deg", type=float, default=0.0)
    p_b1.set_defaults(func=_cmd_balance1)

    p_fem = sub.add_parser("fem", help="2D beam/portal frame FEM modal analysis")
    p_fem.add_argument("--structure", choices=["cantilever", "simply_supported", "portal_frame"], default="cantilever")
    p_fem.add_argument("--length", type=float, default=1.0)
    p_fem.add_argument("--height", type=float, default=1.5)
    p_fem.add_argument("--elements", type=int, default=10)
    p_fem.add_argument("--modes", type=int, default=4)
    p_fem.set_defaults(func=_cmd_fem)

    p_pdf = sub.add_parser("compare-pdf", help="Compare two SDOF designs and generate PDF report")
    p_pdf.add_argument("--m1", type=float, default=1.0)
    p_pdf.add_argument("--k1", type=float, default=100.0)
    p_pdf.add_argument("--c1", type=float, default=2.0)
    p_pdf.add_argument("--m2", type=float, default=1.5)
    p_pdf.add_argument("--k2", type=float, default=160.0)
    p_pdf.add_argument("--c2", type=float, default=6.0)
    p_pdf.add_argument("--op-freq", type=float, default=15.0)
    p_pdf.add_argument("--output", default="vibration_comparison_report.pdf")
    p_pdf.set_defaults(func=_cmd_compare_pdf)

    p_r3d = sub.add_parser("render3d", help="Generate all 3D PNG charts and 360-degree GIFs")
    p_r3d.add_argument("--output-dir", default=".")
    p_r3d.add_argument("--no-gifs", action="store_true")
    p_r3d.set_defaults(func=_cmd_render3d)

    p_ana = sub.add_parser("analyze", help="Analyze a CSV vibration time-series file")
    p_ana.add_argument("csv_file")
    p_ana.add_argument("--time-col", type=int, default=0)
    p_ana.add_argument("--value-col", type=int, default=1)
    p_ana.add_argument("--window", choices=["hann", "hamming", "blackman", "rectangular"], default="hann")
    p_ana.add_argument("--peaks", type=int, default=5)
    p_ana.set_defaults(func=_cmd_analyze)

    p_dash = sub.add_parser("dashboard", help="Export mobile-friendly bilingual HTML5 3D vibration lab")
    p_dash.add_argument("--output", default="vibration_dashboard.html")
    p_dash.set_defaults(func=_cmd_dashboard)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main(sys.argv[1:])
