"""Order tracking and run-up / coast-down vibration analysis."""
import numpy as np

from _utils import finite_array
from signals import spectrogram


def simulate_runup_signal(
    sample_rate=2048.0,
    duration=3.0,
    rpm_start=600.0,
    rpm_end=3600.0,
    orders=((1.0, 1.0), (2.0, 0.35)),
    resonance_hz=None,
    resonance_zeta=0.08,
    noise_std=0.02,
    seed=7,
):
    """Simulate a linear run-up (rpm_start < rpm_end) or coast-down (rpm_start > rpm_end) signal."""
    if sample_rate <= 0 or duration <= 0 or rpm_start < 0 or rpm_end < 0 or noise_std < 0:
        raise ValueError("invalid run-up/coast-down parameters")
    t = np.arange(0.0, duration, 1.0 / sample_rate)
    f0 = rpm_start / 60.0
    f1 = rpm_end / 60.0
    f_inst = f0 + (f1 - f0) * (t / duration)
    rpm_profile = 60.0 * f_inst
    base_phase = 2.0 * np.pi * (f0 * t + 0.5 * (f1 - f0) * (t ** 2) / duration)

    x = np.zeros_like(t)
    for order, amp in orders:
        if order <= 0 or order * max(f0, f1) >= sample_rate / 2.0:
            raise ValueError("harmonic order frequencies must lie below Nyquist")
        gain = 1.0
        if resonance_hz is not None and resonance_hz > 0:
            r = (order * f_inst) / resonance_hz
            gain = 1.0 / np.sqrt((1.0 - r ** 2) ** 2 + (2.0 * resonance_zeta * r) ** 2)
        x += amp * gain * np.sin(order * base_phase)

    x += np.random.default_rng(seed).normal(0.0, noise_std, len(t))
    return t, x, rpm_profile


def order_tracking_analysis(
    signal,
    sample_rate,
    rpm_profile,
    orders=(1.0, 2.0, 3.0),
    segment_length=256,
    overlap=0.75,
    bandwidth_bins=2,
):
    """Track harmonic order amplitudes (1x, 2x, 3x, ...) vs RPM across a run-up or coast-down."""
    x = finite_array(signal, "signal")
    rpm = finite_array(rpm_profile, "rpm_profile")
    if x.ndim != 1 or rpm.shape != x.shape:
        raise ValueError("signal and rpm_profile must be matching 1D arrays")

    freqs, times, S = spectrogram(x, sample_rate, segment_length=segment_length, overlap=overlap)
    n_win = min(int(segment_length), len(x))
    win_sum = np.sum(np.hanning(n_win))
    amp_spec = (2.0 * S) / win_sum
    amp_spec[0, :] *= 0.5
    if n_win % 2 == 0:
        amp_spec[-1, :] *= 0.5

    t_sig = np.arange(len(x), dtype=float) / sample_rate
    frame_rpms = np.interp(times, t_sig, rpm)
    overall_rms = np.sqrt(np.mean(amp_spec ** 2, axis=0))

    order_amplitudes = {}
    peak_summary = {}
    for order in orders:
        o_key = float(order)
        amps = np.zeros(len(times), dtype=float)
        target_freqs = o_key * (frame_rpms / 60.0)
        for j, tf in enumerate(target_freqs):
            if tf >= freqs[-1]:
                amps[j] = 0.0
                continue
            center = int(np.argmin(np.abs(freqs - tf)))
            lo = max(0, center - int(bandwidth_bins))
            hi = min(len(freqs), center + int(bandwidth_bins) + 1)
            amps[j] = float(np.max(amp_spec[lo:hi, j]))
        order_amplitudes[o_key] = amps
        p_idx = int(np.argmax(amps))
        peak_summary[o_key] = {
            "peak_amplitude": float(amps[p_idx]),
            "peak_rpm": float(frame_rpms[p_idx]),
            "peak_freq_hz": float(o_key * frame_rpms[p_idx] / 60.0),
        }

    return {
        "times_s": times,
        "rpms": frame_rpms,
        "overall_rms": overall_rms,
        "order_amplitudes": order_amplitudes,
        "peak_summary": peak_summary,
    }
