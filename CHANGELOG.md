# Changelog

## v4.1 — Modular Package, Diagnostics, Balancing, Nonlinear, FEM, PDF & Bilingual Mobile UI
- **Package architecture (`vib_lab/` + `pyproject.toml`):** Split monolithic module into `sdof`, `mdof`, `continuous`, `signals`, `identification`, `diagnostics`, `balancing`, `order_tracking`, `nonlinear`, `fem`, `reporting`, `visualization_3d`, `dashboard_export`, and `cli` while preserving root backward-compatible shims.
- **CSV FFT/PSD & Parameter ID:** Added Radix-2 FFT + Welch PSD + Peak table in browser dashboard, plus `extract_decay_parameters` and `extract_frf_half_power`.
- **Diagnostics:** Added `bearing_fault_frequencies` (BPFO, BPFI, BSF, FTF), `match_bearing_faults`, `iso_20816_severity` (Zones A–D), and `acceleration_to_velocity_rms`.
- **Side-by-Side Comparison & PDF:** Added `compare_two_designs`, `generate_comparison_pdf_report`, and browser Print/PDF mode.
- **Balancing, Order Tracking, Nonlinear & FEM:** Added `single_plane_balance`, `two_plane_balance`, `simulate_runup_signal`, `order_tracking_analysis`, `duffing_oscillator_rk4`, `duffing_backbone_curve`, `coulomb_friction_oscillator_rk4`, and `BeamFrameFEM` (`cantilever_beam_fem`, `simply_supported_beam_fem`, `portal_frame_fem`).
- **Validation & CI:** Added `tests/test_textbook_validation.py` and `.github/workflows/ci.yml`.
- **Mobile & Bilingual UI:** Added responsive mobile layout and live **ਪੰਜਾਬੀ / English** switcher to `dashboard_export.py`.

## v4.0 — 3D Diagrams, 360° Rotational Animations & Plate/Campbell Upgrade
- Added 7 3D PNG charts/diagrams, 5 360° rotational GIFs, `plate_modal_analysis`, `campbell_diagram_data`, `waterfall_fft_matrix`, `sdof_phase_space_trajectory`, `mdof_chain_system`, and Tab 5 (`3D & 360° Explorer`).

## v3.0 — Engineering & Interactive Lab Upgrade
- Added extended SDOF metrics, passive isolator sizing, Den Hartog TMD, Rayleigh damping, damped modal analysis, MAC, MDOF Newmark, SRS, Euler-Bernoulli beams, Jeffcott rotor, Welch PSD, Hilbert envelope, CLI, and interactive HTML5 dashboard.

## Enhanced Edition (v2)
- Added FFT amplitude spectrum, STFT spectrogram, time-domain indicators, MDOF modal analysis, synthetic data generator, and automated tests.
