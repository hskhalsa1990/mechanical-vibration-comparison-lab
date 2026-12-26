"""3D diagrams, 3D surface/waterfall charts, and 360-degree rotational GIF animations."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import cm
from matplotlib.collections import PolyCollection
from PIL import Image

from sdof import (
    Oscillator,
    optimal_tmd_den_hartog,
    sdof_phase_space_trajectory,
    tuned_mass_damper_response,
)
from mdof import mdof_chain_system, modal_analysis
from continuous import campbell_diagram_data, plate_modal_analysis
from signals import waterfall_fft_matrix


def _fig_to_pil(fig):
    fig.canvas.draw()
    rgba = np.asarray(fig.canvas.buffer_rgba())
    return Image.fromarray(rgba).convert("P", palette=Image.Palette.ADAPTIVE, colors=192)


def _save_gif(frames, out_path, duration_ms=55):
    frames[0].save(
        str(out_path),
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=True,
    )
    return str(out_path)


def render_sdof_bode_3d(output_path="sdof_bode_3d.png"):
    """Dual 3D surface + floor-contour chart for Magnification and Transmissibility."""
    r = np.linspace(0.05, 2.8, 70)
    z = np.linspace(0.04, 0.65, 55)
    R, Z = np.meshgrid(r, z)
    M = 1.0 / np.sqrt((1.0 - R ** 2) ** 2 + (2.0 * Z * R) ** 2)
    T = np.sqrt((1.0 + (2.0 * Z * R) ** 2) / ((1.0 - R ** 2) ** 2 + (2.0 * Z * R) ** 2))
    M_clip = np.clip(M, 0.0, 12.0)
    T_clip = np.clip(T, 0.0, 12.0)

    fig = plt.figure(figsize=(13.5, 5.8), dpi=160)
    for idx, (surf, title, zlab) in enumerate(
        [(M_clip, "3D Magnification Surface M(r, ζ)", "Magnification M"),
         (T_clip, "3D Base Transmissibility Surface T(r, ζ)", "Transmissibility T")],
        start=1,
    ):
        ax = fig.add_subplot(1, 2, idx, projection="3d")
        s = ax.plot_surface(R, Z, surf, cmap="viridis", edgecolor="none", alpha=0.92, antialiased=True)
        ax.contour(R, Z, surf, zdir="z", offset=-0.5, cmap="viridis", levels=8, linewidths=0.9)
        if idx == 2:
            r_iso = np.full_like(z, np.sqrt(2.0))
            ax.plot(r_iso, z, np.ones_like(z), color="crimson", lw=2.4, label="r = √2 (T = 1)")
            ax.legend(loc="upper right", fontsize=8)
        ax.set_title(title, pad=12, fontsize=11, fontweight="bold")
        ax.set_xlabel("Frequency ratio r = ω/ωn", labelpad=8)
        ax.set_ylabel("Damping ratio ζ", labelpad=8)
        ax.set_zlabel(zlab, labelpad=6)
        ax.set_zlim(-0.5, 12.5)
        ax.view_init(elev=26, azim=-130)
        fig.colorbar(s, ax=ax, shrink=0.58, pad=0.09)

    fig.subplots_adjust(left=0.04, right=0.96, top=0.90, bottom=0.08, wspace=0.14)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_plate_modes_3d(output_path="plate_modes_3d.png"):
    """2x2 3D surface grid of analytical simply-supported rectangular plate modes."""
    plate = plate_modal_analysis(0.6, 0.45, 0.004, 2.0e11, 7850.0, num_modes=4, nx=41, ny=41)
    X, Y = plate["X"], plate["Y"]

    fig = plt.figure(figsize=(12.0, 9.2), dpi=160)
    for idx in range(4):
        ax = fig.add_subplot(2, 2, idx + 1, projection="3d")
        Z = plate["mode_shapes"][idx]
        m, n = plate["mode_indices"][idx]
        fn = plate["fn_hz"][idx]
        ax.plot_surface(X, Y, Z, cmap="coolwarm", edgecolor="none", alpha=0.92, vmin=-1, vmax=1)
        ax.contour(X, Y, Z, zdir="z", offset=-1.15, levels=[0.0], colors="k", linewidths=1.2)
        ax.set_title(f"Plate Mode ({m},{n}) — {fn:.1f} Hz", pad=8, fontsize=10.5, fontweight="bold")
        ax.set_xlabel("x (m)", labelpad=5)
        ax.set_ylabel("y (m)", labelpad=5)
        ax.set_zlabel("Modal W", labelpad=4)
        ax.set_zlim(-1.15, 1.15)
        ax.view_init(elev=28, azim=-52)

    fig.suptitle("3D Rectangular Steel Plate Modal Surfaces (0.60 m × 0.45 m × 4 mm)", fontsize=12.5, fontweight="bold")
    fig.subplots_adjust(left=0.04, right=0.96, top=0.91, bottom=0.05, hspace=0.22, wspace=0.14)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_waterfall_3d(output_path="waterfall_3d.png"):
    """3D run-up waterfall spectrum (RPM vs Frequency vs FFT Amplitude)."""
    fs = 1024
    dur = 3.0
    t = np.arange(0.0, dur, 1.0 / fs)
    # Linear speed run-up from 10 Hz (600 RPM) to 60 Hz (3600 RPM) with 1x + 2x orders + resonance near 35 Hz
    f_inst = 10.0 + (50.0 / dur) * t
    phase1 = 2.0 * np.pi * (10.0 * t + 0.5 * (50.0 / dur) * (t ** 2))
    res_gain = 1.0 + 2.2 / np.sqrt((1.0 - (f_inst / 35.0) ** 2) ** 2 + (2.0 * 0.08 * f_inst / 35.0) ** 2)
    sig = 0.35 * res_gain * np.sin(phase1) + 0.22 * np.sin(2.0 * phase1) + np.random.default_rng(19).normal(0, 0.04, len(t))

    wf = waterfall_fft_matrix(sig, fs, segment_length=256, overlap=0.75, rpm_range=(600, 3600))
    mask = wf["freqs_hz"] <= 150.0
    f = wf["freqs_hz"][mask]
    rpms = wf["rpms"]
    A = wf["amplitude"][:, mask]

    fig = plt.figure(figsize=(10.5, 6.2), dpi=160)
    ax = fig.add_subplot(111, projection="3d")
    verts = []
    colors = cm.plasma(np.linspace(0.1, 0.92, len(rpms)))
    for i in range(len(rpms)):
        xs = np.concatenate([[f[0]], f, [f[-1]]])
        zs = np.concatenate([[0.0], A[i], [0.0]])
        verts.append(list(zip(xs, zs)))
    poly = PolyCollection(verts, facecolors=colors, alpha=0.62, edgecolors="k", linewidths=0.45)
    ax.add_collection3d(poly, zs=rpms, zdir="y")

    ax.plot(rpms / 60.0, rpms, np.full_like(rpms, np.max(A) * 1.02), "--", color="cyan", lw=1.6, label="1× Shaft Order")
    ax.plot(2.0 * rpms / 60.0, rpms, np.full_like(rpms, np.max(A) * 1.02), ":", color="lime", lw=1.6, label="2× Order")
    ax.set_xlim(0, 150)
    ax.set_ylim(rpms[0], rpms[-1])
    ax.set_zlim(0, np.max(A) * 1.1)
    ax.set_xlabel("Frequency (Hz)", labelpad=8)
    ax.set_ylabel("Shaft Speed (RPM)", labelpad=10)
    ax.set_zlabel("Amplitude", labelpad=8)
    ax.set_title("3D Run-Up Waterfall Spectrum (600–3600 RPM, Resonance at 35 Hz)", pad=12, fontweight="bold")
    ax.view_init(elev=26, azim=-62)
    ax.legend(loc="upper left", fontsize=8.5)
    fig.subplots_adjust(left=0.05, right=0.95, top=0.90, bottom=0.08)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_phase_space_3d(output_path="phase_space_3d.png"):
    """3D phase-space spiral (Time, Displacement, Velocity) + Energy trajectory."""
    t = np.linspace(0.0, 4.0, 700)
    configs = [
        ("Light ζ=0.04", Oscillator(1.0, 100.0, 0.8), "#38bdf8"),
        ("Reference ζ=0.15", Oscillator(1.0, 100.0, 3.0), "#f97316"),
        ("Heavy ζ=0.50", Oscillator(1.0, 100.0, 10.0), "#22c55e"),
    ]
    fig = plt.figure(figsize=(13.0, 5.6), dpi=160)
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    ax2 = fig.add_subplot(1, 2, 2, projection="3d")

    for label, osc, col in configs:
        tr = sdof_phase_space_trajectory(osc, t, x0=0.05, v0=0.0)
        x_mm = tr["displacement"] * 1000.0
        v_mms = tr["velocity"] * 1000.0
        ax1.plot(tr["time"], x_mm, v_mms, color=col, lw=1.8, label=label)
        ax2.plot(x_mm, v_mms, tr["energy"] * 1000.0, color=col, lw=1.9, label=label)

    ax1.set_title("3D Time–Displacement–Velocity Phase Spiral", pad=10, fontweight="bold")
    ax1.set_xlabel("Time (s)", labelpad=7)
    ax1.set_ylabel("Displacement (mm)", labelpad=7)
    ax1.set_zlabel("Velocity (mm/s)", labelpad=7)
    ax1.view_init(elev=22, azim=-50)
    ax1.legend(fontsize=8)

    ax2.set_title("3D State–Energy Dissipation Bowl", pad=10, fontweight="bold")
    ax2.set_xlabel("Displacement (mm)", labelpad=7)
    ax2.set_ylabel("Velocity (mm/s)", labelpad=7)
    ax2.set_zlabel("Total Energy (mJ)", labelpad=7)
    ax2.view_init(elev=26, azim=-125)
    ax2.legend(fontsize=8)

    fig.subplots_adjust(left=0.04, right=0.96, top=0.90, bottom=0.08, wspace=0.14)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_tmd_surface_3d(output_path="tmd_surface_3d.png"):
    """3D Tuned Mass Damper peak magnification surface vs tuning ratio and absorber damping."""
    m1, k1, c1, mu = 10.0, 1000.0, 1.0, 0.05
    w1 = np.sqrt(k1 / m1)
    m2 = mu * m1
    opt = optimal_tmd_den_hartog(m1, k1, mu)

    f_ratios = np.linspace(0.75, 1.15, 34)
    z2_vals = np.linspace(0.02, 0.30, 32)
    F, Z2 = np.meshgrid(f_ratios, z2_vals)
    w_sweep = np.linspace(0.65 * w1, 1.35 * w1, 160)
    Peak = np.zeros_like(F)

    for i in range(F.shape[0]):
        for j in range(F.shape[1]):
            w2 = F[i, j] * w1
            k2 = m2 * (w2 ** 2)
            c2 = 2.0 * Z2[i, j] * np.sqrt(m2 * k2)
            amp1, _, _ = tuned_mass_damper_response(m1, k1, c1, m2, k2, c2, w_sweep, force_amplitude=k1)
            Peak[i, j] = np.max(amp1)
    Peak_clip = np.clip(Peak, 0.0, 22.0)

    amp_opt, _, _ = tuned_mass_damper_response(
        m1, k1, c1, opt["absorber_mass"], opt["absorber_stiffness"], opt["absorber_damping"], w_sweep, force_amplitude=k1
    )
    opt_peak = float(np.max(amp_opt))

    fig = plt.figure(figsize=(9.5, 6.2), dpi=160)
    ax = fig.add_subplot(111, projection="3d")
    s = ax.plot_surface(F, Z2, Peak_clip, cmap="magma_r", edgecolor="none", alpha=0.90)
    ax.contour(F, Z2, Peak_clip, zdir="z", offset=0.0, cmap="magma_r", levels=10, linewidths=0.8)
    ax.scatter(
        [opt["tuning_ratio"]],
        [opt["absorber_zeta_opt"]],
        [opt_peak + 0.35],
        color="cyan",
        edgecolor="black",
        s=110,
        zorder=10,
        label=f"Den Hartog Optimal (f={opt['tuning_ratio']:.3f}, ζ2={opt['absorber_zeta_opt']:.3f}, Peak={opt_peak:.2f})",
    )
    ax.set_title("3D Tuned Mass Damper (TMD) Optimization Surface (μ = 5%)", pad=12, fontweight="bold")
    ax.set_xlabel("Tuning ratio ω2/ω1", labelpad=8)
    ax.set_ylabel("Absorber damping ζ2", labelpad=8)
    ax.set_zlabel("Peak magnification", labelpad=6)
    ax.set_zlim(0.0, 22.0)
    ax.view_init(elev=28, azim=-48)
    ax.legend(loc="upper right", fontsize=8.5)
    fig.colorbar(s, ax=ax, shrink=0.58, pad=0.08)
    fig.subplots_adjust(left=0.05, right=0.94, top=0.91, bottom=0.07)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def _draw_3d_spring(ax, z0, z1, x_off=0.0, y_off=0.0, radius=0.14, coils=5, color="slategray"):
    t = np.linspace(0.0, 1.0, coils * 24)
    ang = 2.0 * np.pi * coils * t
    xs = x_off + radius * np.cos(ang)
    ys = y_off + radius * np.sin(ang)
    zs = z0 + (z1 - z0) * t
    ax.plot(xs, ys, zs, color=color, lw=1.6)


def render_mdof_3dof_diagram_3d(output_path="mdof_3dof_diagram_3d.png"):
    """3D Mechanical Schematic + 3D Mode-Shape Stem Diagram for a 3-DOF spring-mass chain."""
    M, _, K = mdof_chain_system([2.0, 1.5, 1.0], [400.0, 300.0, 200.0])
    _, fn, modes = modal_analysis(M, K)

    fig = plt.figure(figsize=(13.2, 5.8), dpi=160)
    ax1 = fig.add_subplot(1, 2, 1, projection="3d")
    # Draw base plate & 3 masses + helical springs
    xx, yy = np.meshgrid([-0.6, 0.6], [-0.6, 0.6])
    ax1.plot_surface(xx, yy, np.zeros_like(xx), color="#334155", alpha=0.65)
    z_levels = [1.0, 2.2, 3.4]
    z_prev = 0.0
    mass_colors = ["#38bdf8", "#f97316", "#22c55e"]
    for idx, (zl, mc) in enumerate(zip(z_levels, mass_colors)):
        _draw_3d_spring(ax1, z_prev, zl - 0.16, color="#94a3b8")
        ax1.bar3d(-0.28, -0.28, zl - 0.16, 0.56, 0.56, 0.32, color=mc, alpha=0.88, edgecolor="k", linewidth=0.6)
        ax1.text(0.42, 0.0, zl, f"m{idx+1}={M[idx, idx]:.1f} kg", fontsize=9, fontweight="bold")
        z_prev = zl + 0.16
    ax1.set_xlim(-0.8, 0.9)
    ax1.set_ylim(-0.8, 0.8)
    ax1.set_zlim(0, 4.0)
    ax1.set_title("3D 3-DOF Mass–Spring Chain Schematic", pad=10, fontweight="bold")
    ax1.set_xlabel("X", labelpad=5)
    ax1.set_ylabel("Y", labelpad=5)
    ax1.set_zlabel("Elevation (DOF)", labelpad=6)
    ax1.view_init(elev=18, azim=-40)

    ax2 = fig.add_subplot(1, 2, 2, projection="3d")
    dof_z = np.array([1.0, 2.0, 3.0])
    for mode_idx in range(3):
        m_y = np.full(3, mode_idx + 1.0)
        amp_x = modes[:, mode_idx]
        ax2.plot(amp_x, m_y, dof_z, "-o", lw=2.4, ms=7, label=f"Mode {mode_idx+1}: {fn[mode_idx]:.2f} Hz")
        ax2.plot(np.zeros(3), m_y, dof_z, "--", color="gray", lw=0.9, alpha=0.7)
        for d in range(3):
            ax2.plot([0.0, amp_x[d]], [mode_idx + 1.0, mode_idx + 1.0], [dof_z[d], dof_z[d]], color="gray", lw=1.0, alpha=0.6)
    ax2.set_xlim(-1.15, 1.15)
    ax2.set_ylim(0.6, 3.4)
    ax2.set_zlim(0.5, 3.5)
    ax2.set_yticks([1, 2, 3])
    ax2.set_zticks([1, 2, 3])
    ax2.set_zticklabels(["DOF 1", "DOF 2", "DOF 3"])
    ax2.set_xlabel("Normalized modal amplitude", labelpad=8)
    ax2.set_ylabel("Mode index", labelpad=8)
    ax2.set_zlabel("Degree of freedom", labelpad=6)
    ax2.set_title("3D 3-DOF Mode Shapes Comparison", pad=10, fontweight="bold")
    ax2.view_init(elev=22, azim=-52)
    ax2.legend(loc="upper left", fontsize=8)

    fig.subplots_adjust(left=0.03, right=0.97, top=0.90, bottom=0.08, wspace=0.12)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_campbell_3d(output_path="campbell_3d.png"):
    """3D Campbell interference diagram showing speed-dependent modes & 1x/2x/3x order crossings."""
    rpms = np.linspace(0.0, 4200.0, 140)
    camp = campbell_diagram_data([18.0, 42.0], rpms, orders=(1.0, 2.0, 3.0), gyroscopic_split=0.18)

    fig = plt.figure(figsize=(10.5, 6.2), dpi=160)
    ax = fig.add_subplot(111, projection="3d")
    for idx, (label, curve) in enumerate(camp["mode_curves"].items()):
        z_lane = np.full_like(rpms, idx * 0.6)
        ax.plot(rpms, z_lane, curve, lw=2.3, label=label)
    for order, o_line in camp["order_lines"].items():
        ax.plot(rpms, np.full_like(rpms, 2.4), o_line, "--", lw=1.8, label=f"{int(order)}× Order")

    # Project crossings onto a clear summary plane
    for c in camp["crossings"]:
        ax.scatter([c["critical_rpm"]], [2.4], [c["freq_hz"]], color="red", s=45, zorder=10)
    ax.set_xlabel("Rotor Speed (RPM)", labelpad=8)
    ax.set_ylabel("Track Layer", labelpad=8)
    ax.set_zlabel("Frequency (Hz)", labelpad=6)
    ax.set_title("3D Campbell & Critical-Speed Crossing Diagram", pad=12, fontweight="bold")
    ax.view_init(elev=24, azim=-60)
    ax.legend(loc="upper left", fontsize=7.5, ncol=2)
    fig.subplots_adjust(left=0.05, right=0.95, top=0.90, bottom=0.08)
    fig.savefig(output_path, dpi=160)
    plt.close(fig)
    return str(output_path)


def render_plate_mode_360_gif(output_path="plate_mode_360.gif", n_frames=60):
    """360-degree rotating 3D plate mode (2,2) animation with synchronized harmonic oscillation."""
    plate = plate_modal_analysis(0.6, 0.45, 0.004, 2.0e11, 7850.0, num_modes=4, nx=33, ny=33)
    X, Y = plate["X"], plate["Y"]
    idx = 2  # Mode (2,2)
    Z_base = plate["mode_shapes"][idx]
    m, n = plate["mode_indices"][idx]
    fn = plate["fn_hz"][idx]

    fig = plt.figure(figsize=(6.4, 5.2), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    frames = []
    for k in range(n_frames):
        ax.clear()
        phase = np.cos(2.0 * np.pi * k / n_frames)
        Z = Z_base * phase
        ax.plot_surface(X, Y, Z, cmap="coolwarm", edgecolor="none", vmin=-1.0, vmax=1.0, alpha=0.92)
        ax.contour(X, Y, Z_base, zdir="z", offset=-1.15, levels=[0.0], colors="k", linewidths=1.0)
        ax.set_zlim(-1.15, 1.15)
        ax.set_xlabel("x (m)")
        ax.set_ylabel("y (m)")
        ax.set_zlabel("Deflection")
        ax.set_title(f"360° Plate Mode ({m},{n}) — {fn:.1f} Hz", fontweight="bold")
        ax.view_init(elev=27, azim=(360.0 * k) / n_frames)
        frames.append(_fig_to_pil(fig))
    plt.close(fig)
    return _save_gif(frames, output_path, duration_ms=55)


def render_rotor_whirl_3d_360_gif(output_path="rotor_whirl_3d_360.gif", n_frames=60):
    """360-degree rotating 3D Jeffcott rotor shaft deflection + disc whirl diagram."""
    z_shaft = np.linspace(0.0, 1.0, 41)
    mode_z = np.sin(np.pi * z_shaft)
    ax_radius = 0.28
    ay_radius = 0.16
    theta_orbit = np.linspace(0.0, 2.0 * np.pi, 100)
    theta_disc = np.linspace(0.0, 2.0 * np.pi, 48)

    fig = plt.figure(figsize=(6.4, 5.2), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    frames = []
    for k in range(n_frames):
        ax.clear()
        phi = 2.0 * np.pi * k / n_frames
        xc = ax_radius * np.cos(phi)
        yc = ay_radius * np.sin(phi)

        # Bearing pedestals at z=0 and z=1
        for zb in (0.0, 1.0):
            ax.plot([0, 0], [-0.35, 0.35], [zb, zb], color="#475569", lw=4.0)
            ax.scatter([0], [0], [zb], color="#0f172a", s=50)

        # Undeformed axis
        ax.plot([0, 0], [0, 0], [0, 1], "--", color="gray", lw=1.0)
        # Whirl orbit ellipse at midspan z=0.5
        ax.plot(ax_radius * np.cos(theta_orbit), ay_radius * np.sin(theta_orbit), np.full_like(theta_orbit, 0.5),
                color="#f97316", lw=1.8, label="Elliptical Whirl Orbit")
        # Deflected 3D shaft centerline
        ax.plot(xc * mode_z, yc * mode_z, z_shaft, color="#0284c7", lw=3.2, label="Deflected Rotor Shaft")
        # Spinning rotor disc at midspan
        disc_r = 0.20
        dx = xc + disc_r * np.cos(theta_disc)
        dy = yc + disc_r * np.sin(theta_disc)
        ax.plot(dx, dy, np.full_like(theta_disc, 0.5), color="#16a34a", lw=2.2)
        ax.plot([xc, xc + disc_r * np.cos(phi)], [yc, yc + disc_r * np.sin(phi)], [0.5, 0.5], color="crimson", lw=2.0)

        ax.set_xlim(-0.45, 0.45)
        ax.set_ylim(-0.45, 0.45)
        ax.set_zlim(0.0, 1.0)
        ax.set_xlabel("X Deflection")
        ax.set_ylabel("Y Deflection")
        ax.set_zlabel("Shaft Axis z/L")
        ax.set_title("360° 3D Jeffcott Rotor Shaft & Orbit Diagram", fontweight="bold")
        ax.view_init(elev=22, azim=-45 + (360.0 * k) / n_frames)
        frames.append(_fig_to_pil(fig))
    plt.close(fig)
    return _save_gif(frames, output_path, duration_ms=55)


def render_phase_space_360_gif(output_path="phase_space_360.gif", n_frames=60):
    """360-degree rotating 3D phase-space spiral animation."""
    t = np.linspace(0.0, 4.0, 500)
    tr1 = sdof_phase_space_trajectory(Oscillator(1.0, 100.0, 0.8), t, x0=0.05)
    tr2 = sdof_phase_space_trajectory(Oscillator(1.0, 100.0, 3.0), t, x0=0.05)

    fig = plt.figure(figsize=(6.4, 5.2), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    frames = []
    for k in range(n_frames):
        ax.clear()
        ax.plot(tr1["time"], tr1["displacement"] * 1000.0, tr1["velocity"] * 1000.0, color="#0284c7", lw=1.8, label="ζ = 0.04")
        ax.plot(tr2["time"], tr2["displacement"] * 1000.0, tr2["velocity"] * 1000.0, color="#f97316", lw=1.8, label="ζ = 0.15")
        ax.set_xlabel("Time (s)")
        ax.set_ylabel("Disp (mm)")
        ax.set_zlabel("Vel (mm/s)")
        ax.set_title("360° 3D Phase-Space Decay Spiral", fontweight="bold")
        ax.legend(loc="upper right", fontsize=8)
        ax.view_init(elev=22, azim=(360.0 * k) / n_frames)
        frames.append(_fig_to_pil(fig))
    plt.close(fig)
    return _save_gif(frames, output_path, duration_ms=55)


def render_tmd_surface_360_gif(output_path="tmd_surface_360.gif", n_frames=60):
    """360-degree rotating 3D Den Hartog TMD optimization surface."""
    m1, k1, c1, mu = 10.0, 1000.0, 1.0, 0.05
    w1 = np.sqrt(k1 / m1)
    m2 = mu * m1
    opt = optimal_tmd_den_hartog(m1, k1, mu)
    f_ratios = np.linspace(0.75, 1.15, 28)
    z2_vals = np.linspace(0.02, 0.30, 26)
    F, Z2 = np.meshgrid(f_ratios, z2_vals)
    w_sweep = np.linspace(0.65 * w1, 1.35 * w1, 120)
    Peak = np.zeros_like(F)
    for i in range(F.shape[0]):
        for j in range(F.shape[1]):
            k2 = m2 * ((F[i, j] * w1) ** 2)
            c2 = 2.0 * Z2[i, j] * np.sqrt(m2 * k2)
            amp1, _, _ = tuned_mass_damper_response(m1, k1, c1, m2, k2, c2, w_sweep, force_amplitude=k1)
            Peak[i, j] = np.max(amp1)
    Peak_clip = np.clip(Peak, 0.0, 22.0)

    fig = plt.figure(figsize=(6.4, 5.2), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    frames = []
    for k in range(n_frames):
        ax.clear()
        ax.plot_surface(F, Z2, Peak_clip, cmap="magma_r", edgecolor="none", alpha=0.9)
        ax.scatter([opt["tuning_ratio"]], [opt["absorber_zeta_opt"]], [9.3], color="cyan", edgecolor="k", s=80, zorder=10)
        ax.set_zlim(0, 22)
        ax.set_xlabel("Tuning ω2/ω1")
        ax.set_ylabel("Damping ζ2")
        ax.set_zlabel("Peak Mag")
        ax.set_title("360° TMD Optimization Surface", fontweight="bold")
        ax.view_init(elev=26, azim=(360.0 * k) / n_frames)
        frames.append(_fig_to_pil(fig))
    plt.close(fig)
    return _save_gif(frames, output_path, duration_ms=55)


def render_waterfall_360_gif(output_path="waterfall_360.gif", n_frames=60):
    """360-degree rotating 3D run-up waterfall spectrum."""
    fs, dur = 1024, 2.5
    t = np.arange(0.0, dur, 1.0 / fs)
    f_inst = 10.0 + (50.0 / dur) * t
    phase1 = 2.0 * np.pi * (10.0 * t + 0.5 * (50.0 / dur) * (t ** 2))
    res_gain = 1.0 + 2.0 / np.sqrt((1.0 - (f_inst / 35.0) ** 2) ** 2 + (2.0 * 0.09 * f_inst / 35.0) ** 2)
    sig = 0.35 * res_gain * np.sin(phase1) + 0.22 * np.sin(2.0 * phase1)

    wf = waterfall_fft_matrix(sig, fs, segment_length=256, overlap=0.72, rpm_range=(600, 3600))
    mask = wf["freqs_hz"] <= 140.0
    f = wf["freqs_hz"][mask]
    rpms = wf["rpms"]
    A = wf["amplitude"][:, mask]
    F_grid, R_grid = np.meshgrid(f, rpms)

    fig = plt.figure(figsize=(6.4, 5.2), dpi=100)
    ax = fig.add_subplot(111, projection="3d")
    frames = []
    for k in range(n_frames):
        ax.clear()
        ax.plot_surface(F_grid, R_grid, A, cmap="plasma", edgecolor="none", alpha=0.92)
        ax.set_xlabel("Freq (Hz)")
        ax.set_ylabel("Speed (RPM)")
        ax.set_zlabel("Amplitude")
        ax.set_title("360° 3D Run-Up Waterfall", fontweight="bold")
        ax.view_init(elev=26, azim=(360.0 * k) / n_frames)
        frames.append(_fig_to_pil(fig))
    plt.close(fig)
    return _save_gif(frames, output_path, duration_ms=55)


def generate_all_3d_assets(output_dir=".", include_gifs=True):
    """Generate all v4 3D PNG diagrams/charts and 360-degree rotational GIFs."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    generated = [
        render_sdof_bode_3d(out / "sdof_bode_3d.png"),
        render_plate_modes_3d(out / "plate_modes_3d.png"),
        render_waterfall_3d(out / "waterfall_3d.png"),
        render_phase_space_3d(out / "phase_space_3d.png"),
        render_tmd_surface_3d(out / "tmd_surface_3d.png"),
        render_mdof_3dof_diagram_3d(out / "mdof_3dof_diagram_3d.png"),
        render_campbell_3d(out / "campbell_3d.png"),
    ]
    if include_gifs:
        generated.extend([
            render_plate_mode_360_gif(out / "plate_mode_360.gif"),
            render_rotor_whirl_3d_360_gif(out / "rotor_whirl_3d_360.gif"),
            render_phase_space_360_gif(out / "phase_space_360.gif"),
            render_tmd_surface_360_gif(out / "tmd_surface_360.gif"),
            render_waterfall_360_gif(out / "waterfall_360.gif"),
        ])
    return generated
