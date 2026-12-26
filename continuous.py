"""Continuous beams, rectangular plates, Jeffcott rotor, and Campbell diagrams."""
import numpy as np

from _utils import finite_array


def _solve_root_bisect(func, a, b, tol=1e-12, max_iter=100):
    fa, fb = func(a), func(b)
    if fa * fb > 0:
        raise ValueError("bracket does not straddle a root")
    for _ in range(max_iter):
        mid = 0.5 * (a + b)
        fm = func(mid)
        if abs(fm) < tol or 0.5 * (b - a) < tol:
            return mid
        if fa * fm <= 0:
            b, fb = mid, fm
        else:
            a, fa = mid, fm
    return 0.5 * (a + b)


def beam_modal_analysis(
    length,
    youngs_modulus,
    moment_of_inertia,
    linear_mass_density,
    boundary="simply_supported",
    num_modes=4,
    num_points=101,
):
    """Analytical Euler-Bernoulli uniform beam natural frequencies and mode shapes."""
    if any(not np.isfinite(v) or v <= 0 for v in (length, youngs_modulus, moment_of_inertia, linear_mass_density)):
        raise ValueError("beam physical dimensions and properties must be positive and finite")
    if num_modes < 1 or num_points < 5:
        raise ValueError("num_modes >= 1 and num_points >= 5 required")

    xi = np.linspace(0.0, 1.0, int(num_points))
    x = xi * length
    beta_L = np.zeros(num_modes, dtype=float)
    modes = np.zeros((len(xi), num_modes), dtype=float)

    if boundary == "simply_supported":
        for n in range(1, num_modes + 1):
            bl = n * np.pi
            beta_L[n - 1] = bl
            modes[:, n - 1] = np.sin(bl * xi)
    elif boundary == "cantilever":
        f = lambda bl: np.cos(bl) + 1.0 / np.cosh(bl)
        for n in range(1, num_modes + 1):
            bl = _solve_root_bisect(f, (n - 0.9) * np.pi, (n - 0.1) * np.pi)
            beta_L[n - 1] = bl
            if bl < 30.0:
                sigma = (np.cosh(bl) + np.cos(bl)) / (np.sinh(bl) + np.sin(bl))
                phi = np.cosh(bl * xi) - np.cos(bl * xi) - sigma * (np.sinh(bl * xi) - np.sin(bl * xi))
            else:
                phi = np.exp(-bl * xi) - np.cos(bl * xi) + np.sin(bl * xi) - np.exp(-bl * (1.0 - xi)) * np.cos(bl)
            modes[:, n - 1] = phi / np.max(np.abs(phi))
    elif boundary == "fixed_fixed":
        f = lambda bl: np.cos(bl) - 1.0 / np.cosh(bl)
        for n in range(1, num_modes + 1):
            bl = _solve_root_bisect(f, (n + 0.1) * np.pi, (n + 0.9) * np.pi)
            beta_L[n - 1] = bl
            if bl < 30.0:
                sigma = (np.cosh(bl) - np.cos(bl)) / (np.sinh(bl) - np.sin(bl))
                phi = np.cosh(bl * xi) - np.cos(bl * xi) - sigma * (np.sinh(bl * xi) - np.sin(bl * xi))
            else:
                phi = np.exp(-bl * xi) - np.cos(bl * xi) + np.sin(bl * xi)
            modes[:, n - 1] = phi / np.max(np.abs(phi))
    elif boundary == "pinned_fixed":
        f = lambda bl: np.sin(bl) * np.cosh(bl) - np.cos(bl) * np.sinh(bl)
        for n in range(1, num_modes + 1):
            bl = _solve_root_bisect(f, (n + 0.05) * np.pi, (n + 0.45) * np.pi)
            beta_L[n - 1] = bl
            if bl < 30.0:
                sigma = (np.cosh(bl) - np.cos(bl)) / (np.sinh(bl) - np.sin(bl))
                phi = np.cosh(bl * xi) - np.cos(bl * xi) - sigma * (np.sinh(bl * xi) - np.sin(bl * xi))
            else:
                phi = np.exp(-bl * xi) - np.cos(bl * xi) + np.sin(bl * xi)
            modes[:, n - 1] = phi / np.max(np.abs(phi))
    else:
        raise ValueError("boundary must be 'simply_supported', 'cantilever', 'fixed_fixed', or 'pinned_fixed'")

    factor = np.sqrt((youngs_modulus * moment_of_inertia) / (linear_mass_density * (length ** 4)))
    wn = (beta_L ** 2) * factor
    return {
        "x": x,
        "beta_L": beta_L,
        "wn": wn,
        "fn_hz": wn / (2.0 * np.pi),
        "modes": modes,
    }


def plate_modal_analysis(
    length_x,
    length_y,
    thickness,
    youngs_modulus,
    density,
    poissons_ratio=0.3,
    num_modes=6,
    nx=41,
    ny=41,
):
    """Analytical Kirchhoff-Love modal frequencies and 2D surfaces for a simply-supported rectangular plate."""
    vals = (length_x, length_y, thickness, youngs_modulus, density)
    if any(not np.isfinite(v) or v <= 0 for v in vals):
        raise ValueError("plate geometry and material properties must be positive and finite")
    if not np.isfinite(poissons_ratio) or not (-1.0 < poissons_ratio < 0.5):
        raise ValueError("poissons_ratio must lie in (-1, 0.5)")
    if num_modes < 1 or nx < 5 or ny < 5:
        raise ValueError("num_modes >= 1, nx >= 5, ny >= 5 required")

    D = (youngs_modulus * (thickness ** 3)) / (12.0 * (1.0 - poissons_ratio ** 2))
    coeff = (np.pi ** 2) * np.sqrt(D / (density * thickness))

    max_idx = max(6, int(np.ceil(np.sqrt(num_modes) * 2.5)))
    candidates = []
    for m in range(1, max_idx + 1):
        for n in range(1, max_idx + 1):
            wn = coeff * ((m / length_x) ** 2 + (n / length_y) ** 2)
            candidates.append((wn, m, n))
    candidates.sort(key=lambda item: item[0])
    selected = candidates[:num_modes]

    x = np.linspace(0.0, length_x, int(nx))
    y = np.linspace(0.0, length_y, int(ny))
    X, Y = np.meshgrid(x, y, indexing="xy")

    wn_arr = np.array([item[0] for item in selected], dtype=float)
    indices = [(item[1], item[2]) for item in selected]
    shapes = np.zeros((num_modes, len(y), len(x)), dtype=float)
    for idx, (_, m, n) in enumerate(selected):
        shapes[idx] = np.sin(m * np.pi * X / length_x) * np.sin(n * np.pi * Y / length_y)

    return {
        "X": X,
        "Y": Y,
        "wn": wn_arr,
        "fn_hz": wn_arr / (2.0 * np.pi),
        "mode_indices": indices,
        "mode_shapes": shapes,
    }


def jeffcott_rotor_response(
    mass,
    kx,
    ky,
    cx,
    cy,
    unbalance_mr,
    omega_grid,
    orbit_omega=None,
    num_orbit_points=200,
):
    """Uncoupled anisotropic Jeffcott rotor synchronous response and orbit trajectory."""
    if any(not np.isfinite(v) for v in (mass, kx, ky, cx, cy, unbalance_mr)):
        raise ValueError("rotor parameters must be finite")
    if mass <= 0 or kx <= 0 or ky <= 0 or cx < 0 or cy < 0 or unbalance_mr < 0:
        raise ValueError("mass and stiffnesses must be positive; damping and unbalance non-negative")
    om = finite_array(omega_grid, "omega_grid")
    X = (unbalance_mr * (om ** 2)) / (kx - mass * (om ** 2) + 1j * om * cx)
    Y = (-1j * unbalance_mr * (om ** 2)) / (ky - mass * (om ** 2) + 1j * om * cy)

    whirl_sign = np.sign(-np.imag(np.conj(X) * Y))
    res = {
        "omega": om,
        "freq_hz": om / (2.0 * np.pi),
        "amp_x": np.abs(X),
        "amp_y": np.abs(Y),
        "major_semi_axis": np.maximum(np.abs(X), np.abs(Y)),
        "critical_hz_x": float(np.sqrt(kx / mass) / (2.0 * np.pi)),
        "critical_hz_y": float(np.sqrt(ky / mass) / (2.0 * np.pi)),
        "whirl_direction": np.where(whirl_sign >= 0, "forward", "backward"),
    }
    if orbit_omega is not None:
        if not np.isfinite(orbit_omega) or orbit_omega <= 0:
            raise ValueError("orbit_omega must be positive and finite")
        Xo = (unbalance_mr * (orbit_omega ** 2)) / (kx - mass * (orbit_omega ** 2) + 1j * orbit_omega * cx)
        Yo = (-1j * unbalance_mr * (orbit_omega ** 2)) / (ky - mass * (orbit_omega ** 2) + 1j * orbit_omega * cy)
        theta = np.linspace(0.0, 2.0 * np.pi, int(num_orbit_points), endpoint=False)
        res["orbit_x"] = np.real(Xo * np.exp(1j * theta))
        res["orbit_y"] = np.real(Yo * np.exp(1j * theta))
        res["orbit_whirl"] = "forward" if -np.imag(np.conj(Xo) * Yo) >= 0 else "backward"
    return res


def campbell_diagram_data(
    natural_freqs_hz,
    rpm_grid,
    orders=(1.0, 2.0, 3.0),
    gyroscopic_split=0.0,
):
    """Compute Campbell diagram speed-vs-frequency lines and critical speed crossings."""
    fn = finite_array(natural_freqs_hz, "natural_freqs_hz")
    rpms = finite_array(rpm_grid, "rpm_grid")
    if fn.ndim != 1 or np.any(fn <= 0) or rpms.ndim != 1 or len(rpms) < 2 or np.any(rpms < 0):
        raise ValueError("positive natural_freqs_hz and non-negative rpm_grid (>=2 points) required")
    if not np.isfinite(gyroscopic_split) or gyroscopic_split < 0:
        raise ValueError("gyroscopic_split must be finite and non-negative")

    shaft_hz = rpms / 60.0
    order_lines = {float(order): float(order) * shaft_hz for order in orders}
    mode_curves = {}
    crossings = []

    for idx, f0 in enumerate(fn):
        if gyroscopic_split > 0.0:
            fw = f0 + gyroscopic_split * shaft_hz
            bw = np.maximum(0.0, f0 - gyroscopic_split * shaft_hz)
            mode_curves[f"Mode {idx + 1} Forward"] = fw
            mode_curves[f"Mode {idx + 1} Backward"] = bw
            targets = [(f"Mode {idx + 1} Forward", fw), (f"Mode {idx + 1} Backward", bw)]
        else:
            const_line = np.full_like(shaft_hz, f0)
            mode_curves[f"Mode {idx + 1}"] = const_line
            targets = [(f"Mode {idx + 1}", const_line)]

        for label, curve in targets:
            for order, o_line in order_lines.items():
                diff = o_line - curve
                exact_zeros = np.where(np.isclose(diff, 0.0, atol=1e-12))[0]
                for i in exact_zeros:
                    crossings.append({
                        "mode": label,
                        "order": order,
                        "critical_rpm": float(rpms[i]),
                        "freq_hz": float(o_line[i]),
                    })
                sign_changes = np.where(diff[:-1] * diff[1:] < 0.0)[0]
                for i in sign_changes:
                    if i in exact_zeros or (i + 1) in exact_zeros:
                        continue
                    denom = diff[i] - diff[i + 1]
                    alpha = 0.0 if denom == 0 else diff[i] / denom
                    rpm_c = float(rpms[i] + alpha * (rpms[i + 1] - rpms[i]))
                    freq_c = float(o_line[i] + alpha * (o_line[i + 1] - o_line[i]))
                    crossings.append({
                        "mode": label,
                        "order": order,
                        "critical_rpm": rpm_c,
                        "freq_hz": freq_c,
                    })

    return {
        "rpm": rpms,
        "shaft_hz": shaft_hz,
        "mode_curves": mode_curves,
        "order_lines": order_lines,
        "crossings": sorted(crossings, key=lambda c: c["critical_rpm"]),
    }
