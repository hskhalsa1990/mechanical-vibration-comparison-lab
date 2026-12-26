"""Shared validation and window helpers for vib_lab."""
import numpy as np

STANDARD_GRAVITY = 9.80665


def finite_array(value, name):
    arr = np.asarray(value, dtype=float)
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} must contain only finite values")
    return arr


def get_window(n, window):
    if window == "hann":
        return np.hanning(n)
    if window == "hamming":
        return np.hamming(n)
    if window == "blackman":
        return np.blackman(n)
    if window == "rectangular":
        return np.ones(n)
    raise ValueError("window must be 'hann', 'hamming', 'blackman', or 'rectangular'")
