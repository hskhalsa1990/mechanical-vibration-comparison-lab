"""Mechanical Vibration Comparison Lab (v4.1) — modular engineering package."""

from sdof import (
    Oscillator,
    compare_systems,
    design_isolator,
    newmark_average_acceleration,
    optimal_tmd_den_hartog,
    sdof_forced_response,
    sdof_phase_space_trajectory,
    shock_response_spectrum,
    tuned_mass_damper_response,
)
from mdof import (
    damped_modal_analysis,
    mdof_chain_system,
    mdof_frequency_response,
    mdof_newmark_integration,
    modal_analysis,
    modal_assurance_criterion,
    rayleigh_damping_matrix,
)
from continuous import (
    beam_modal_analysis,
    campbell_diagram_data,
    jeffcott_rotor_response,
    plate_modal_analysis,
)
from signals import (
    envelope_spectrum,
    fft_spectrum,
    find_spectral_peaks,
    load_vibration_csv,
    psd_welch,
    signal_metrics,
    spectrogram,
    synthetic_signal_advanced,
    synthetic_vibration_signal,
    waterfall_fft_matrix,
)
from identification import extract_decay_parameters, extract_frf_half_power
from diagnostics import (
    acceleration_to_velocity_rms,
    bearing_fault_frequencies,
    iso_20816_severity,
    match_bearing_faults,
)
from balancing import single_plane_balance, two_plane_balance
from order_tracking import order_tracking_analysis, simulate_runup_signal
from nonlinear import (
    coulomb_friction_oscillator_rk4,
    duffing_backbone_curve,
    duffing_oscillator_rk4,
)
from fem import (
    BeamFrameFEM,
    cantilever_beam_fem,
    portal_frame_fem,
    simply_supported_beam_fem,
)
from reporting import compare_two_designs, generate_comparison_pdf_report

__all__ = [
    "Oscillator",
    "BeamFrameFEM",
    "acceleration_to_velocity_rms",
    "beam_modal_analysis",
    "bearing_fault_frequencies",
    "campbell_diagram_data",
    "cantilever_beam_fem",
    "compare_systems",
    "compare_two_designs",
    "coulomb_friction_oscillator_rk4",
    "damped_modal_analysis",
    "design_isolator",
    "duffing_backbone_curve",
    "duffing_oscillator_rk4",
    "envelope_spectrum",
    "extract_decay_parameters",
    "extract_frf_half_power",
    "fft_spectrum",
    "find_spectral_peaks",
    "generate_comparison_pdf_report",
    "iso_20816_severity",
    "jeffcott_rotor_response",
    "load_vibration_csv",
    "match_bearing_faults",
    "mdof_chain_system",
    "mdof_frequency_response",
    "mdof_newmark_integration",
    "modal_analysis",
    "modal_assurance_criterion",
    "newmark_average_acceleration",
    "optimal_tmd_den_hartog",
    "order_tracking_analysis",
    "plate_modal_analysis",
    "portal_frame_fem",
    "psd_welch",
    "rayleigh_damping_matrix",
    "sdof_forced_response",
    "sdof_phase_space_trajectory",
    "shock_response_spectrum",
    "signal_metrics",
    "simply_supported_beam_fem",
    "simulate_runup_signal",
    "single_plane_balance",
    "spectrogram",
    "synthetic_signal_advanced",
    "synthetic_vibration_signal",
    "tuned_mass_damper_response",
    "two_plane_balance",
    "waterfall_fft_matrix",
]
