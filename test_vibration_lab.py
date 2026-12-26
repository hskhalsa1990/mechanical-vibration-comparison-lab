import json
import numpy as np
import pytest

from dashboard_export import export_interactive_dashboard
import vibration_cli
from vibration_lab import (
    Oscillator,
    beam_modal_analysis,
    campbell_diagram_data,
    compare_systems,
    damped_modal_analysis,
    design_isolator,
    envelope_spectrum,
    fft_spectrum,
    find_spectral_peaks,
    jeffcott_rotor_response,
    load_vibration_csv,
    mdof_chain_system,
    mdof_frequency_response,
    mdof_newmark_integration,
    modal_analysis,
    modal_assurance_criterion,
    newmark_average_acceleration,
    optimal_tmd_den_hartog,
    plate_modal_analysis,
    psd_welch,
    rayleigh_damping_matrix,
    sdof_forced_response,
    sdof_phase_space_trajectory,
    shock_response_spectrum,
    signal_metrics,
    spectrogram,
    synthetic_signal_advanced,
    synthetic_vibration_signal,
    tuned_mass_damper_response,
    waterfall_fft_matrix,
)
from visualization_3d import (
    generate_all_3d_assets,
    render_plate_mode_360_gif,
    render_rotor_whirl_3d_360_gif,
)


# ---- Existing v2 baseline tests ----
def test_natural_frequency():
    assert Oscillator(1, 100).wn == pytest.approx(10)


def test_damping_ratio():
    assert Oscillator(2, 200, 20).zeta == pytest.approx(0.5)


def test_transmissibility_sqrt2():
    assert Oscillator(1, 100, 2).transmissibility(np.sqrt(2)) == pytest.approx(1)


def test_static_response():
    assert sdof_forced_response(Oscillator(2, 100), 0, 10) == pytest.approx(0.1)


def test_free_response_initial_displacement():
    assert Oscillator(1, 100, 1).free_response([0], 0.02)[0] == pytest.approx(0.02)


def test_newmark_zero_force_stays_at_rest():
    t = np.linspace(0, 1, 101)
    u, v, a = newmark_average_acceleration(1, 10, 100, t, np.zeros_like(t))
    assert np.max(np.abs(u)) < 1e-12


def test_compare_systems_keys():
    out = compare_systems({"light": Oscillator(1, 100, 1), "heavy": Oscillator(2, 100, 1)}, np.array([1, 2]))
    assert set(out) == {"light", "heavy"}


def test_invalid_mass():
    with pytest.raises(ValueError):
        Oscillator(0, 10)


def test_fft_finds_frequency():
    t, x = synthetic_vibration_signal(sample_rate=1024, duration=2, components=((64, 1),), noise_std=0)
    f, a = fft_spectrum(x, 1024)
    assert f[np.argmax(a)] == pytest.approx(64)


def test_signal_metrics():
    result = signal_metrics(np.array([-1.0, 1.0, -1.0, 1.0]))
    assert result["rms"] == pytest.approx(1)
    assert result["crest_factor"] == pytest.approx(1)
    assert result["shape_factor"] == pytest.approx(1)
    assert result["kurtosis"] == pytest.approx(1)


def test_spectrogram_shape():
    _, x = synthetic_vibration_signal()
    f, t, S = spectrogram(x, 2048, 256, 0.5)
    assert S.shape == (len(f), len(t))


def test_modal_analysis_sorted():
    wn, fn, modes = modal_analysis(np.eye(2), np.diag([100.0, 400.0]))
    assert fn == pytest.approx([10 / (2 * np.pi), 20 / (2 * np.pi)])


def test_mdof_response_shape():
    M = np.eye(2)
    C = 0.1 * np.eye(2)
    K = np.diag([100.0, 400.0])
    out = mdof_frequency_response(M, C, K, [1.0, 2.0])
    assert out.shape == (2, 2)


def test_bad_fft_sample_rate():
    with pytest.raises(ValueError):
        fft_spectrum(np.ones(8), 0)


# ---- New v3 tests ----
def test_sdof_extended_metrics_and_bode():
    osc = Oscillator(1.0, 100.0, 1.0)  # wn=10, zeta=0.05
    assert osc.q_factor == pytest.approx(10.0)
    assert osc.log_decrement == pytest.approx(2 * np.pi * 0.05 / np.sqrt(1 - 0.05 ** 2))
    assert osc.peak_magnification == pytest.approx(1 / (2 * 0.05 * np.sqrt(1 - 0.05 ** 2)))
    assert osc.resonant_frequency == pytest.approx(10.0 * np.sqrt(1 - 2 * 0.05 ** 2))
    f_lo, f_hi, bw = osc.half_power_bandwidth()
    assert f_lo < osc.fn < f_hi
    assert bw == pytest.approx(f_hi - f_lo)
    mag_db, phase_deg = osc.bode_response([0.0, osc.wn])
    assert mag_db[0] == pytest.approx(0.0)
    assert phase_deg[1] == pytest.approx(-90.0)


def test_sdof_step_impulse_unbalance_and_energy():
    osc = Oscillator(2.0, 200.0, 0.0)  # undamped wn=10
    t = np.linspace(0, 2.0, 501)
    x_step = osc.step_response(t, step_force=20.0)
    assert x_step[0] == pytest.approx(0.0, abs=1e-12)
    assert np.max(x_step) == pytest.approx(0.2, abs=1e-3)  # 2 * x_static for undamped step

    x_imp = osc.impulse_response(t, impulse=2.0)
    assert x_imp[0] == pytest.approx(0.0, abs=1e-12)
    assert np.max(x_imp) == pytest.approx(0.1, abs=1e-3)  # v0/wn = (2/2)/10 = 0.1

    u_unb = osc.rotating_unbalance_response(np.array([0.0, 1e4]), unbalance_mass=0.1, eccentricity=0.05)
    assert u_unb[0] == pytest.approx(0.0)
    assert u_unb[1] == pytest.approx(0.1 * 0.05 / 2.0, rel=1e-4)

    energy = osc.energy_time_history(np.array([0.1, 0.0]), np.array([0.0, 1.0]))
    assert energy["total"] == pytest.approx([1.0, 1.0])


def test_isolator_design_meets_target_transmissibility():
    design = design_isolator(mass=20.0, operating_freq_hz=30.0, target_transmissibility=0.1, damping_ratio=0.05)
    osc = Oscillator(20.0, design["stiffness_n_per_m"], design["damping_n_s_per_m"])
    t_actual = osc.transmissibility(30.0 / osc.fn)
    assert t_actual == pytest.approx(0.1, rel=1e-6)
    assert design["isolation_efficiency_pct"] == pytest.approx(90.0)


def test_tmd_den_hartog_attenuates_resonance():
    m1, k1, c1 = 10.0, 1000.0, 1.0
    tmd = optimal_tmd_den_hartog(m1, k1, mass_ratio=0.05)
    w = np.linspace(5.0, 15.0, 400)
    base_amp = Oscillator(m1, k1, c1).forced_displacement(w, 1.0)
    tmd_amp, _, _ = tuned_mass_damper_response(
        m1, k1, c1, tmd["absorber_mass"], tmd["absorber_stiffness"], tmd["absorber_damping"], w, 1.0
    )
    assert np.max(tmd_amp) < 0.25 * np.max(base_amp)


def test_rayleigh_damping_and_complex_modal_and_mac():
    M = np.diag([2.0, 1.0])
    K = np.array([[300.0, -100.0], [-100.0, 200.0]])
    _, fn, modes_undamped = modal_analysis(M, K)
    C, _, _ = rayleigh_damping_matrix(M, K, fn[0], 0.04, fn[1], 0.06)
    res = damped_modal_analysis(M, C, K)
    assert res["zeta"] == pytest.approx([0.04, 0.06], rel=1e-4)
    assert res["fn_hz"] == pytest.approx(fn, rel=1e-4)
    mac = modal_assurance_criterion(modes_undamped, res["modes"])
    assert mac[0, 0] > 0.99 and mac[1, 1] > 0.99
    assert mac[0, 1] == pytest.approx(0.10, abs=1e-3)


def test_mdof_newmark_matches_sdof_when_decoupled():
    t = np.linspace(0, 1.0, 201)
    f1 = 5.0 * np.sin(2 * np.pi * 3.0 * t)
    u_sdof, _, _ = newmark_average_acceleration(2.0, 1.0, 200.0, t, f1)
    M = np.diag([2.0, 1.0])
    C = np.diag([1.0, 0.5])
    K = np.diag([200.0, 100.0])
    F = np.column_stack([f1, np.zeros_like(f1)])
    u_mdof, _, _ = mdof_newmark_integration(M, C, K, t, F)
    assert u_mdof[:, 0] == pytest.approx(u_sdof, rel=1e-10, abs=1e-12)
    assert np.max(np.abs(u_mdof[:, 1])) < 1e-12


def test_shock_response_spectrum_high_freq_converges_to_peak_pulse():
    t = np.linspace(0.0, 0.2, 1001)
    pulse = np.where(t <= 0.02, 10.0 * np.sin(np.pi * t / 0.02), 0.0)
    srs = shock_response_spectrum(t, pulse, [500.0], damping_ratio=0.05)
    assert srs["max_abs_accel"][0] == pytest.approx(10.0, rel=0.05)


@pytest.mark.parametrize("bc,first_beta_L", [
    ("simply_supported", np.pi),
    ("cantilever", 1.875104),
    ("fixed_fixed", 4.730041),
    ("pinned_fixed", 3.926602),
])
def test_beam_modal_analysis_eigenvalues(bc, first_beta_L):
    res = beam_modal_analysis(1.0, 2.0e11, 1.0e-7, 1.0, boundary=bc, num_modes=3)
    assert res["beta_L"][0] == pytest.approx(first_beta_L, rel=1e-4)
    assert np.all(np.diff(res["fn_hz"]) > 0)


def test_jeffcott_rotor_forward_and_backward_whirl():
    om = np.array([100.0, 150.0])  # between wnx=80 and wny=120 -> backward at 100, forward at 150
    res = jeffcott_rotor_response(1.0, 6400.0, 14400.0, 4.0, 6.0, 0.001, om, orbit_omega=100.0)
    assert list(res["whirl_direction"]) == ["backward", "forward"]
    assert res["orbit_whirl"] == "backward"
    assert len(res["orbit_x"]) == 200


def test_psd_parseval_and_envelope_and_peaks():
    fs = 2048
    t, x = synthetic_signal_advanced(
        sample_rate=fs,
        duration=2.0,
        tones=((40.0, 1.0),),
        impacts=[(0.25 * k, 3.0, 400.0, 40.0) for k in range(1, 7)],
        noise_std=0.01,
        seed=3,
    )
    f_psd, psd = psd_welch(x, fs, segment_length=512, overlap=0.5, window="hann")
    df = f_psd[1] - f_psd[0]
    assert np.sum(psd) * df == pytest.approx(np.var(x), rel=0.15)

    peaks = find_spectral_peaks(f_psd, psd, num_peaks=2, min_separation_hz=20.0)
    assert peaks[0]["freq_hz"] == pytest.approx(40.0, abs=5.0)

    f_env, env_amp, env_time = envelope_spectrum(x, fs, lowcut_hz=250.0, highcut_hz=600.0)
    assert len(env_time) == len(x)
    assert len(f_env) == len(env_amp)
    assert np.max(env_amp) > 0.0


def test_csv_load_cli_and_dashboard(tmp_path, capsys):
    csv_path = tmp_path / "sample.csv"
    t, x = synthetic_vibration_signal(sample_rate=512, duration=1.0, components=((50, 1.0),), noise_std=0.0)
    lines = ["time_s,accel\n"] + [f"{ti},{xi}\n" for ti, xi in zip(t, x)]
    csv_path.write_text("".join(lines), encoding="utf-8")

    t_loaded, x_loaded, fs_loaded = load_vibration_csv(csv_path)
    assert len(t_loaded) == len(t)
    assert fs_loaded == pytest.approx(512.0)

    vibration_cli.main(["analyze", str(csv_path), "--peaks", "2"])
    captured = json.loads(capsys.readouterr().out)
    assert captured["top_peaks"][0]["freq_hz"] == pytest.approx(50.0, abs=1.5)

    dash_file = tmp_path / "dash.html"
    out = export_interactive_dashboard(dash_file)
    assert dash_file.exists()
    text = dash_file.read_text(encoding="utf-8")
    assert "Mechanical Vibration Comparison Lab" in text
    assert "3D &amp; 360° Explorer" in text
    assert out == str(dash_file)


# ---- New v4 tests ----
def test_plate_modal_analysis_frequencies_and_shapes():
    res = plate_modal_analysis(0.6, 0.45, 0.004, 2.0e11, 7850.0, poissons_ratio=0.3, num_modes=4, nx=21, ny=17)
    assert res["mode_indices"][0] == (1, 1)
    assert res["mode_shapes"].shape == (4, 17, 21)
    assert np.all(np.diff(res["fn_hz"]) >= 0)
    assert np.max(np.abs(res["mode_shapes"][0])) == pytest.approx(1.0, rel=1e-2)


def test_campbell_diagram_crossings_and_gyroscopic_split():
    rpms = np.linspace(0.0, 3000.0, 301)
    res = campbell_diagram_data([25.0], rpms, orders=(1.0,), gyroscopic_split=0.0)
    assert len(res["crossings"]) == 1
    assert res["crossings"][0]["critical_rpm"] == pytest.approx(1500.0, rel=1e-3)

    res_split = campbell_diagram_data([25.0], rpms, orders=(1.0,), gyroscopic_split=0.2)
    assert len(res_split["crossings"]) == 2
    assert res_split["crossings"][0]["critical_rpm"] < 1500.0 < res_split["crossings"][1]["critical_rpm"]


def test_waterfall_phase_space_and_mdof_chain():
    t, x = synthetic_vibration_signal(sample_rate=512, duration=1.0, components=((60, 1.0),), noise_std=0.0)
    wf = waterfall_fft_matrix(x, 512, segment_length=128, overlap=0.5, rpm_range=(600, 1800))
    assert wf["amplitude"].shape == (len(wf["rpms"]), len(wf["freqs_hz"]))
    peak_freq = wf["freqs_hz"][np.argmax(wf["amplitude"][0])]
    assert peak_freq == pytest.approx(60.0, abs=4.0)

    osc = Oscillator(1.0, 100.0, 2.0)
    tr = sdof_phase_space_trajectory(osc, np.linspace(0.0, 1.5, 301), x0=0.05)
    assert tr["energy"][-1] < tr["energy"][0]

    M, C, K = mdof_chain_system([1.0, 1.0, 1.0], [100.0, 100.0, 100.0], [1.0, 1.0, 1.0])
    _, fn, _ = modal_analysis(M, K)
    assert len(fn) == 3 and np.all(np.diff(fn) > 0)


def test_cli_plate_campbell_and_3d_rendering(tmp_path, capsys):
    vibration_cli.main(["plate", "--modes", "3"])
    plate_out = json.loads(capsys.readouterr().out)
    assert len(plate_out["modes"]) == 3

    vibration_cli.main(["campbell", "--fn", "20", "--max-rpm", "2400", "--orders", "1"])
    camp_out = json.loads(capsys.readouterr().out)
    assert camp_out["crossings"][0]["critical_rpm"] == pytest.approx(1200.0, rel=1e-2)

    png_files = generate_all_3d_assets(tmp_path, include_gifs=False)
    assert len(png_files) == 7
    for f in png_files:
        assert (tmp_path / f.split("/")[-1]).exists()

    gif1 = render_plate_mode_360_gif(tmp_path / "p360.gif", n_frames=6)
    gif2 = render_rotor_whirl_3d_360_gif(tmp_path / "r360.gif", n_frames=6)
    assert (tmp_path / "p360.gif").stat().st_size > 1000
    assert (tmp_path / "r360.gif").stat().st_size > 1000
    assert gif1.endswith("p360.gif") and gif2.endswith("r360.gif")

