"""Textbook analytical validation benchmarks and v4.1 module tests."""
import numpy as np
import pytest

from vibration_lab import (
    Oscillator,
    acceleration_to_velocity_rms,
    beam_modal_analysis,
    bearing_fault_frequencies,
    cantilever_beam_fem,
    compare_two_designs,
    coulomb_friction_oscillator_rk4,
    duffing_backbone_curve,
    duffing_oscillator_rk4,
    extract_decay_parameters,
    extract_frf_half_power,
    generate_comparison_pdf_report,
    iso_20816_severity,
    match_bearing_faults,
    optimal_tmd_den_hartog,
    order_tracking_analysis,
    portal_frame_fem,
    simply_supported_beam_fem,
    simulate_runup_signal,
    single_plane_balance,
    tuned_mass_damper_response,
    two_plane_balance,
)


def test_textbook_rao_step_overshoot_and_decay_identification():
    """Rao Mechanical Vibrations: M_p = exp(-pi*zeta / sqrt(1 - zeta^2)) and decay extraction."""
    osc = Oscillator(mass=2.0, stiffness=200.0, damping=2.0)  # fn=1.5915 Hz, zeta=0.05
    t = np.linspace(0.0, 6.0, 6001)
    x_step = osc.step_response(t, step_force=20.0)
    x_ss = 20.0 / 200.0
    expected_overshoot = np.exp(-np.pi * osc.zeta / np.sqrt(1.0 - osc.zeta ** 2))
    actual_overshoot = (np.max(x_step) - x_ss) / x_ss
    assert actual_overshoot == pytest.approx(expected_overshoot, rel=1e-3)

    x_free = osc.free_response(t, x0=0.05, v0=0.0)
    extracted = extract_decay_parameters(t, x_free)
    assert extracted["fn_hz"] == pytest.approx(osc.fn, rel=5e-3)
    assert extracted["zeta"] == pytest.approx(osc.zeta, rel=1e-2)
    assert extracted["fit_r_squared"] > 0.999


def test_textbook_half_power_bandwidth_identification():
    """Thomson/Inman: zeta = (f2 - f1) / (2 * f_peak) on light damping FRF."""
    osc = Oscillator(mass=1.0, stiffness=(2.0 * np.pi * 25.0) ** 2, damping=2.0 * 0.03 * (2.0 * np.pi * 25.0))
    freqs = np.linspace(15.0, 35.0, 4001)
    mags = osc.frequency_response(2.0 * np.pi * freqs)
    res = extract_frf_half_power(freqs, mags)
    assert res["f_peak_hz"] == pytest.approx(25.0, abs=0.05)
    assert res["zeta"] == pytest.approx(0.03, rel=2e-2)


def test_textbook_den_hartog_fixed_point_invariant():
    """Den Hartog (1956): Optimal TMD equal peak height = sqrt(1 + 2/mu) at fixed points."""
    m1, k1, mu = 10.0, 1000.0, 0.08
    opt = optimal_tmd_den_hartog(m1, k1, mass_ratio=mu)
    expected_peak = np.sqrt(1.0 + 2.0 / mu)
    w_sweep = np.linspace(0.6 * np.sqrt(k1 / m1), 1.4 * np.sqrt(k1 / m1), 1500)
    amp, _, _ = tuned_mass_damper_response(
        m1, k1, 0.0, opt["absorber_mass"], opt["absorber_stiffness"], opt["absorber_damping"], w_sweep, force_amplitude=k1
    )
    assert np.max(amp) == pytest.approx(expected_peak, rel=0.03)


def test_textbook_bearing_kinematic_identity():
    """Harris Rolling Bearing Analysis: BPFO + BPFI = Nb * fr exactly."""
    res = bearing_fault_frequencies(shaft_rpm=1800.0, num_balls=9, ball_diameter_mm=12.0, pitch_diameter_mm=52.0, contact_angle_deg=15.0)
    assert res["BPFO_hz"] + res["BPFI_hz"] == pytest.approx(9.0 * 30.0, rel=1e-12)
    assert res["FTF_hz"] < res["shaft_hz"]

    freqs = np.linspace(0.0, 300.0, 601)
    amps = np.exp(-((freqs - res["BPFO_hz"]) / 1.0) ** 2)
    matches = match_bearing_faults(freqs, amps, res, tolerance_pct=2.0)
    assert any(m["fault"] == "1x BPFO" for m in matches)


def test_iso_20816_severity_and_velocity_integration():
    assert iso_20816_severity(0.5, "class_2")["zone"] == "A"
    assert iso_20816_severity(2.0, "class_2")["zone"] == "B"
    assert iso_20816_severity(5.0, "class_2")["zone"] == "C"
    assert iso_20816_severity(9.0, "class_2")["zone"] == "D"

    # Sinusoidal acceleration a = A*sin(2*pi*f*t) => v_rms = A / (2*pi*f*sqrt(2)) * 1000 mm/s
    fs = 2048.0
    t = np.arange(0.0, 2.0, 1.0 / fs)
    f = 40.0
    a_amp = 2.0  # m/s^2
    accel = a_amp * np.sin(2.0 * np.pi * f * t)
    v_rms_expected = (a_amp / (2.0 * np.pi * f * np.sqrt(2.0))) * 1000.0
    v_rms = acceleration_to_velocity_rms(accel, fs)
    assert v_rms == pytest.approx(v_rms_expected, rel=0.02)


def test_single_and_two_plane_balancing_exact_cancellation():
    # Single-plane synthetic plant: V = V0 + u*m
    u = 0.5 * np.exp(1j * np.radians(40.0))
    v0 = 4.0 * np.exp(1j * np.radians(120.0))
    mt = 5.0 * np.exp(1j * np.radians(0.0))
    vt = v0 + u * mt
    b1 = single_plane_balance(v0, vt, mt)
    assert b1["predicted_residual"] < 1e-12
    assert abs(v0 + u * b1["correction_phasor"]) < 1e-12

    # Two-plane synthetic plant: V = V0 + A @ m
    A = np.array([[0.8 + 0.2j, -0.1 + 0.3j], [0.2 - 0.1j, 0.7 + 0.4j]])
    v0_2 = np.array([3.0 + 1.0j, -2.0 + 2.5j])
    m1 = 4.0 + 0.0j
    m2 = 4.0 * np.exp(1j * np.radians(90.0))
    v_r1 = v0_2 + A @ np.array([m1, 0.0])
    v_r2 = v0_2 + A @ np.array([0.0, m2])
    b2 = two_plane_balance(v0_2, v_r1, v_r2, m1, m2)
    assert max(b2["predicted_residuals"]) < 1e-12
    assert np.linalg.norm(v0_2 + A @ b2["correction_phasors"]) < 1e-12


def test_order_tracking_runup_detects_resonance():
    t, sig, rpm = simulate_runup_signal(
        sample_rate=1024.0,
        duration=3.0,
        rpm_start=600.0,
        rpm_end=3600.0,
        orders=((1.0, 0.5), (2.0, 0.2)),
        resonance_hz=35.0,
        resonance_zeta=0.06,
        noise_std=0.0,
    )
    ot = order_tracking_analysis(sig, 1024.0, rpm, orders=(1.0, 2.0))
    # 1x crosses 35 Hz at 2100 RPM
    assert ot["peak_summary"][1.0]["peak_rpm"] == pytest.approx(2100.0, abs=150.0)


def test_nonlinear_duffing_backbone_and_coulomb_linear_decay():
    # Duffing hardening shifts frequency upward vs linear
    t = np.linspace(0.0, 4.0, 2001)
    x_lin, _, _ = duffing_oscillator_rk4(1.0, 0.0, 100.0, 0.0, t, np.zeros_like(t), x0=0.5, v0=0.0)
    x_hard, _, _ = duffing_oscillator_rk4(1.0, 0.0, 100.0, 400.0, t, np.zeros_like(t), x0=0.5, v0=0.0)
    wn_bb, fn_bb = duffing_backbone_curve(1.0, 100.0, 400.0, [0.0, 0.5])
    assert wn_bb[1] > wn_bb[0]
    assert np.max(np.abs(x_hard)) == pytest.approx(0.5, rel=1e-3)
    assert not np.allclose(x_lin, x_hard)

    # Coulomb dry friction textbook decay: 4 * F_f / k per cycle
    t_c = np.linspace(0.0, 3.0, 3001)
    coul = coulomb_friction_oscillator_rk4(1.0, 100.0, 0.2, t_c, x0=0.05)
    assert coul["theoretical_decay_per_cycle"] == pytest.approx(0.008)
    # After 2 cycles (~1.2566 s), amplitude should drop by ~0.016 m to ~0.034 m
    idx_2cyc = np.argmin(np.abs(t_c - 4.0 * np.pi / 10.0))
    window_peak = np.max(coul["displacement"][idx_2cyc - 50 : idx_2cyc + 50])
    assert window_peak == pytest.approx(0.05 - 2 * 0.008, abs=0.002)


def test_fem_vs_textbook_euler_bernoulli_beam_and_portal_frame():
    L, E, A, I, rho = 1.0, 2.0e11, 1.0e-4, 8.333e-8, 7850.0
    fem_cant = cantilever_beam_fem(length=L, E=E, A=A, I=I, rho=rho, num_elements=12)
    # Static tip load P = -100 N -> delta = P*L^3 / (3*E*I)
    tip_y_dof = 3 * 12 + 1
    stat = fem_cant.solve_static({tip_y_dof: -100.0})
    delta_exact = -100.0 * (L ** 3) / (3.0 * E * I)
    assert stat["displacements"][tip_y_dof] == pytest.approx(delta_exact, rel=1e-4)

    # Modal frequencies vs analytical Euler-Bernoulli (note: 2D element includes axial mode at ~1262 Hz)
    fem_modes = fem_cant.solve_modal(num_modes=4)
    bending_mask = np.sum(fem_modes["mode_shapes"][1::3, :] ** 2, axis=0) > np.sum(fem_modes["mode_shapes"][0::3, :] ** 2, axis=0)
    bending_freqs = fem_modes["fn_hz"][bending_mask][:3]
    axial_freqs = fem_modes["fn_hz"][~bending_mask]
    ana = beam_modal_analysis(L, E, I, rho * A, boundary="cantilever", num_modes=3)
    assert bending_freqs == pytest.approx(ana["fn_hz"], rel=5e-3)
    assert axial_freqs[0] == pytest.approx(np.sqrt(E / rho) / (4.0 * L), rel=5e-3)

    fem_ss = simply_supported_beam_fem(length=L, E=E, A=A, I=I, rho=rho, num_elements=12)
    ss_res = fem_ss.solve_modal(num_modes=4)
    ss_bend = ss_res["fn_hz"][np.sum(ss_res["mode_shapes"][1::3, :] ** 2, axis=0) > np.sum(ss_res["mode_shapes"][0::3, :] ** 2, axis=0)][:3]
    ana_ss = beam_modal_analysis(L, E, I, rho * A, boundary="simply_supported", num_modes=3)
    assert ss_bend == pytest.approx(ana_ss["fn_hz"], rel=5e-3)

    frame = portal_frame_fem()
    frame_modes = frame.solve_modal(num_modes=3)
    assert np.all(np.diff(frame_modes["fn_hz"]) > 0)


def test_two_design_comparison_and_pdf_report(tmp_path):
    a = Oscillator(1.0, 100.0, 2.0)
    b = Oscillator(1.5, 160.0, 6.0)
    comp = compare_two_designs(a, b, operating_freq_hz=1.6)
    assert comp["design_b"]["transmissibility_at_op"] < comp["design_a"]["transmissibility_at_op"]
    assert comp["deltas"]["transmissibility_at_op_pct_change"] < 0
    pdf_path = tmp_path / "report.pdf"
    out = generate_comparison_pdf_report(a, b, output_pdf=pdf_path, operating_freq_hz=1.6)
    assert pdf_path.exists() and pdf_path.stat().st_size > 5000
    assert out == str(pdf_path)


def test_extract_decay_parameters_noise_robust_python_and_js(tmp_path):
    """12 Hz free decay with 2% Gaussian noise must recover ~12 Hz (not 333 Hz) in Python and JS."""
    import json
    import shutil
    import subprocess
    from dashboard_export import export_interactive_dashboard

    osc = Oscillator(mass=1.0, stiffness=(2.0 * np.pi * 12.0) ** 2, damping=2.0 * 0.04 * (2.0 * np.pi * 12.0))
    t = np.linspace(0.0, 2.0, 2001)  # fs=1000 Hz (1 ms step)
    clean = osc.free_response(t, x0=2.0, v0=0.0)
    rng = np.random.default_rng(123)
    noisy = clean + rng.normal(0.0, 0.02 * 2.0, len(t))

    res = extract_decay_parameters(t, noisy)
    assert res["fn_hz"] == pytest.approx(12.0, rel=0.03)
    assert res["zeta"] == pytest.approx(0.04, rel=0.20)

    if shutil.which("node"):
        html_path = tmp_path / "dash.html"
        export_interactive_dashboard(html_path)
        html_text = html_path.read_text(encoding="utf-8")
        fft_start = html_text.index("function fftRadix2(re, im)")
        decay_end = html_text.index("let uploadedSignal = null;")
        js_funcs = html_text[fft_start:decay_end]
        script = (
            js_funcs
            + f"\nconst t = {json.dumps(t.tolist())};\n"
            + f"const x = {json.dumps(noisy.tolist())};\n"
            + "console.log(JSON.stringify(extractDecayID(t, x)));\n"
        )
        proc = subprocess.run(["node", "-e", script], capture_output=True, text=True, check=True)
        js_res = json.loads(proc.stdout.strip())
        assert js_res["fn"] == pytest.approx(12.0, rel=0.03)
        assert js_res["zeta"] == pytest.approx(0.04, rel=0.20)


def test_dashboard_bearing_preset_matches_default_bpfo(tmp_path):
    """Dashboard bearing preset must match the computed BPFO (103.85 Hz) for default bearing."""
    from dashboard_export import export_interactive_dashboard

    default_bpfo = bearing_fault_frequencies(1800.0, 9, 12.0, 52.0, 0.0)["BPFO_hz"]
    assert default_bpfo == pytest.approx(103.8461538, rel=1e-6)

    html_path = tmp_path / "dash.html"
    export_interactive_dashboard(html_path)
    html_text = html_path.read_text(encoding="utf-8")
    assert "107.3" not in html_text
    assert "214.6" not in html_text
    assert f"BPFO {default_bpfo:.2f} Hz" in html_text
    assert "bpfoDefault = 0.5 * 9 * (1800 / 60) * (1 - 12 / 52)" in html_text


def test_iso_class_1_to_4_labeled_legacy_10816_1(tmp_path):
    """class_1..class_4 must be explicitly labeled as Legacy ISO 10816-1 in API and dashboard."""
    from dashboard_export import export_interactive_dashboard

    for cls in ("class_1", "class_2", "class_3", "class_4"):
        res = iso_20816_severity(1.5, cls)
        assert res["standard"] == "Legacy ISO 10816-1"
        assert "Legacy ISO 10816-1" in res["machine_class_label"]

    for grp in ("group1_rigid", "group1_flexible", "group2_rigid", "group2_flexible"):
        res = iso_20816_severity(1.5, grp)
        assert res["standard"] == "ISO 20816-3"
        assert "ISO 20816-3" in res["machine_class_label"]

    html_path = tmp_path / "dash.html"
    export_interactive_dashboard(html_path)
    html_text = html_path.read_text(encoding="utf-8")
    for roman in ("Class I", "Class II", "Class III", "Class IV"):
        assert f"Legacy ISO 10816-1 {roman}" in html_text

