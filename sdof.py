"""SDOF oscillator, passive isolation, TMD optimization, Newmark integration, and SRS."""
from dataclasses import dataclass
import numpy as np

from _utils import STANDARD_GRAVITY, finite_array
from mdof import mdof_frequency_response


@dataclass
class Oscillator:
    mass: float
    stiffness: float
    damping: float = 0.0

    def __post_init__(self):
        vals = (self.mass, self.stiffness, self.damping)
        if not all(np.isfinite(vals)) or self.mass <= 0 or self.stiffness <= 0 or self.damping < 0:
            raise ValueError("mass and stiffness must be positive; damping non-negative")

    @property
    def wn(self):
        return float(np.sqrt(self.stiffness / self.mass))

    @property
    def fn(self):
        return self.wn / (2 * np.pi)

    @property
    def critical_damping(self):
        return float(2.0 * np.sqrt(self.mass * self.stiffness))

    @property
    def zeta(self):
        return float(self.damping / self.critical_damping)

    @property
    def wd(self):
        return float(self.wn * np.sqrt(max(0.0, 1.0 - self.zeta ** 2)))

    @property
    def fd(self):
        return self.wd / (2 * np.pi)

    @property
    def q_factor(self):
        return float("inf") if self.zeta == 0 else float(1.0 / (2.0 * self.zeta))

    @property
    def log_decrement(self):
        if self.zeta >= 1.0:
            raise ValueError("logarithmic decrement is only defined for underdamped systems (zeta < 1)")
        return float(2.0 * np.pi * self.zeta / np.sqrt(1.0 - self.zeta ** 2))

    @property
    def resonant_frequency(self):
        """Amplitude-resonance frequency (rad/s), or None when zeta >= 1/sqrt(2)."""
        if self.zeta >= 1.0 / np.sqrt(2.0):
            return None
        return float(self.wn * np.sqrt(1.0 - 2.0 * self.zeta ** 2))

    @property
    def peak_magnification(self):
        if self.zeta == 0.0:
            return float("inf")
        if self.zeta >= 1.0 / np.sqrt(2.0):
            return 1.0
        return float(1.0 / (2.0 * self.zeta * np.sqrt(1.0 - self.zeta ** 2)))

    def settling_time(self, tolerance=0.02):
        """Approximate envelope settling time (s) to decay within tolerance."""
        if not np.isfinite(tolerance) or not (0.0 < tolerance < 1.0):
            raise ValueError("tolerance must be between 0 and 1")
        if self.zeta == 0.0:
            return float("inf")
        decay_rate = self.zeta * self.wn if self.zeta <= 1.0 else self.wn * (self.zeta - np.sqrt(self.zeta ** 2 - 1.0))
        return float(-np.log(tolerance) / decay_rate)

    def half_power_bandwidth(self):
        """Return (f_low_hz, f_high_hz, bandwidth_hz) at -3 dB from peak magnification."""
        z = self.zeta
        if z == 0.0:
            return self.fn, self.fn, 0.0
        disc = 1.0 - 8.0 * (z ** 2) + 8.0 * (z ** 4)
        if z >= 1.0 / np.sqrt(2.0) or disc <= 0.0:
            raise ValueError("half-power bandwidth requires zeta < sin(pi/8) (~0.3827)")
        term = 2.0 * z * np.sqrt(1.0 - z ** 2)
        base = 1.0 - 2.0 * z ** 2
        r_low = np.sqrt(base - term)
        r_high = np.sqrt(base + term)
        f_low = float(r_low * self.fn)
        f_high = float(r_high * self.fn)
        return f_low, f_high, float(f_high - f_low)

    def frequency_response(self, omega):
        omega = finite_array(omega, "omega")
        r = omega / self.wn
        return 1.0 / np.sqrt((1.0 - r ** 2) ** 2 + (2.0 * self.zeta * r) ** 2)

    def phase(self, omega):
        omega = finite_array(omega, "omega")
        r = omega / self.wn
        return -np.arctan2(2.0 * self.zeta * r, 1.0 - r ** 2)

    def bode_response(self, omega):
        """Return (magnitude_dB, phase_deg) for harmonic excitation frequency omega (rad/s)."""
        mag = self.frequency_response(omega)
        mag_db = 20.0 * np.log10(np.maximum(mag, 1e-15))
        phase_deg = np.degrees(self.phase(omega))
        return mag_db, phase_deg

    def transmissibility(self, ratio):
        r = finite_array(ratio, "frequency ratio")
        return np.sqrt((1.0 + (2.0 * self.zeta * r) ** 2) / ((1.0 - r ** 2) ** 2 + (2.0 * self.zeta * r) ** 2))

    def rotating_unbalance_response(self, omega, unbalance_mass, eccentricity):
        """Steady-state amplitude (m) under rotating unbalance m_u * e * omega^2."""
        omega = finite_array(omega, "omega")
        if not (np.isfinite(unbalance_mass) and np.isfinite(eccentricity)) or unbalance_mass < 0 or eccentricity < 0:
            raise ValueError("unbalance_mass and eccentricity must be finite and non-negative")
        r = omega / self.wn
        return (unbalance_mass * eccentricity / self.mass) * (r ** 2) * self.frequency_response(omega)

    def base_excitation_displacement(self, omega, base_amplitude=1.0):
        """Return (absolute_amplitude, relative_amplitude) for harmonic base displacement."""
        omega = finite_array(omega, "omega")
        if not np.isfinite(base_amplitude) or base_amplitude < 0:
            raise ValueError("base_amplitude must be finite and non-negative")
        r = omega / self.wn
        abs_amp = base_amplitude * self.transmissibility(r)
        rel_amp = base_amplitude * (r ** 2) * self.frequency_response(omega)
        return abs_amp, rel_amp

    def free_response(self, t, x0=0.01, v0=0.0):
        t = finite_array(t, "time")
        if np.any(t < 0):
            raise ValueError("time must be non-negative")
        z, w = self.zeta, self.wn
        if z < 1.0 - 1e-10:
            wd = w * np.sqrt(1.0 - z * z)
            B = (v0 + z * w * x0) / wd
            return np.exp(-z * w * t) * (x0 * np.cos(wd * t) + B * np.sin(wd * t))
        if abs(z - 1.0) <= 1e-10:
            return (x0 + (v0 + w * x0) * t) * np.exp(-w * t)
        a = w * (z - np.sqrt(z * z - 1.0))
        b = w * (z + np.sqrt(z * z - 1.0))
        c1 = (v0 + b * x0) / (b - a)
        c2 = x0 - c1
        return c1 * np.exp(-a * t) + c2 * np.exp(-b * t)

    def impulse_response(self, t, impulse=1.0):
        """Displacement response (m) to an impulse (N*s) applied at t=0 from rest."""
        if not np.isfinite(impulse):
            raise ValueError("impulse must be finite")
        return self.free_response(t, x0=0.0, v0=impulse / self.mass)

    def step_response(self, t, step_force=1.0):
        """Displacement response (m) to a step force (N) applied at t=0 from rest."""
        if not np.isfinite(step_force):
            raise ValueError("step_force must be finite")
        x_static = step_force / self.stiffness
        return x_static + self.free_response(t, x0=-x_static, v0=0.0)

    def energy_time_history(self, displacement, velocity):
        """Return dict with kinetic, potential, and total mechanical energy arrays (J)."""
        x = finite_array(displacement, "displacement")
        v = finite_array(velocity, "velocity")
        if x.shape != v.shape:
            raise ValueError("displacement and velocity must have identical shapes")
        ke = 0.5 * self.mass * (v ** 2)
        pe = 0.5 * self.stiffness * (x ** 2)
        return {"kinetic": ke, "potential": pe, "total": ke + pe}

    def forced_displacement(self, omega, force_amplitude=1.0):
        return sdof_forced_response(self, omega, force_amplitude)


def sdof_forced_response(osc, omega, force_amplitude=1.0):
    omega = finite_array(omega, "omega")
    if force_amplitude < 0 or not np.isfinite(force_amplitude):
        raise ValueError("force amplitude must be finite and non-negative")
    return force_amplitude / np.sqrt((osc.stiffness - osc.mass * omega ** 2) ** 2 + (osc.damping * omega) ** 2)


def compare_systems(systems, omega):
    return {name: osc.frequency_response(omega) for name, osc in systems.items()}


def design_isolator(mass, operating_freq_hz, target_transmissibility=0.1, damping_ratio=0.05):
    """Size a passive SDOF isolator for a target base-isolation transmissibility."""
    if not all(np.isfinite([mass, operating_freq_hz, target_transmissibility, damping_ratio])):
        raise ValueError("all isolator design inputs must be finite")
    if mass <= 0 or operating_freq_hz <= 0:
        raise ValueError("mass and operating_freq_hz must be positive")
    if not (0.0 < target_transmissibility < 1.0):
        raise ValueError("target_transmissibility must lie strictly between 0 and 1")
    if damping_ratio < 0:
        raise ValueError("damping_ratio must be non-negative")

    t2 = target_transmissibility ** 2
    a = t2
    b = -(2.0 * t2 + 4.0 * (damping_ratio ** 2) * (1.0 - t2))
    c = t2 - 1.0
    u = (-b + np.sqrt(b ** 2 - 4.0 * a * c)) / (2.0 * a)
    r = float(np.sqrt(u))
    fn_hz = float(operating_freq_hz / r)
    wn = 2.0 * np.pi * fn_hz
    stiffness = float(mass * (wn ** 2))
    damping = float(2.0 * damping_ratio * np.sqrt(mass * stiffness))
    static_deflection = float(mass * STANDARD_GRAVITY / stiffness)
    return {
        "stiffness_n_per_m": stiffness,
        "damping_n_s_per_m": damping,
        "natural_freq_hz": fn_hz,
        "frequency_ratio": r,
        "static_deflection_m": static_deflection,
        "isolation_efficiency_pct": float((1.0 - target_transmissibility) * 100.0),
    }


def optimal_tmd_den_hartog(primary_mass, primary_stiffness, mass_ratio=0.05):
    """Den Hartog optimal tuning for an undamped primary SDOF system."""
    if not all(np.isfinite([primary_mass, primary_stiffness, mass_ratio])):
        raise ValueError("inputs must be finite")
    if primary_mass <= 0 or primary_stiffness <= 0 or mass_ratio <= 0:
        raise ValueError("primary_mass, primary_stiffness, and mass_ratio must be positive")
    w1 = np.sqrt(primary_stiffness / primary_mass)
    m2 = float(mass_ratio * primary_mass)
    f_opt = float(1.0 / (1.0 + mass_ratio))
    w2 = f_opt * w1
    k2 = float(m2 * (w2 ** 2))
    zeta_opt = float(np.sqrt(3.0 * mass_ratio / (8.0 * (1.0 + mass_ratio))))
    c2 = float(2.0 * zeta_opt * np.sqrt(m2 * k2))
    return {
        "absorber_mass": m2,
        "absorber_stiffness": k2,
        "absorber_damping": c2,
        "tuning_ratio": f_opt,
        "absorber_zeta_opt": zeta_opt,
        "absorber_fn_hz": float(w2 / (2.0 * np.pi)),
    }


def tuned_mass_damper_response(m1, k1, c1, m2, k2, c2, omega, force_amplitude=1.0):
    """Steady-state displacement amplitudes for primary mass + attached TMD."""
    if any(not np.isfinite(v) for v in (m1, k1, c1, m2, k2, c2, force_amplitude)):
        raise ValueError("physical parameters must be finite")
    if m1 <= 0 or k1 <= 0 or m2 <= 0 or k2 <= 0 or c1 < 0 or c2 < 0 or force_amplitude < 0:
        raise ValueError("masses/stiffnesses must be positive; dampings/force non-negative")
    M = np.diag([float(m1), float(m2)])
    K = np.array([[k1 + k2, -k2], [-k2, k2]], dtype=float)
    C = np.array([[c1 + c2, -c2], [-c2, c2]], dtype=float)
    resp = mdof_frequency_response(M, C, K, omega, force_vector=[force_amplitude, 0.0])
    return np.abs(resp[:, 0]), np.abs(resp[:, 1]), resp


def newmark_average_acceleration(m, c, k, t, force, x0=0.0, v0=0.0):
    """Linear Newmark-beta integration (beta=1/4, gamma=1/2), uniform time grid."""
    t, force = finite_array(t, "time"), finite_array(force, "force")
    if t.ndim != 1 or force.shape != t.shape or len(t) < 2:
        raise ValueError("time and force must be equal-length 1D arrays")
    if np.any(np.diff(t) <= 0):
        raise ValueError("time must be strictly increasing")
    if not (m > 0 and k > 0 and c >= 0) or not all(np.isfinite([m, c, k, x0, v0])):
        raise ValueError("invalid physical parameters")
    dt = t[1] - t[0]
    if not np.allclose(np.diff(t), dt):
        raise ValueError("uniform time grid required")
    beta, gamma = 0.25, 0.5
    u, v, a = np.zeros_like(t), np.zeros_like(t), np.zeros_like(t)
    u[0], v[0] = x0, v0
    a[0] = (force[0] - c * v0 - k * x0) / m
    b0 = 1.0 / (beta * dt ** 2)
    b1 = gamma / (beta * dt)
    b2 = 1.0 / (beta * dt)
    b3 = 1.0 / (2.0 * beta) - 1.0
    b4 = gamma / beta - 1.0
    b5 = dt * (gamma / (2.0 * beta) - 1.0)
    keff = k + b0 * m + b1 * c
    for i in range(len(t) - 1):
        peff = force[i + 1] + m * (b0 * u[i] + b2 * v[i] + b3 * a[i]) + c * (b1 * u[i] + b4 * v[i] + b5 * a[i])
        u[i + 1] = peff / keff
        a[i + 1] = b0 * (u[i + 1] - u[i]) - b2 * v[i] - b3 * a[i]
        v[i + 1] = v[i] + dt * ((1.0 - gamma) * a[i] + gamma * a[i + 1])
    return u, v, a


def shock_response_spectrum(t, base_accel, natural_freqs_hz, damping_ratio=0.05):
    """Maximax Shock Response Spectrum (SRS) for a base acceleration pulse (m/s^2)."""
    t = finite_array(t, "time")
    accel = finite_array(base_accel, "base_accel")
    freqs = finite_array(natural_freqs_hz, "natural_freqs_hz")
    if freqs.ndim != 1 or np.any(freqs <= 0):
        raise ValueError("natural_freqs_hz must be a 1D array of positive frequencies")
    if not np.isfinite(damping_ratio) or damping_ratio < 0:
        raise ValueError("damping_ratio must be finite and non-negative")

    max_abs_accel = np.zeros_like(freqs)
    max_rel_disp = np.zeros_like(freqs)
    pseudo_vel = np.zeros_like(freqs)
    pseudo_accel = np.zeros_like(freqs)
    for idx, fn in enumerate(freqs):
        wn = 2.0 * np.pi * fn
        c = 2.0 * damping_ratio * wn
        k = wn ** 2
        z, _, a_rel = newmark_average_acceleration(1.0, c, k, t, -accel)
        z_peak = float(np.max(np.abs(z)))
        max_rel_disp[idx] = z_peak
        pseudo_vel[idx] = wn * z_peak
        pseudo_accel[idx] = (wn ** 2) * z_peak
        max_abs_accel[idx] = float(np.max(np.abs(a_rel + accel)))
    return {
        "freq_hz": freqs,
        "max_abs_accel": max_abs_accel,
        "pseudo_accel": pseudo_accel,
        "pseudo_velocity": pseudo_vel,
        "max_rel_disp": max_rel_disp,
    }


def sdof_phase_space_trajectory(osc, t, x0=0.05, v0=0.0):
    """Return 3D phase-space state (time, displacement, velocity, mechanical_energy) for free decay."""
    t_arr = finite_array(t, "time")
    if t_arr.ndim != 1 or len(t_arr) < 3 or np.any(np.diff(t_arr) <= 0):
        raise ValueError("time must be a strictly increasing 1D array with >= 3 samples")
    x = osc.free_response(t_arr, x0=x0, v0=v0)
    v = np.gradient(x, t_arr)
    energy = osc.energy_time_history(x, v)
    return {
        "time": t_arr,
        "displacement": x,
        "velocity": v,
        "energy": energy["total"],
    }
