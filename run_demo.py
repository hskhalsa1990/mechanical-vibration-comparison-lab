"""Generate reproducible v3 vibration analysis plots, CSV datasets, and interactive HTML lab."""
import csv
import numpy as np
import matplotlib.pyplot as plt

from dashboard_export import export_interactive_dashboard
from visualization_3d import generate_all_3d_assets
from vibration_lab import (
    Oscillator,
    beam_modal_analysis,
    compare_systems,
    damped_modal_analysis,
    design_isolator,
    envelope_spectrum,
    fft_spectrum,
    find_spectral_peaks,
    jeffcott_rotor_response,
    modal_analysis,
    optimal_tmd_den_hartog,
    psd_welch,
    rayleigh_damping_matrix,
    shock_response_spectrum,
    signal_metrics,
    spectrogram,
    synthetic_signal_advanced,
    synthetic_vibration_signal,
    tuned_mass_damper_response,
    simulate_runup_signal,
    order_tracking_analysis,
    duffing_oscillator_rk4,
    coulomb_friction_oscillator_rk4,
    cantilever_beam_fem,
    portal_frame_fem,
    bearing_fault_frequencies,
    iso_20816_severity,
    generate_comparison_pdf_report,
)

# 1. SDOF Bode comparison (magnitude + phase)
systems = {
    "Light / low damping": Oscillator(0.8, 100.0, 1.2),
    "Reference": Oscillator(1.0, 100.0, 2.0),
    "Heavy / higher damping": Oscillator(1.5, 100.0, 3.5),
}
omega = np.linspace(0.2, 28.0, 600)
freq_hz = omega / (2.0 * np.pi)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6.5), sharex=True)
for name, osc in systems.items():
    mag_db, phase_deg = osc.bode_response(omega)
    ax1.plot(freq_hz, mag_db, label=f"{name} (fn={osc.fn:.2f} Hz, ζ={osc.zeta:.2f})")
    ax2.plot(freq_hz, phase_deg, label=name)
ax1.set_ylabel("Magnitude (dB)")
ax1.set_title("SDOF Frequency-Response Comparison (Bode Magnitude & Phase)")
ax1.grid(True, alpha=0.4)
ax1.legend()
ax2.set_xlabel("Excitation frequency (Hz)")
ax2.set_ylabel("Phase (deg)")
ax2.grid(True, alpha=0.4)
fig.tight_layout()
fig.savefig("frequency_comparison_upgraded.png", dpi=160)
plt.close(fig)

# 2. Classic FFT & Spectrogram + Advanced Signal PSD & Envelope Spectrum
t, x = synthetic_vibration_signal()
f, amp = fft_spectrum(x, 2048)
plt.figure(figsize=(9, 4))
plt.plot(f, amp)
plt.xlim(0, 200)
plt.xlabel("Frequency (Hz)")
plt.ylabel("Amplitude")
plt.title("Synthetic Vibration FFT Spectrum")
plt.grid(True, alpha=0.4)
plt.tight_layout()
plt.savefig("fft_spectrum.png", dpi=160)
plt.close()

sf, st, S = spectrogram(x, 2048, 256, 0.75)
plt.figure(figsize=(9, 4))
plt.pcolormesh(st, sf, S, shading="auto")
plt.ylim(0, 250)
plt.xlabel("Time (s)")
plt.ylabel("Frequency (Hz)")
plt.title("Vibration Spectrogram")
plt.colorbar(label="Magnitude")
plt.tight_layout()
plt.savefig("vibration_spectrogram.png", dpi=160)
plt.close()

t_adv, x_adv = synthetic_signal_advanced(
    sample_rate=2048,
    duration=2.0,
    tones=((35.0, 0.8), (110.0, 0.3)),
    chirp=(50.0, 180.0, 0.35),
    impacts=[(0.4, 2.5, 420.0, 28.0), (0.9, 2.5, 420.0, 28.0), (1.4, 2.5, 420.0, 28.0)],
    noise_std=0.05,
    seed=11,
)
f_psd, psd = psd_welch(x_adv, 2048, segment_length=512, overlap=0.5)
f_env, env_amp, _ = envelope_spectrum(x_adv, 2048, lowcut_hz=250.0, highcut_hz=650.0)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 6))
ax1.semilogy(f_psd, np.maximum(psd, 1e-12))
ax1.set_xlim(0, 600)
ax1.set_ylabel("PSD (unit²/Hz)")
ax1.set_title("Welch PSD & Bandpass Hilbert Envelope Spectrum (Advanced Signal)")
ax1.grid(True, alpha=0.4)
ax2.plot(f_env, env_amp, color="tab:orange")
ax2.set_xlim(0, 40)
ax2.set_xlabel("Frequency (Hz)")
ax2.set_ylabel("Envelope Amplitude")
ax2.grid(True, alpha=0.4)
fig.tight_layout()
fig.savefig("envelope_and_psd.png", dpi=160)
plt.close(fig)

# 3. MDOF Modal Shapes + Rayleigh Damped Modal Summary
M = np.diag([2.0, 1.0])
K = np.array([[300.0, -100.0], [-100.0, 200.0]])
wn, fn, modes = modal_analysis(M, K)
C_ray, alpha_r, beta_r = rayleigh_damping_matrix(M, K, fn[0], 0.03, fn[1], 0.05)
damped_modes = damped_modal_analysis(M, C_ray, K)
plt.figure(figsize=(7, 4))
positions = np.arange(1, 3)
for i in range(modes.shape[1]):
    plt.plot(positions, modes[:, i], marker="o", label=f"Mode {i+1}: {fn[i]:.2f} Hz (ζ={damped_modes['zeta'][i]:.3f})")
plt.xticks(positions, ["DOF 1", "DOF 2"])
plt.ylabel("Normalized modal amplitude")
plt.title("Two-DOF Mode Shapes (with Rayleigh Modal Damping)")
plt.grid(True, alpha=0.4)
plt.legend()
plt.tight_layout()
plt.savefig("mdof_mode_shapes.png", dpi=160)
plt.close()

# 4. Tuned Mass Damper (Den Hartog) Comparison
m1, k1, c1 = 10.0, 1000.0, 2.0
opt_tmd = optimal_tmd_den_hartog(m1, k1, mass_ratio=0.05)
w_tmd = np.linspace(4.0, 16.0, 500)
x_no_tmd = Oscillator(m1, k1, c1).forced_displacement(w_tmd, force_amplitude=1.0)
x_with_tmd, _, _ = tuned_mass_damper_response(
    m1, k1, c1, opt_tmd["absorber_mass"], opt_tmd["absorber_stiffness"], opt_tmd["absorber_damping"], w_tmd, 1.0
)
plt.figure(figsize=(9, 4.5))
plt.plot(w_tmd / (2 * np.pi), x_no_tmd * 1000.0, "--", label="Primary SDOF only")
plt.plot(w_tmd / (2 * np.pi), x_with_tmd * 1000.0, label="With Den Hartog Optimal TMD (μ=5%)")
plt.xlabel("Excitation frequency (Hz)")
plt.ylabel("Primary amplitude (mm/N)")
plt.title("Tuned Mass Damper Attenuation Comparison")
plt.grid(True, alpha=0.4)
plt.legend()
plt.tight_layout()
plt.savefig("tmd_absorber_comparison.png", dpi=160)
plt.close()

# 5. Euler-Bernoulli Beam Mode Shapes
beam_ss = beam_modal_analysis(1.0, 2.0e11, 8.333e-8, 0.785, boundary="simply_supported", num_modes=3)
beam_cant = beam_modal_analysis(1.0, 2.0e11, 8.333e-8, 0.785, boundary="cantilever", num_modes=3)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
for i in range(3):
    ax1.plot(beam_ss["x"], beam_ss["modes"][:, i], label=f"Mode {i+1}: {beam_ss['fn_hz'][i]:.1f} Hz")
    ax2.plot(beam_cant["x"], beam_cant["modes"][:, i], label=f"Mode {i+1}: {beam_cant['fn_hz'][i]:.1f} Hz")
ax1.set_title("Simply-Supported Beam Modes")
ax1.set_xlabel("Position x (m)")
ax1.set_ylabel("Normalized deflection")
ax1.grid(True, alpha=0.4)
ax1.legend(fontsize=8)
ax2.set_title("Cantilever Beam Modes")
ax2.set_xlabel("Position x (m)")
ax2.grid(True, alpha=0.4)
ax2.legend(fontsize=8)
fig.tight_layout()
fig.savefig("beam_modes_upgraded.png", dpi=160)
plt.close(fig)

# 6. Anisotropic Jeffcott Rotor Whirl & Orbit
om_rot = np.linspace(20.0, 220.0, 400)
rot_fwd = jeffcott_rotor_response(1.0, 6400.0, 14400.0, 8.0, 12.0, 0.002, om_rot, orbit_omega=150.0)
rot_bwd = jeffcott_rotor_response(1.0, 6400.0, 14400.0, 8.0, 12.0, 0.002, om_rot, orbit_omega=100.0)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 4.2))
ax1.plot(rot_fwd["freq_hz"], rot_fwd["amp_x"] * 1000.0, label="|X| (kx)")
ax1.plot(rot_fwd["freq_hz"], rot_fwd["amp_y"] * 1000.0, label="|Y| (ky)")
ax1.axvline(rot_fwd["critical_hz_x"], ls=":", color="tab:blue", alpha=0.7)
ax1.axvline(rot_fwd["critical_hz_y"], ls=":", color="tab:orange", alpha=0.7)
ax1.set_xlabel("Spin speed (Hz)")
ax1.set_ylabel("Amplitude (mm)")
ax1.set_title("Anisotropic Jeffcott Rotor Frequency Sweep")
ax1.grid(True, alpha=0.4)
ax1.legend()
ax2.plot(rot_fwd["orbit_x"] * 1000.0, rot_fwd["orbit_y"] * 1000.0, label=f"150 rad/s ({rot_fwd['orbit_whirl']})")
ax2.plot(rot_bwd["orbit_x"] * 1000.0, rot_bwd["orbit_y"] * 1000.0, label=f"100 rad/s ({rot_bwd['orbit_whirl']})")
ax2.set_aspect("equal", "box")
ax2.set_xlabel("x (mm)")
ax2.set_ylabel("y (mm)")
ax2.set_title("2D Rotor Orbits")
ax2.grid(True, alpha=0.4)
ax2.legend()
fig.tight_layout()
fig.savefig("rotor_orbit_upgraded.png", dpi=160)
plt.close(fig)

# 7. Shock Response Spectrum (half-sine pulse)
t_srs = np.linspace(0.0, 0.25, 1000)
pulse = np.where(t_srs <= 0.02, 50.0 * np.sin(np.pi * t_srs / 0.02), 0.0)
srs = shock_response_spectrum(t_srs, pulse, np.geomspace(5.0, 200.0, 60), damping_ratio=0.05)
plt.figure(figsize=(8.5, 4.2))
plt.loglog(srs["freq_hz"], srs["max_abs_accel"], label="Max absolute accel (ζ=5%)")
plt.loglog(srs["freq_hz"], srs["pseudo_accel"], "--", label="Pseudo-accel")
plt.xlabel("Natural frequency (Hz)")
plt.ylabel("Peak acceleration (m/s²)")
plt.title("Shock Response Spectrum (20 ms Half-Sine Pulse, 50 m/s²)")
plt.grid(True, which="both", alpha=0.4)
plt.legend()
plt.tight_layout()
plt.savefig("shock_response_spectrum.png", dpi=160)
plt.close()

# 8. Export CSVs & Offline Interactive HTML5 Dashboard
with open("synthetic_vibration_data.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["time_s", "acceleration_illustrative"])
    writer.writerows(zip(t, x))

with open("synthetic_vibration_advanced.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file)
    writer.writerow(["time_s", "acceleration_illustrative"])
    writer.writerows(zip(t_adv, x_adv))

dash_path = export_interactive_dashboard("vibration_dashboard.html")
assets_3d = generate_all_3d_assets(".", include_gifs=True)

# 9. Order tracking run-up & coast-down plot
t_ru, sig_ru, rpm_ru = simulate_runup_signal(1024.0, 3.0, 600.0, 3600.0, orders=((1.0, 0.6), (2.0, 0.25), (3.0, 0.12)), resonance_hz=35.0, resonance_zeta=0.07)
ot = order_tracking_analysis(sig_ru, 1024.0, rpm_ru, orders=(1.0, 2.0, 3.0))
plt.figure(figsize=(8.8, 4.3))
for order, amps in ot["order_amplitudes"].items():
    plt.plot(ot["rpms"], amps, lw=2.0, label=f"{int(order)}× Order (peak @ {ot['peak_summary'][order]['peak_rpm']:.0f} RPM)")
plt.xlabel("Shaft Speed (RPM)")
plt.ylabel("Tracked Order Amplitude")
plt.title("Run-Up Order Tracking Analysis (600–3600 RPM, Resonance at 35 Hz)")
plt.grid(True, alpha=0.4)
plt.legend()
plt.tight_layout()
plt.savefig("runup_coastdown_orders.png", dpi=160)
plt.close()

# 10. Nonlinear Duffing & Coulomb friction plot
t_nl = np.linspace(0.0, 3.5, 1800)
x_lin, _, _ = duffing_oscillator_rk4(1.0, 0.0, 100.0, 0.0, t_nl, np.zeros_like(t_nl), x0=0.45)
x_duf, _, _ = duffing_oscillator_rk4(1.0, 0.0, 100.0, 500.0, t_nl, np.zeros_like(t_nl), x0=0.45)
coul = coulomb_friction_oscillator_rk4(1.0, 100.0, 0.25, t_nl, x0=0.05)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
ax1.plot(t_nl[:800], x_lin[:800], "--", label="Linear (k3=0)")
ax1.plot(t_nl[:800], x_duf[:800], label="Hardening Duffing (k3=500)")
ax1.set_title("Duffing Oscillator Free Vibration")
ax1.set_xlabel("Time (s)")
ax1.set_ylabel("Displacement (m)")
ax1.grid(True, alpha=0.4)
ax1.legend()
ax2.plot(coul["time"], coul["displacement"] * 1000.0, color="tab:orange", label="Coulomb Friction Decay")
ax2.axhline(coul["dead_band_displacement"] * 1000.0, ls=":", color="gray", label="Dead-band ±Ff/k")
ax2.axhline(-coul["dead_band_displacement"] * 1000.0, ls=":", color="gray")
ax2.set_title("Dry Friction Linear Envelope Decay")
ax2.set_xlabel("Time (s)")
ax2.set_ylabel("Displacement (mm)")
ax2.grid(True, alpha=0.4)
ax2.legend()
fig.tight_layout()
fig.savefig("nonlinear_duffing_coulomb.png", dpi=160)
plt.close(fig)

# 11. 2D Beam & Portal Frame FEM modes
fem_beam = cantilever_beam_fem(length=1.0, num_elements=12)
bm_res = fem_beam.solve_modal(num_modes=3)
frame = portal_frame_fem()
fr_res = frame.solve_modal(num_modes=2)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2))
xs_fem = fem_beam.nodes[:, 0]
for m_idx in range(3):
    v_dof = bm_res["mode_shapes"][1::3, m_idx]
    ax1.plot(xs_fem, v_dof / np.max(np.abs(v_dof)), "-o", ms=3.5, label=f"FEM Mode {m_idx+1}: {bm_res['fn_hz'][m_idx]:.1f} Hz")
ax1.set_title("FEM Cantilever Beam Modes (12 Elements)")
ax1.set_xlabel("x (m)")
ax1.set_ylabel("Normalized deflection")
ax1.grid(True, alpha=0.4)
ax1.legend(fontsize=8)
u_fr = fr_res["mode_shapes"][0::3, 0] * 0.25
v_fr = fr_res["mode_shapes"][1::3, 0] * 0.25
ax2.plot(frame.nodes[:, 0], frame.nodes[:, 1], "--o", color="gray", ms=3, label="Undeformed Frame")
ax2.plot(frame.nodes[:, 0] + u_fr, frame.nodes[:, 1] + v_fr, "-o", color="tab:blue", ms=4, label=f"Mode 1: {fr_res['fn_hz'][0]:.1f} Hz")
ax2.set_title("2D Portal Frame FEM Mode 1")
ax2.set_xlabel("X (m)")
ax2.set_ylabel("Y (m)")
ax2.set_aspect("equal", "box")
ax2.grid(True, alpha=0.4)
ax2.legend(fontsize=8)
fig.tight_layout()
fig.savefig("fem_frame_beam_modes.png", dpi=160)
plt.close(fig)

# 12. Side-by-side PDF Comparison Report
design_a = Oscillator(1.0, 100.0, 2.0)
design_b = Oscillator(1.5, 160.0, 6.0)
pdf_path = generate_comparison_pdf_report(design_a, design_b, output_pdf="vibration_comparison_report.pdf", operating_freq_hz=12.0)

iso_example = design_isolator(mass=25.0, operating_freq_hz=30.0, target_transmissibility=0.1, damping_ratio=0.05)
print("Signal metrics:", {k: round(v, 4) for k, v in signal_metrics(x).items()})
print("Top FFT peaks:", find_spectral_peaks(f, amp, num_peaks=3))
print("MDOF Natural frequencies (Hz):", [round(v, 3) for v in fn])
print("Bearing faults (1800 RPM):", bearing_fault_frequencies(1800, 9, 12.0, 52.0))
print("ISO 20816 (1.8 mm/s):", iso_20816_severity(1.8, "class_2"))
print("Isolator example (25 kg @ 30 Hz, T=0.1):", {k: round(v, 4) for k, v in iso_example.items()})
print("Generated interactive dashboard:", dash_path)
print("Generated PDF comparison report:", pdf_path)
print("Generated 3D & 360° assets:", len(assets_3d), assets_3d)


