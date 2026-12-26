"""Single-plane and two-plane rotor balancing via complex influence coefficients."""
import numpy as np


def _to_complex(val):
    if isinstance(val, (tuple, list)) and len(val) == 2:
        amp, deg = float(val[0]), float(val[1])
        if not (np.isfinite(amp) and np.isfinite(deg)) or amp < 0:
            raise ValueError("phasor (amplitude, phase_deg) must have finite non-negative amplitude")
        rad = np.radians(deg)
        return complex(amp * np.cos(rad), amp * np.sin(rad))
    c = complex(val)
    if not (np.isfinite(c.real) and np.isfinite(c.imag)):
        raise ValueError("complex phasor must be finite")
    return c


def _to_mag_deg(c):
    mag = float(abs(c))
    deg = float(np.degrees(np.angle(c)) % 360.0)
    return mag, deg


def single_plane_balance(initial_vib, trial_vib, trial_mass):
    """Single-plane influence coefficient balancing.

    Inputs may be complex phasors or (amplitude, phase_deg) tuples.
    """
    v0 = _to_complex(initial_vib)
    vt = _to_complex(trial_vib)
    mt = _to_complex(trial_mass)
    if abs(mt) == 0:
        raise ValueError("trial_mass must be non-zero")
    influence = (vt - v0) / mt
    if abs(influence) == 0:
        raise ValueError("trial mass produced zero vibration change; cannot compute influence")

    mc = -v0 / influence
    mass_g, angle_deg = _to_mag_deg(mc)
    inf_mag, inf_deg = _to_mag_deg(influence)
    predicted_residual = abs(v0 + influence * mc)
    return {
        "correction_mass": mass_g,
        "correction_angle_deg": angle_deg,
        "correction_phasor": mc,
        "influence_magnitude": inf_mag,
        "influence_angle_deg": inf_deg,
        "predicted_residual": float(predicted_residual),
    }


def two_plane_balance(
    initial_vib_p1_p2,
    trial_run1_vib_p1_p2,
    trial_run2_vib_p1_p2,
    trial_mass_p1,
    trial_mass_p2,
):
    """Two-plane rotor balancing using 2x2 complex influence coefficient matrix."""
    v0 = np.array([_to_complex(initial_vib_p1_p2[0]), _to_complex(initial_vib_p1_p2[1])], dtype=complex)
    v1 = np.array([_to_complex(trial_run1_vib_p1_p2[0]), _to_complex(trial_run1_vib_p1_p2[1])], dtype=complex)
    v2 = np.array([_to_complex(trial_run2_vib_p1_p2[0]), _to_complex(trial_run2_vib_p1_p2[1])], dtype=complex)
    m1 = _to_complex(trial_mass_p1)
    m2 = _to_complex(trial_mass_p2)
    if abs(m1) == 0 or abs(m2) == 0:
        raise ValueError("trial masses on both planes must be non-zero")

    col1 = (v1 - v0) / m1
    col2 = (v2 - v0) / m2
    A = np.column_stack([col1, col2])
    try:
        mc = -np.linalg.solve(A, v0)
    except np.linalg.LinAlgError as exc:
        raise ValueError("singular influence matrix; check trial measurements") from exc

    m1_mag, m1_deg = _to_mag_deg(mc[0])
    m2_mag, m2_deg = _to_mag_deg(mc[1])
    residual = np.abs(v0 + A @ mc)
    return {
        "plane1_mass": m1_mag,
        "plane1_angle_deg": m1_deg,
        "plane2_mass": m2_mag,
        "plane2_angle_deg": m2_deg,
        "correction_phasors": mc,
        "influence_matrix": A,
        "predicted_residuals": [float(residual[0]), float(residual[1])],
    }
