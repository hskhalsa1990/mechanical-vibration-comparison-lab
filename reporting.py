"""Side-by-side two-design comparison and multi-page PDF report generation."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages


def _design_summary(osc, freq_hz=None):
    try:
        _, _, bw_hz = osc.half_power_bandwidth()
    except ValueError:
        bw_hz = None
    out = {
        "mass_kg": osc.mass,
        "stiffness_n_per_m": osc.stiffness,
        "damping_n_s_per_m": osc.damping,
        "fn_hz": osc.fn,
        "zeta": osc.zeta,
        "q_factor": osc.q_factor,
        "peak_magnification": osc.peak_magnification,
        "settling_time_2pct_s": osc.settling_time(0.02),
        "half_power_bw_hz": bw_hz,
    }
    if freq_hz is not None and freq_hz > 0:
        r = float(freq_hz) / osc.fn
        out["operating_freq_hz"] = float(freq_hz)
        out["transmissibility_at_op"] = float(osc.transmissibility(r))
        out["isolation_eff_pct"] = float((1.0 - out["transmissibility_at_op"]) * 100.0)
    return out


def compare_two_designs(design_a, design_b, name_a="Design A", name_b="Design B", operating_freq_hz=None):
    """Compare two SDOF Oscillator designs side-by-side with relative deltas."""
    sum_a = _design_summary(design_a, operating_freq_hz)
    sum_b = _design_summary(design_b, operating_freq_hz)

    deltas = {}
    for key in ("fn_hz", "zeta", "peak_magnification", "settling_time_2pct_s", "transmissibility_at_op"):
        if key in sum_a and key in sum_b and np.isfinite(sum_a[key]) and np.isfinite(sum_b[key]) and sum_a[key] != 0:
            deltas[key + "_pct_change"] = float(100.0 * (sum_b[key] - sum_a[key]) / sum_a[key])

    return {
        "name_a": name_a,
        "name_b": name_b,
        "design_a": sum_a,
        "design_b": sum_b,
        "deltas": deltas,
    }


def generate_comparison_pdf_report(
    design_a,
    design_b,
    output_pdf="vibration_comparison_report.pdf",
    name_a="Design A (Baseline)",
    name_b="Design B (Upgraded)",
    operating_freq_hz=None,
    notes=None,
):
    """Generate a 2-page PDF engineering comparison report for two vibration designs."""
    comp = compare_two_designs(design_a, design_b, name_a=name_a, name_b=name_b, operating_freq_hz=operating_freq_hz)
    sa, sb = comp["design_a"], comp["design_b"]
    out_path = Path(output_pdf)

    def _fmt(v):
        if v is None:
            return "N/A"
        if np.isinf(v):
            return "inf"
        return f"{v:.4g}"

    rows = [
        ("Mass (kg)", _fmt(sa["mass_kg"]), _fmt(sb["mass_kg"]), "-"),
        ("Stiffness (N/m)", _fmt(sa["stiffness_n_per_m"]), _fmt(sb["stiffness_n_per_m"]), "-"),
        ("Damping (N*s/m)", _fmt(sa["damping_n_s_per_m"]), _fmt(sb["damping_n_s_per_m"]), "-"),
        ("Natural Freq fn (Hz)", _fmt(sa["fn_hz"]), _fmt(sb["fn_hz"]), _fmt(comp["deltas"].get("fn_hz_pct_change"))),
        ("Damping Ratio zeta", _fmt(sa["zeta"]), _fmt(sb["zeta"]), _fmt(comp["deltas"].get("zeta_pct_change"))),
        ("Q-Factor", _fmt(sa["q_factor"]), _fmt(sb["q_factor"]), "-"),
        ("Peak Magnification", _fmt(sa["peak_magnification"]), _fmt(sb["peak_magnification"]), _fmt(comp["deltas"].get("peak_magnification_pct_change"))),
        ("Settling Time 2% (s)", _fmt(sa["settling_time_2pct_s"]), _fmt(sb["settling_time_2pct_s"]), _fmt(comp["deltas"].get("settling_time_2pct_s_pct_change"))),
    ]
    if operating_freq_hz is not None:
        rows.append((
            f"Transmissibility @ {operating_freq_hz:.1f} Hz",
            _fmt(sa["transmissibility_at_op"]),
            _fmt(sb["transmissibility_at_op"]),
            _fmt(comp["deltas"].get("transmissibility_at_op_pct_change")),
        ))
        rows.append((
            f"Isolation Eff. (%) @ {operating_freq_hz:.1f} Hz",
            _fmt(sa["isolation_eff_pct"]),
            _fmt(sb["isolation_eff_pct"]),
            "-",
        ))

    with PdfPages(str(out_path)) as pdf:
        # Page 1: Executive Comparison Table
        fig = plt.figure(figsize=(8.5, 11.0))
        ax = fig.add_subplot(111)
        ax.axis("off")
        ax.text(0.5, 0.95, "Mechanical Vibration Comparison Lab — Design Report", ha="center", va="top", fontsize=15, fontweight="bold")
        ax.text(0.5, 0.915, f"{name_a}  vs.  {name_b}", ha="center", va="top", fontsize=11.5, color="#334155")

        table = ax.table(
            cellText=rows,
            colLabels=["Parameter", name_a, name_b, "Delta (%)"],
            loc="center",
            bbox=[0.05, 0.30, 0.90, 0.56],
            cellLoc="center",
        )
        table.auto_set_font_size(False)
        table.set_fontsize(9.5)
        for (r, c), cell in table.get_celld().items():
            if r == 0:
                cell.set_facecolor("#0f172a")
                cell.set_text_props(color="white", fontweight="bold")
            elif r % 2 == 0:
                cell.set_facecolor("#f1f5f9")
        footer = notes or "Educational numerical comparison only (SI units); validate engineering decisions independently."
        ax.text(0.05, 0.18, "Engineering Scope Note:\n" + footer, fontsize=9, color="#475569", va="top", wrap=True)
        pdf.savefig(fig)
        plt.close(fig)

        # Page 2: Side-by-Side Bode, Transmissibility & Step Response
        f_max = max(design_a.fn, design_b.fn, operating_freq_hz or 0.0) * 2.5
        f_grid = np.linspace(0.05, max(5.0, f_max), 500)
        om_grid = 2.0 * np.pi * f_grid
        t_grid = np.linspace(0.0, 4.0, 500)

        fig, axes = plt.subplots(3, 1, figsize=(8.5, 11.0))
        mag_a, _ = design_a.bode_response(om_grid)
        mag_b, _ = design_b.bode_response(om_grid)
        axes[0].plot(f_grid, mag_a, label=name_a, lw=2)
        axes[0].plot(f_grid, mag_b, label=name_b, lw=2)
        axes[0].set_title("Bode Magnitude Comparison", fontweight="bold")
        axes[0].set_ylabel("Magnitude (dB)")
        axes[0].grid(True, alpha=0.4)
        axes[0].legend()

        tr_a = design_a.transmissibility(f_grid / design_a.fn)
        tr_b = design_b.transmissibility(f_grid / design_b.fn)
        axes[1].semilogy(f_grid, tr_a, label=name_a, lw=2)
        axes[1].semilogy(f_grid, tr_b, label=name_b, lw=2)
        if operating_freq_hz:
            axes[1].axvline(operating_freq_hz, color="crimson", ls="--", label=f"Op Speed {operating_freq_hz:.1f} Hz")
        axes[1].set_title("Base Transmissibility Comparison", fontweight="bold")
        axes[1].set_xlabel("Frequency (Hz)")
        axes[1].set_ylabel("Transmissibility T")
        axes[1].grid(True, which="both", alpha=0.4)
        axes[1].legend()

        step_a = design_a.step_response(t_grid, step_force=10.0) * 1000.0
        step_b = design_b.step_response(t_grid, step_force=10.0) * 1000.0
        axes[2].plot(t_grid, step_a, label=name_a, lw=2)
        axes[2].plot(t_grid, step_b, label=name_b, lw=2)
        axes[2].set_title("Step Response (10 N) Comparison", fontweight="bold")
        axes[2].set_xlabel("Time (s)")
        axes[2].set_ylabel("Displacement (mm)")
        axes[2].grid(True, alpha=0.4)
        axes[2].legend()

        fig.tight_layout(pad=2.0)
        pdf.savefig(fig)
        plt.close(fig)

    return str(out_path)
