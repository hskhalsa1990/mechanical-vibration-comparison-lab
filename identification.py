"""Parameter identification from measured free-decay and FRF data."""
import numpy as np

from _utils import finite_array


def extract_decay_parameters(time_s, signal, min_peaks=3):
    """Estimate natural frequency (Hz) and damping ratio from a measured free-decay time series.

    Uses FFT dominant-frequency estimation, light zero-phase smoothing, and minimum-distance
    peak suppression so 1-10% broadband noise does not create spurious micro-peaks.
    """
    t = finite_array(time_s, "time_s")
    x = finite_array(signal, "signal")
    if t.ndim != 1 or x.shape != t.shape or len(t) < 10:
        raise ValueError("time_s and signal must be matching 1D arrays of length >= 10")
    if np.any(np.diff(t) <= 0):
        raise ValueError("time_s must be strictly increasing")

    xc = x - np.mean(x)
    dt = float(np.median(np.diff(t)))
    fs = 1.0 / dt

    # 1. Estimate dominant oscillatory frequency via zero-padded Hann-windowed FFT
    n_fft = max(4096, 1 << int(np.ceil(np.log2(len(xc) * 4))))
    spec = np.abs(np.fft.rfft(xc * np.hanning(len(xc)), n=n_fft))
    freqs = np.fft.rfftfreq(n_fft, dt)
    if len(spec) > 1 and np.max(spec[1:]) > 0.0:
        f_dom = float(freqs[1 + int(np.argmax(spec[1:]))])
    else:
        f_dom = 1.0
    samples_per_cycle = max(3.0, fs / max(f_dom, 1e-6))

    # 2. Light zero-phase smoothing (~8% of one oscillation period) to reject crest noise ripples
    win_len = int(round(0.08 * samples_per_cycle))
    if win_len % 2 == 0:
        win_len += 1
    win_len = min(max(1, win_len), max(1, int(0.18 * samples_per_cycle)))
    if win_len >= 3:
        pad_w = win_len // 2
        kernel = np.ones(win_len, dtype=float) / win_len
        xs = np.convolve(np.pad(xc, pad_w, mode="reflect"), kernel, mode="valid")
        xs = np.convolve(np.pad(xs, pad_w, mode="reflect"), kernel, mode="valid")
    else:
        xs = xc

    # 3. Distance-suppressed positive peak picking (greedy highest-first)
    min_dist = max(1, int(round(0.65 * samples_per_cycle)))
    max_xs = float(np.max(xs))
    if max_xs <= 0.0:
        raise ValueError(f"found fewer than {min_peaks} positive oscillation peaks")

    cands = np.where((xs[1:-1] > xs[:-2]) & (xs[1:-1] >= xs[2:]) & (xs[1:-1] > 0.02 * max_xs))[0] + 1
    if len(cands) == 0:
        raise ValueError(f"found fewer than {min_peaks} positive oscillation peaks")

    accepted = []
    for idx_cand in cands[np.argsort(xs[cands])[::-1]]:
        if all(abs(int(idx_cand) - p) >= min_dist for p in accepted):
            accepted.append(int(idx_cand))
    peak_idx = np.array(sorted(accepted), dtype=int)

    if len(peak_idx) < min_peaks:
        raise ValueError(f"found fewer than {min_peaks} positive oscillation peaks")

    peak_times = t[peak_idx]
    peak_amps = xs[peak_idx]
    # Keep decaying peaks well above noise floor (>= 5% of initial cycle amplitude)
    valid = peak_amps > 0.05 * peak_amps[0]
    peak_times = peak_times[valid]
    peak_amps = peak_amps[valid]
    if len(peak_times) < min_peaks:
        raise ValueError("insufficient decaying peaks above noise floor")

    periods = np.diff(peak_times)
    td = float(np.median(periods))
    fd_hz = float(1.0 / td)

    cycle_idx = np.round((peak_times - peak_times[0]) / td)
    log_amps = np.log(peak_amps)
    slope, intercept = np.polyfit(cycle_idx, log_amps, 1)
    log_dec = float(max(0.0, -slope))
    zeta = float(log_dec / np.sqrt((2.0 * np.pi) ** 2 + log_dec ** 2))
    fn_hz = float(fd_hz / np.sqrt(max(1e-12, 1.0 - zeta ** 2)))

    pred = slope * cycle_idx + intercept
    ss_res = float(np.sum((log_amps - pred) ** 2))
    ss_tot = float(np.sum((log_amps - np.mean(log_amps)) ** 2))
    r_squared = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0

    return {
        "fn_hz": fn_hz,
        "fd_hz": fd_hz,
        "zeta": zeta,
        "log_decrement": log_dec,
        "num_peaks": int(len(peak_amps)),
        "fit_r_squared": float(r_squared),
        "peak_times_s": peak_times,
        "peak_amplitudes": peak_amps,
    }


def extract_frf_half_power(freqs_hz, magnitudes):
    """Extract resonant frequency, half-power (-3 dB) bandwidth, Q-factor, and damping ratio."""
    f = finite_array(freqs_hz, "freqs_hz")
    m = finite_array(magnitudes, "magnitudes")
    if f.ndim != 1 or m.shape != f.shape or len(f) < 5:
        raise ValueError("freqs_hz and magnitudes must be matching 1D arrays of length >= 5")
    if np.any(np.diff(f) <= 0) or np.any(m < 0):
        raise ValueError("freqs_hz must be strictly increasing and magnitudes non-negative")

    p_idx = int(np.argmax(m))
    if p_idx == 0 or p_idx == len(f) - 1:
        raise ValueError("resonance peak must lie strictly inside the frequency range")

    f_peak = float(f[p_idx])
    m_peak = float(m[p_idx])
    target = m_peak / np.sqrt(2.0)

    # Search left and right crossings
    left_slice = np.where(m[: p_idx + 1] <= target)[0]
    right_slice = np.where(m[p_idx:] <= target)[0]
    if len(left_slice) == 0 or len(right_slice) == 0:
        raise ValueError("spectrum does not drop below -3 dB on both sides of the peak")

    i_l = int(left_slice[-1])
    f1 = float(np.interp(target, [m[i_l], m[i_l + 1]], [f[i_l], f[i_l + 1]]))

    i_r = p_idx + int(right_slice[0])
    # m decreases across [i_r - 1, i_r], reverse for np.interp
    f2 = float(np.interp(target, [m[i_r], m[i_r - 1]], [f[i_r], f[i_r - 1]]))

    bw = max(1e-12, f2 - f1)
    zeta = float(bw / (2.0 * f_peak))
    q_factor = float(f_peak / bw)
    return {
        "f_peak_hz": f_peak,
        "peak_magnitude": m_peak,
        "f_low_hz": f1,
        "f_high_hz": f2,
        "bandwidth_hz": float(bw),
        "zeta": zeta,
        "q_factor": q_factor,
    }
