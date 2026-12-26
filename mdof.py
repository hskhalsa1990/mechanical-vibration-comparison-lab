"""MDOF modal analysis, Rayleigh damping, complex modes, MAC, FRF, and Newmark solver."""
import numpy as np

from _utils import finite_array


def modal_analysis(mass_matrix, stiffness_matrix):
    """Undamped generalized eigen solution K phi = w^2 M phi (small dense systems)."""
    M, K = finite_array(mass_matrix, "mass matrix"), finite_array(stiffness_matrix, "stiffness matrix")
    if M.ndim != 2 or M.shape[0] != M.shape[1] or K.shape != M.shape:
        raise ValueError("M and K must be square matrices of equal size")
    if not np.allclose(M, M.T) or not np.allclose(K, K.T):
        raise ValueError("M and K must be symmetric")
    try:
        A = np.linalg.solve(M, K)
    except np.linalg.LinAlgError as exc:
        raise ValueError("mass matrix must be invertible") from exc
    eigvals, eigvecs = np.linalg.eig(A)
    if np.any(np.real(eigvals) <= 0) or np.max(np.abs(np.imag(eigvals))) > 1e-8:
        raise ValueError("system must have positive real eigenvalues")
    order = np.argsort(np.real(eigvals))
    wn = np.sqrt(np.real(eigvals[order]))
    modes = np.real(eigvecs[:, order])
    modes = modes / np.max(np.abs(modes), axis=0)
    return wn, wn / (2.0 * np.pi), modes


def rayleigh_damping_matrix(mass_matrix, stiffness_matrix, freq1_hz, zeta1, freq2_hz, zeta2):
    """Compute proportional Rayleigh damping C = alpha*M + beta*K matching two modal dampings."""
    M, K = finite_array(mass_matrix, "mass matrix"), finite_array(stiffness_matrix, "stiffness matrix")
    if M.shape != K.shape or M.ndim != 2 or M.shape[0] != M.shape[1]:
        raise ValueError("M and K must be square matrices of equal size")
    if any(not np.isfinite(v) for v in (freq1_hz, zeta1, freq2_hz, zeta2)):
        raise ValueError("frequencies and damping ratios must be finite")
    if freq1_hz <= 0 or freq2_hz <= 0 or np.isclose(freq1_hz, freq2_hz) or zeta1 < 0 or zeta2 < 0:
        raise ValueError("distinct positive frequencies and non-negative damping ratios required")
    w1, w2 = 2.0 * np.pi * freq1_hz, 2.0 * np.pi * freq2_hz
    coeff_mat = 0.5 * np.array([[1.0 / w1, w1], [1.0 / w2, w2]], dtype=float)
    alpha, beta = np.linalg.solve(coeff_mat, np.array([zeta1, zeta2], dtype=float))
    C = alpha * M + beta * K
    return C, float(alpha), float(beta)


def damped_modal_analysis(mass_matrix, damping_matrix, stiffness_matrix):
    """State-space complex modal analysis for general damped MDOF systems."""
    M = finite_array(mass_matrix, "M")
    C = finite_array(damping_matrix, "C")
    K = finite_array(stiffness_matrix, "K")
    n = M.shape[0]
    if M.ndim != 2 or any(a.shape != (n, n) for a in (M, C, K)):
        raise ValueError("M, C, and K must have matching square shapes")
    try:
        m_inv_k = np.linalg.solve(M, K)
        m_inv_c = np.linalg.solve(M, C)
    except np.linalg.LinAlgError as exc:
        raise ValueError("mass matrix must be invertible") from exc

    Z = np.zeros((n, n), dtype=float)
    I = np.eye(n, dtype=float)
    A = np.block([[Z, I], [-m_inv_k, -m_inv_c]])
    eigvals, eigvecs = np.linalg.eig(A)

    pos_imag = np.where(np.imag(eigvals) > 1e-10)[0]
    if len(pos_imag) == 0:
        raise ValueError("no oscillatory underdamped modes found")
    wn = np.abs(eigvals[pos_imag])
    order = np.argsort(wn)
    sel = pos_imag[order]

    lam = eigvals[sel]
    wn_sorted = np.abs(lam)
    wd_sorted = np.imag(lam)
    zeta_sorted = -np.real(lam) / wn_sorted
    modes = eigvecs[:n, sel]
    modes = modes / np.max(np.abs(modes), axis=0)
    return {
        "wn": wn_sorted,
        "fn_hz": wn_sorted / (2.0 * np.pi),
        "wd": wd_sorted,
        "fd_hz": wd_sorted / (2.0 * np.pi),
        "zeta": zeta_sorted,
        "modes": modes,
    }


def modal_assurance_criterion(modes_a, modes_b):
    """Return Modal Assurance Criterion (MAC) matrix with entries in [0, 1]."""
    A = np.asarray(modes_a, dtype=complex)
    B = np.asarray(modes_b, dtype=complex)
    if A.ndim != 2 or B.ndim != 2 or A.shape[0] != B.shape[0]:
        raise ValueError("mode matrices must be 2D with matching DOF row counts")
    if not (np.all(np.isfinite(A)) and np.all(np.isfinite(B))):
        raise ValueError("mode matrices must contain finite values")
    na = np.sum(np.abs(A) ** 2, axis=0)
    nb = np.sum(np.abs(B) ** 2, axis=0)
    if np.any(na == 0) or np.any(nb == 0):
        raise ValueError("mode vectors must be non-zero")
    cross = np.abs(A.conj().T @ B) ** 2
    return np.real(cross / np.outer(na, nb))


def mdof_frequency_response(M, C, K, omega, force_vector=None):
    """Complex steady-state displacement response for MDOF harmonic forcing."""
    M, C, K = map(lambda a: finite_array(a, "matrix"), (M, C, K))
    n = M.shape[0]
    if any(a.shape != (n, n) for a in (M, C, K)):
        raise ValueError("M, C and K must have matching square shapes")
    f = np.ones(n) if force_vector is None else finite_array(force_vector, "force vector")
    if f.shape != (n,):
        raise ValueError("force_vector length must match matrix size")
    om = finite_array(omega, "omega")
    out = np.empty((len(np.atleast_1d(om)), n), dtype=complex)
    for i, w in enumerate(np.atleast_1d(om)):
        out[i] = np.linalg.solve(K - (w * w) * M + 1j * w * C, f)
    return out


def mdof_newmark_integration(M, C, K, t, force_history, x0=None, v0=None):
    """N-DOF Newmark-beta average-acceleration integration on a uniform time grid."""
    M, C, K = (finite_array(M, "M"), finite_array(C, "C"), finite_array(K, "K"))
    t = finite_array(t, "time")
    F = finite_array(force_history, "force_history")
    n = M.shape[0]
    if M.ndim != 2 or any(a.shape != (n, n) for a in (M, C, K)):
        raise ValueError("M, C, and K must have matching square shapes")
    if t.ndim != 1 or len(t) < 2 or np.any(np.diff(t) <= 0):
        raise ValueError("time must be a strictly increasing 1D array with at least 2 points")
    dt = t[1] - t[0]
    if not np.allclose(np.diff(t), dt):
        raise ValueError("uniform time grid required")
    if F.shape != (len(t), n):
        raise ValueError(f"force_history must have shape ({len(t)}, {n})")
    u0 = np.zeros(n) if x0 is None else finite_array(x0, "x0")
    vel0 = np.zeros(n) if v0 is None else finite_array(v0, "v0")
    if u0.shape != (n,) or vel0.shape != (n,):
        raise ValueError("x0 and v0 must have length matching matrix size")

    beta, gamma = 0.25, 0.5
    b0 = 1.0 / (beta * dt ** 2)
    b1 = gamma / (beta * dt)
    b2 = 1.0 / (beta * dt)
    b3 = 1.0 / (2.0 * beta) - 1.0
    b4 = gamma / beta - 1.0
    b5 = dt * (gamma / (2.0 * beta) - 1.0)

    u = np.zeros((len(t), n), dtype=float)
    v = np.zeros((len(t), n), dtype=float)
    a = np.zeros((len(t), n), dtype=float)
    u[0], v[0] = u0, vel0
    a[0] = np.linalg.solve(M, F[0] - C @ vel0 - K @ u0)

    keff_inv = np.linalg.inv(K + b0 * M + b1 * C)
    for i in range(len(t) - 1):
        peff = F[i + 1] + M @ (b0 * u[i] + b2 * v[i] + b3 * a[i]) + C @ (b1 * u[i] + b4 * v[i] + b5 * a[i])
        u[i + 1] = keff_inv @ peff
        a[i + 1] = b0 * (u[i + 1] - u[i]) - b2 * v[i] - b3 * a[i]
        v[i + 1] = v[i] + dt * ((1.0 - gamma) * a[i] + gamma * a[i + 1])
    return u, v, a


def mdof_chain_system(masses, stiffnesses, dampings=None):
    """Build symmetric N-DOF serial spring-mass-damper chain M, C, K (fixed base at DOF 0)."""
    m = finite_array(masses, "masses")
    k = finite_array(stiffnesses, "stiffnesses")
    n = len(m)
    if m.ndim != 1 or k.ndim != 1 or len(k) != n or n < 1:
        raise ValueError("masses and stiffnesses must be equal-length non-empty 1D arrays")
    if np.any(m <= 0) or np.any(k <= 0):
        raise ValueError("masses and stiffnesses must be positive")
    c = np.zeros(n, dtype=float) if dampings is None else finite_array(dampings, "dampings")
    if c.shape != (n,) or np.any(c < 0):
        raise ValueError("dampings must match masses length and be non-negative")

    M = np.diag(m)
    K = np.zeros((n, n), dtype=float)
    C = np.zeros((n, n), dtype=float)
    for i in range(n):
        K[i, i] += k[i]
        C[i, i] += c[i]
        if i + 1 < n:
            K[i, i] += k[i + 1]
            K[i, i + 1] -= k[i + 1]
            K[i + 1, i] -= k[i + 1]
            C[i, i] += c[i + 1]
            C[i, i + 1] -= c[i + 1]
            C[i + 1, i] -= c[i + 1]
    return M, C, K
