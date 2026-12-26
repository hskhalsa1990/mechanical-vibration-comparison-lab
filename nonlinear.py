"""Nonlinear vibration solvers: Duffing oscillator (RK4) and Coulomb dry-friction damping."""
import numpy as np

from _utils import finite_array


def duffing_oscillator_rk4(m, c, k_linear, k_cubic, t, force, x0=0.0, v0=0.0):
    """Integrate m*x'' + c*x' + k1*x + k3*x^3 = F(t) using 4th-order Runge-Kutta."""
    t_arr = finite_array(t, "time")
    f_arr = finite_array(force, "force")
    if t_arr.ndim != 1 or f_arr.shape != t_arr.shape or len(t_arr) < 2:
        raise ValueError("time and force must be matching 1D arrays of length >= 2")
    if np.any(np.diff(t_arr) <= 0):
        raise ValueError("time must be strictly increasing")
    if not all(np.isfinite([m, c, k_linear, k_cubic, x0, v0])) or m <= 0 or c < 0:
        raise ValueError("mass must be positive, damping non-negative, and parameters finite")

    def accel(x_val, v_val, f_val):
        return (f_val - c * v_val - k_linear * x_val - k_cubic * (x_val ** 3)) / m

    n = len(t_arr)
    x = np.zeros(n, dtype=float)
    v = np.zeros(n, dtype=float)
    a = np.zeros(n, dtype=float)
    x[0], v[0] = x0, v0
    a[0] = accel(x0, v0, f_arr[0])

    for i in range(n - 1):
        dt = t_arr[i + 1] - t_arr[i]
        f0 = f_arr[i]
        fm = 0.5 * (f_arr[i] + f_arr[i + 1])
        f1 = f_arr[i + 1]

        k1_x = v[i]
        k1_v = accel(x[i], v[i], f0)

        k2_x = v[i] + 0.5 * dt * k1_v
        k2_v = accel(x[i] + 0.5 * dt * k1_x, k2_x, fm)

        k3_x = v[i] + 0.5 * dt * k2_v
        k3_v = accel(x[i] + 0.5 * dt * k2_x, k3_x, fm)

        k4_x = v[i] + dt * k3_v
        k4_v = accel(x[i] + dt * k3_x, k4_x, f1)

        x[i + 1] = x[i] + (dt / 6.0) * (k1_x + 2.0 * k2_x + 2.0 * k3_x + k4_x)
        v[i + 1] = v[i] + (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)
        a[i + 1] = accel(x[i + 1], v[i + 1], f1)

    return x, v, a


def duffing_backbone_curve(m, k_linear, k_cubic, amplitudes):
    """First-order harmonic balance backbone frequency (rad/s and Hz) vs oscillation amplitude."""
    amps = finite_array(amplitudes, "amplitudes")
    if m <= 0 or k_linear <= 0:
        raise ValueError("m and k_linear must be positive")
    wn_sq = (k_linear / m) + (0.75 * k_cubic / m) * (amps ** 2)
    if np.any(wn_sq <= 0):
        raise ValueError("backbone frequency became non-positive for given softening amplitude")
    wn = np.sqrt(wn_sq)
    return wn, wn / (2.0 * np.pi)


def coulomb_friction_oscillator_rk4(
    m,
    k,
    friction_force,
    t,
    x0=0.05,
    v0=0.0,
    c_viscous=0.0,
    v_eps=1e-4,
):
    """Integrate m*x'' + c*x' + k*x + F_f*tanh(v/v_eps) = 0 with dry friction."""
    t_arr = finite_array(t, "time")
    if t_arr.ndim != 1 or len(t_arr) < 2 or np.any(np.diff(t_arr) <= 0):
        raise ValueError("time must be a strictly increasing 1D array")
    if not all(np.isfinite([m, k, friction_force, x0, v0, c_viscous, v_eps])) or m <= 0 or k <= 0 or friction_force < 0 or c_viscous < 0 or v_eps <= 0:
        raise ValueError("invalid physical parameters for Coulomb friction oscillator")

    def accel(x_val, v_val):
        f_dry = friction_force * np.tanh(v_val / v_eps)
        return -(c_viscous * v_val + k * x_val + f_dry) / m

    n = len(t_arr)
    x = np.zeros(n, dtype=float)
    v = np.zeros(n, dtype=float)
    x[0], v[0] = x0, v0
    for i in range(n - 1):
        dt = t_arr[i + 1] - t_arr[i]
        k1_x = v[i]
        k1_v = accel(x[i], v[i])
        k2_x = v[i] + 0.5 * dt * k1_v
        k2_v = accel(x[i] + 0.5 * dt * k1_x, k2_x)
        k3_x = v[i] + 0.5 * dt * k2_v
        k3_v = accel(x[i] + 0.5 * dt * k2_x, k3_x)
        k4_x = v[i] + dt * k3_v
        k4_v = accel(x[i] + dt * k3_x, k4_x)
        x[i + 1] = x[i] + (dt / 6.0) * (k1_x + 2.0 * k2_x + 2.0 * k3_x + k4_x)
        v[i + 1] = v[i] + (dt / 6.0) * (k1_v + 2.0 * k2_v + 2.0 * k3_v + k4_v)

    return {
        "time": t_arr,
        "displacement": x,
        "velocity": v,
        "theoretical_decay_per_cycle": float(4.0 * friction_force / k),
        "dead_band_displacement": float(friction_force / k),
    }
