"""Bearing kinematic fault frequencies (BPFO, BPFI, BSF, FTF) and ISO 20816 severity check."""
import numpy as np

from _utils import finite_array


# Broadband RMS velocity (mm/s, 10-1000 Hz) zone upper bounds [A/B, B/C, C/D]
# class_1..class_4 are Legacy ISO 10816-1 limits; group1_*/group2_* are ISO 20816-3 limits.
_ISO_20816_THRESHOLDS = {
    "class_1": (0.71, 1.8, 4.5),          # Legacy ISO 10816-1 Class I (<= 15 kW)
    "class_2": (1.12, 2.8, 7.1),          # Legacy ISO 10816-1 Class II (15 - 75 kW)
    "class_3": (1.80, 4.5, 11.2),         # Legacy ISO 10816-1 Class III (> 75 kW, rigid)
    "class_4": (2.80, 7.1, 18.0),         # Legacy ISO 10816-1 Class IV (> 75 kW, flexible)
    "group1_rigid": (2.3, 4.5, 7.1),      # ISO 20816-3 Group 1 (> 300 kW, rigid)
    "group1_flexible": (3.5, 7.1, 11.0),  # ISO 20816-3 Group 1 (> 300 kW, flexible)
    "group2_rigid": (1.4, 2.8, 4.5),      # ISO 20816-3 Group 2 (15 - 300 kW, rigid)
    "group2_flexible": (2.3, 4.5, 7.1),   # ISO 20816-3 Group 2 (15 - 300 kW, flexible)
}

_ISO_CLASS_LABELS = {
    "class_1": "Legacy ISO 10816-1 Class I (<= 15 kW)",
    "class_2": "Legacy ISO 10816-1 Class II (15-75 kW)",
    "class_3": "Legacy ISO 10816-1 Class III (> 75 kW rigid)",
    "class_4": "Legacy ISO 10816-1 Class IV (> 75 kW flexible)",
    "group1_rigid": "ISO 20816-3 Group 1 Rigid (> 300 kW)",
    "group1_flexible": "ISO 20816-3 Group 1 Flexible (> 300 kW)",
    "group2_rigid": "ISO 20816-3 Group 2 Rigid (15-300 kW)",
    "group2_flexible": "ISO 20816-3 Group 2 Flexible (15-300 kW)",
}


def bearing_fault_frequencies(
    shaft_rpm,
    num_balls,
    ball_diameter_mm,
    pitch_diameter_mm,
    contact_angle_deg=0.0,
):
    """Compute rolling-element bearing kinematic fault frequencies (Hz).

    Educational kinematic model; field bearing diagnostics require calibrated envelope pipelines.
    """
    if not all(np.isfinite([shaft_rpm, num_balls, ball_diameter_mm, pitch_diameter_mm, contact_angle_deg])):
        raise ValueError("all bearing parameters must be finite")
    if shaft_rpm <= 0 or num_balls < 3 or ball_diameter_mm <= 0 or pitch_diameter_mm <= ball_diameter_mm:
        raise ValueError("invalid bearing geometry or speed (require pitch_diameter > ball_diameter > 0, num_balls >= 3)")
    if not (-89.0 < contact_angle_deg < 89.0):
        raise ValueError("contact_angle_deg must lie in (-89, 89)")

    fr = float(shaft_rpm / 60.0)
    beta = np.radians(contact_angle_deg)
    gamma = (ball_diameter_mm / pitch_diameter_mm) * np.cos(beta)

    ftf = 0.5 * fr * (1.0 - gamma)
    bpfo = 0.5 * num_balls * fr * (1.0 - gamma)
    bpfi = 0.5 * num_balls * fr * (1.0 + gamma)
    bsf = (pitch_diameter_mm / (2.0 * ball_diameter_mm)) * fr * (1.0 - gamma ** 2)

    return {
        "shaft_hz": fr,
        "FTF_hz": float(ftf),
        "BPFO_hz": float(bpfo),
        "BPFI_hz": float(bpfi),
        "BSF_hz": float(bsf),
        "2xBSF_hz": float(2.0 * bsf),
        "harmonics": {
            label: [float(k * val) for k in (1, 2, 3)]
            for label, val in [("FTF", ftf), ("BPFO", bpfo), ("BPFI", bpfi), ("BSF", bsf)]
        },
    }


def match_bearing_faults(freqs_hz, amplitudes, fault_freqs, tolerance_pct=3.0, min_rel_amp=0.05):
    """Identify spectral peaks aligning within tolerance_pct of bearing fault frequencies (1x-3x)."""
    f = finite_array(freqs_hz, "freqs_hz")
    a = finite_array(amplitudes, "amplitudes")
    if f.shape != a.shape or f.ndim != 1 or len(f) < 3:
        raise ValueError("freqs_hz and amplitudes must be matching 1D arrays")
    max_amp = float(np.max(a)) if len(a) else 0.0
    if max_amp <= 0.0:
        return []

    matches = []
    for label, harms in fault_freqs["harmonics"].items():
        for h_idx, target_f in enumerate(harms, start=1):
            tol = max(0.5, target_f * (tolerance_pct / 100.0))
            mask = np.abs(f - target_f) <= tol
            if np.any(mask):
                sub_idx = np.where(mask)[0]
                best = int(sub_idx[np.argmax(a[sub_idx])])
                if a[best] >= min_rel_amp * max_amp:
                    matches.append({
                        "fault": f"{h_idx}x {label}",
                        "expected_hz": float(target_f),
                        "measured_hz": float(f[best]),
                        "amplitude": float(a[best]),
                        "error_pct": float(100.0 * abs(f[best] - target_f) / target_f),
                    })
    return sorted(matches, key=lambda item: item["amplitude"], reverse=True)


def iso_20816_severity(rms_velocity_mm_s, machine_class="class_2"):
    """Classify broadband RMS vibration velocity (mm/s, 10-1000 Hz) per ISO 20816-3 / legacy ISO 10816-1."""
    if not np.isfinite(rms_velocity_mm_s) or rms_velocity_mm_s < 0:
        raise ValueError("rms_velocity_mm_s must be finite and non-negative")
    if machine_class not in _ISO_20816_THRESHOLDS:
        raise ValueError(f"machine_class must be one of {sorted(_ISO_20816_THRESHOLDS)}")

    b_ab, b_bc, b_cd = _ISO_20816_THRESHOLDS[machine_class]
    standard = "Legacy ISO 10816-1" if machine_class.startswith("class_") else "ISO 20816-3"
    if rms_velocity_mm_s <= b_ab:
        zone, status = "A", "Good (Newly commissioned)"
    elif rms_velocity_mm_s <= b_bc:
        zone, status = "B", "Satisfactory (Unrestricted operation)"
    elif rms_velocity_mm_s <= b_cd:
        zone, status = "C", "Unsatisfactory (Restricted short-term operation)"
    else:
        zone, status = "D", "Unacceptable (Damage risk — inspect immediately)"

    return {
        "rms_velocity_mm_s": float(rms_velocity_mm_s),
        "standard": standard,
        "machine_class": machine_class,
        "machine_class_label": _ISO_CLASS_LABELS[machine_class],
        "zone": zone,
        "status": status,
        "thresholds_mm_s": {"A_B": b_ab, "B_C": b_bc, "C_D": b_cd},
    }


def acceleration_to_velocity_rms(accel_m_s2, sample_rate, f_low_hz=10.0, f_high_hz=1000.0):
    """Integrate acceleration (m/s^2) in frequency domain (10-1000 Hz) to broadband velocity RMS (mm/s)."""
    a = finite_array(accel_m_s2, "accel_m_s2")
    if a.ndim != 1 or len(a) < 8 or not np.isfinite(sample_rate) or sample_rate <= 0:
        raise ValueError("accel_m_s2 must be 1D (>=8 samples) and sample_rate positive")
    a = a - np.mean(a)
    n = len(a)
    freqs = np.fft.rfftfreq(n, 1.0 / sample_rate)
    spec_a = np.fft.rfft(a)
    hi = min(float(f_high_hz), sample_rate / 2.0)
    mask = (freqs >= f_low_hz) & (freqs <= hi) & (freqs > 0.0)
    spec_v = np.zeros_like(spec_a)
    spec_v[mask] = spec_a[mask] / (1j * 2.0 * np.pi * freqs[mask])
    vel_m_s = np.fft.irfft(spec_v, n=n)
    return float(np.sqrt(np.mean(vel_m_s ** 2)) * 1000.0)
