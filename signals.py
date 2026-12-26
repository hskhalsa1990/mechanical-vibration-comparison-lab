"""Vibration signal metrics, FFT, Welch PSD, Hilbert envelope, STFT spectrogram, waterfall, and CSV I/O."""
import csv
import numpy as np

from _utils import finite_array, get_window


def signal_metrics(signal):
    """Return time-domain condition indicators for a 1D signal."""
    x = finite_array(signal, "signal")
    if x.ndim != 1 or len(x) < 2:
        raise ValueError("signal must be a 1D array with at least two samples")
    mean = float(np.mean(x))
    rms = float(np.sqrt(np.mean(x * x)))
    peak = float(np.max(np.abs(x)))
    abs_mean = float(np.mean(np.abs(x)))
    sqrt_abs_mean = float(np.mean(np.sqrt(np.abs(x))) ** 2)
    centered = x - mean
    std = float(np.std(x))
    variance = float(std ** 2)
    return {
        "mean": mean,
        "std": std,
        "variance": variance,
        "rms": rms,
        "peak": peak,
        "peak_to_peak": float(np.ptp(x)),
        "crest_factor": peak / rms if rms else 0.0,
        "shape_factor": rms / abs_mean if abs_mean else 0.0,
        "impulse_factor": peak / abs_mean if abs_mean else 0.0,
        "clearance_factor": peak / sqrt_abs_mean if sqrt_abs_mean else 0.0,
        "skewness": float(np.mean(centered ** 3) / (std ** 3)) if std else 0.0,
        "kurtosis": float(np.mean(centered ** 4) / (std ** 4)) if std else 0.0,
    }


def fft_spectrum(signal, sample_rate, window="hann", remove_mean=True):
    """Single-sided amplitude spectrum; returns frequency (Hz), amplitude."""
    x = finite_array(signal, "signal")
    if x.ndim != 1 or len(x) < 4:
        raise ValueError("signal must be 1D with at least four samples")
    if not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if remove_mean:
        x = x - np.mean(x)
    w = get_window(len(x), window)
    scale = np.sum(w)
    spectrum = np.abs(np.fft.rfft(x * w)) / scale
    if len(x) % 2 == 0:
        spectrum[1:-1] *= 2.0
    else:
        spectrum[1:] *= 2.0
    return np.fft.rfftfreq(len(x), 1.0 / sample_rate), spectrum


def psd_welch(signal, sample_rate, segment_length=256, overlap=0.5, window="hann", scale="density"):
    """Welch-averaged single-sided Power Spectral Density (unit^2/Hz) or Power Spectrum (unit^2)."""
    x = finite_array(signal, "signal")
    if x.ndim != 1 or len(x) < 4:
        raise ValueError("signal must be 1D with at least four samples")
    if not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    if not 0.0 <= overlap < 1.0:
        raise ValueError("overlap must satisfy 0 <= overlap < 1")
    if scale not in ("density", "spectrum"):
        raise ValueError("scale must be 'density' or 'spectrum'")

    n = min(int(segment_length), len(x))
    if n < 4:
        raise ValueError("segment_length must be at least 4")
    hop = max(1, int(n * (1.0 - overlap)))
    win = get_window(n, window)
    starts = list(range(0, len(x) - n + 1, hop))
    norm = sample_rate * np.sum(win ** 2) if scale == "density" else (np.sum(win) ** 2)

    acc = np.zeros(n // 2 + 1, dtype=float)
    for s in starts:
        seg = x[s : s + n]
        seg = seg - np.mean(seg)
        acc += (np.abs(np.fft.rfft(seg * win)) ** 2) / norm
    psd = acc / len(starts)
    if n % 2 == 0:
        psd[1:-1] *= 2.0
    else:
        psd[1:] *= 2.0
    return np.fft.rfftfreq(n, 1.0 / sample_rate), psd


def envelope_spectrum(signal, sample_rate, lowcut_hz=None, highcut_hz=None):
    """Bandpass + Hilbert analytic envelope amplitude spectrum (educational, uncalibrated)."""
    x = finite_array(signal, "signal")
    if x.ndim != 1 or len(x) < 8:
        raise ValueError("signal must be 1D with at least 8 samples")
    if not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("sample_rate must be positive")
    x = x - np.mean(x)
    n = len(x)
    freqs_full = np.fft.fftfreq(n, 1.0 / sample_rate)
    spec = np.fft.fft(x)

    if lowcut_hz is not None or highcut_hz is not None:
        lo = 0.0 if lowcut_hz is None else float(lowcut_hz)
        hi = sample_rate / 2.0 if highcut_hz is None else float(highcut_hz)
        if lo < 0 or hi <= lo or hi > sample_rate / 2.0:
            raise ValueError("invalid bandpass cutoff frequencies")
        mask = (np.abs(freqs_full) >= lo) & (np.abs(freqs_full) <= hi)
        spec = spec * mask

    h = np.zeros(n)
    if n % 2 == 0:
        h[0] = h[n // 2] = 1.0
        h[1 : n // 2] = 2.0
    else:
        h[0] = 1.0
        h[1 : (n + 1) // 2] = 2.0
    analytic = np.fft.ifft(spec * h)
    env = np.abs(analytic)
    freq_hz, env_amp = fft_spectrum(env, sample_rate, window="hann", remove_mean=True)
    return freq_hz, env_amp, env


def find_spectral_peaks(freqs, amplitudes, num_peaks=5, min_freq_hz=0.0, min_separation_hz=1.0):
    """Return sorted list of prominent spectral peak dicts."""
    f = finite_array(freqs, "freqs")
    a = finite_array(amplitudes, "amplitudes")
    if f.shape != a.shape or f.ndim != 1 or len(f) < 3:
        raise ValueError("freqs and amplitudes must be matching 1D arrays of length >= 3")
    if num_peaks < 1:
        raise ValueError("num_peaks must be at least 1")

    local_max = np.where((a[1:-1] >= a[:-2]) & (a[1:-1] > a[2:]) & (f[1:-1] >= min_freq_hz))[0] + 1
    candidates = sorted(local_max, key=lambda idx: a[idx], reverse=True)
    selected = []
    for idx in candidates:
        freq_val = float(f[idx])
        if all(abs(freq_val - p["freq_hz"]) >= min_separation_hz for p in selected):
            selected.append({"freq_hz": freq_val, "amplitude": float(a[idx])})
            if len(selected) >= num_peaks:
                break
    return selected


def spectrogram(signal, sample_rate, segment_length=256, overlap=0.5):
    """Dependency-free STFT magnitude; returns frequency, time, magnitude arrays."""
    x = finite_array(signal, "signal")
    if x.ndim != 1 or len(x) < 4:
        raise ValueError("signal must be 1D")
    if sample_rate <= 0 or not 0 <= overlap < 1:
        raise ValueError("invalid sample rate or overlap")
    n = min(int(segment_length), len(x))
    if n < 4:
        raise ValueError("segment_length must be at least 4")
    hop = max(1, int(n * (1.0 - overlap)))
    win = np.hanning(n)
    starts = list(range(0, len(x) - n + 1, hop))
    frames = np.array([np.abs(np.fft.rfft(x[s : s + n] * win)) for s in starts])
    return np.fft.rfftfreq(n, 1.0 / sample_rate), (np.array(starts) + n / 2.0) / sample_rate, frames.T


def waterfall_fft_matrix(signal, sample_rate, segment_length=256, overlap=0.75, rpm_range=(600.0, 3600.0)):
    """Compute 3D run-up waterfall FFT matrix (RPM/time vs frequency vs amplitude)."""
    freqs, times, S = spectrogram(signal, sample_rate, segment_length=segment_length, overlap=overlap)
    n_win = min(int(segment_length), len(signal))
    win_sum = np.sum(np.hanning(n_win))
    amp_matrix = (2.0 * S) / win_sum
    amp_matrix[0, :] *= 0.5
    if n_win % 2 == 0:
        amp_matrix[-1, :] *= 0.5

    rpm0, rpm1 = float(rpm_range[0]), float(rpm_range[1])
    if len(times) > 1:
        t_norm = (times - times[0]) / (times[-1] - times[0])
    else:
        t_norm = np.zeros_like(times)
    rpms = rpm0 + t_norm * (rpm1 - rpm0)
    return {
        "freqs_hz": freqs,
        "times_s": times,
        "rpms": rpms,
        "amplitude": amp_matrix.T,
    }


def synthetic_vibration_signal(sample_rate=2048, duration=2.0, components=((30, 1.0), (90, 0.25)), noise_std=0.02, seed=7):
    """Reproducible synthetic acceleration-like signal for tutorials/tests."""
    if sample_rate <= 0 or duration <= 0 or noise_std < 0:
        raise ValueError("invalid signal settings")
    t = np.arange(0, duration, 1.0 / sample_rate)
    x = np.zeros_like(t)
    for frequency, amplitude in components:
        if frequency <= 0 or frequency >= sample_rate / 2.0:
            raise ValueError("component frequencies must lie below Nyquist")
        x += amplitude * np.sin(2.0 * np.pi * frequency * t)
    return t, x + np.random.default_rng(seed).normal(0.0, noise_std, len(t))


def synthetic_signal_advanced(
    sample_rate=2048,
    duration=2.0,
    tones=((30.0, 1.0), (90.0, 0.25)),
    chirp=None,
    impacts=(),
    noise_std=0.02,
    seed=7,
):
    """Generate synthetic vibration signal with tones, optional chirp sweep, and decaying impacts."""
    if sample_rate <= 0 or duration <= 0 or noise_std < 0:
        raise ValueError("invalid signal settings")
    t = np.arange(0.0, duration, 1.0 / sample_rate)
    x = np.zeros_like(t)

    for frequency, amplitude in tones:
        if frequency <= 0 or frequency >= sample_rate / 2.0:
            raise ValueError("tone frequencies must lie below Nyquist")
        x += amplitude * np.sin(2.0 * np.pi * frequency * t)

    if chirp is not None:
        f0, f1, amp = chirp
        if f0 <= 0 or f1 <= 0 or max(f0, f1) >= sample_rate / 2.0 or amp < 0:
            raise ValueError("chirp frequencies must lie below Nyquist and amplitude >= 0")
        phase = 2.0 * np.pi * (f0 * t + 0.5 * (f1 - f0) * (t ** 2) / duration)
        x += amp * np.sin(phase)

    for t0, amp, carrier_hz, decay in impacts:
        if carrier_hz <= 0 or carrier_hz >= sample_rate / 2.0 or decay <= 0:
            raise ValueError("impact carrier must be below Nyquist and decay positive")
        mask = t >= t0
        dt_imp = t[mask] - t0
        x[mask] += amp * np.exp(-decay * dt_imp) * np.sin(2.0 * np.pi * carrier_hz * dt_imp)

    return t, x + np.random.default_rng(seed).normal(0.0, noise_std, len(t))


def load_vibration_csv(filepath, time_col=0, value_col=1, skip_header=True):
    """Load a 2+ column CSV time series; returns (time_s, signal, inferred_sample_rate_hz)."""
    times, values = [], []
    with open(filepath, "r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        if skip_header:
            next(reader, None)
        for row in reader:
            if not row or len(row) <= max(time_col, value_col):
                continue
            times.append(float(row[time_col]))
            values.append(float(row[value_col]))
    if len(times) < 4:
        raise ValueError("CSV must contain at least 4 valid numeric data rows")
    t = np.asarray(times, dtype=float)
    x = np.asarray(values, dtype=float)
    dt = np.diff(t)
    if np.any(dt <= 0):
        raise ValueError("time column must be strictly increasing")
    fs = float(1.0 / np.median(dt))
    return t, x, fs
