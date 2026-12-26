"""2D Euler-Bernoulli Beam & Portal Frame Finite Element (FEM) solver."""
import numpy as np


class BeamFrameFEM:
    """2D beam/frame FEM with 3 DOFs per node: (u_x, v_y, theta_z)."""

    def __init__(self, nodes, elements, fixed_dofs):
        self.nodes = np.asarray(nodes, dtype=float)
        if self.nodes.ndim != 2 or self.nodes.shape[1] != 2 or len(self.nodes) < 2:
            raise ValueError("nodes must be an (N, 2) array with at least 2 nodes")
        self.elements = list(elements)
        if not self.elements:
            raise ValueError("at least one element is required")
        self.num_dofs = 3 * len(self.nodes)
        self.fixed_dofs = sorted(set(int(d) for d in fixed_dofs))
        if any(d < 0 or d >= self.num_dofs for d in self.fixed_dofs):
            raise ValueError("fixed_dofs index out of range")
        self.free_dofs = [d for d in range(self.num_dofs) if d not in self.fixed_dofs]
        if not self.free_dofs:
            raise ValueError("at least one free DOF is required")
        self.K, self.M = self._assemble()

    def _element_matrices(self, n1, n2, E, A, I, rho):
        x1, y1 = self.nodes[n1]
        x2, y2 = self.nodes[n2]
        dx, dy = x2 - x1, y2 - y1
        L = float(np.hypot(dx, dy))
        if L <= 0 or any(v <= 0 for v in (E, A, I, rho)):
            raise ValueError("element length and material/section properties must be positive")
        c, s = dx / L, dy / L

        ea_l = E * A / L
        ei_l3 = E * I / (L ** 3)
        k_loc = np.array([
            [ea_l, 0, 0, -ea_l, 0, 0],
            [0, 12 * ei_l3, 6 * E * I / (L ** 2), 0, -12 * ei_l3, 6 * E * I / (L ** 2)],
            [0, 6 * E * I / (L ** 2), 4 * E * I / L, 0, -6 * E * I / (L ** 2), 2 * E * I / L],
            [-ea_l, 0, 0, ea_l, 0, 0],
            [0, -12 * ei_l3, -6 * E * I / (L ** 2), 0, 12 * ei_l3, -6 * E * I / (L ** 2)],
            [0, 6 * E * I / (L ** 2), 2 * E * I / L, 0, -6 * E * I / (L ** 2), 4 * E * I / L],
        ], dtype=float)

        # Consistent mass matrix (axial + Euler-Bernoulli bending)
        m_fac = rho * A * L / 420.0
        m_loc = m_fac * np.array([
            [140, 0, 0, 70, 0, 0],
            [0, 156, 22 * L, 0, 54, -13 * L],
            [0, 22 * L, 4 * L * L, 0, 13 * L, -3 * L * L],
            [70, 0, 0, 140, 0, 0],
            [0, 54, 13 * L, 0, 156, -22 * L],
            [0, -13 * L, -3 * L * L, 0, -22 * L, 4 * L * L],
        ], dtype=float)

        T3 = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]], dtype=float)
        T = np.block([[T3, np.zeros((3, 3))], [np.zeros((3, 3)), T3]])
        return T.T @ k_loc @ T, T.T @ m_loc @ T

    def _assemble(self):
        K = np.zeros((self.num_dofs, self.num_dofs), dtype=float)
        M = np.zeros((self.num_dofs, self.num_dofs), dtype=float)
        for elem in self.elements:
            n1, n2, E, A, I, rho = elem
            ke, me = self._element_matrices(int(n1), int(n2), float(E), float(A), float(I), float(rho))
            dofs = [3 * n1, 3 * n1 + 1, 3 * n1 + 2, 3 * n2, 3 * n2 + 1, 3 * n2 + 2]
            idx = np.ix_(dofs, dofs)
            K[idx] += ke
            M[idx] += me
        return K, M

    def solve_static(self, nodal_loads):
        """Solve K*u = F; nodal_loads is length 3*num_nodes or dict {dof: load}."""
        F = np.zeros(self.num_dofs, dtype=float)
        if isinstance(nodal_loads, dict):
            for dof, val in nodal_loads.items():
                F[int(dof)] = float(val)
        else:
            arr = np.asarray(nodal_loads, dtype=float)
            if arr.shape != (self.num_dofs,):
                raise ValueError(f"nodal_loads must have length {self.num_dofs}")
            F = arr

        ff = np.ix_(self.free_dofs, self.free_dofs)
        u_free = np.linalg.solve(self.K[ff], F[self.free_dofs])
        u = np.zeros(self.num_dofs, dtype=float)
        u[self.free_dofs] = u_free
        reactions = self.K @ u - F
        return {"displacements": u, "reactions": reactions}

    def solve_modal(self, num_modes=4):
        """Solve generalized eigenvalue problem K_ff phi = w^2 M_ff phi."""
        ff = np.ix_(self.free_dofs, self.free_dofs)
        K_ff = self.K[ff]
        M_ff = self.M[ff]
        eigvals, eigvecs_f = np.linalg.eig(np.linalg.solve(M_ff, K_ff))
        real_pos = np.where((np.real(eigvals) > 1e-8) & (np.abs(np.imag(eigvals)) < 1e-6))[0]
        order = real_pos[np.argsort(np.real(eigvals[real_pos]))][: int(num_modes)]
        wn = np.sqrt(np.real(eigvals[order]))
        full_modes = np.zeros((self.num_dofs, len(order)), dtype=float)
        for k, col in enumerate(order):
            vec = np.real(eigvecs_f[:, col])
            vec = vec / np.max(np.abs(vec))
            full_modes[self.free_dofs, k] = vec
        return {
            "wn": wn,
            "fn_hz": wn / (2.0 * np.pi),
            "mode_shapes": full_modes,
        }


def cantilever_beam_fem(length=1.0, E=2.0e11, A=1.0e-4, I=8.333e-8, rho=7850.0, num_elements=10):
    """Build a uniform cantilever beam FEM mesh (clamped at x=0)."""
    xs = np.linspace(0.0, length, num_elements + 1)
    nodes = np.column_stack([xs, np.zeros_like(xs)])
    elements = [(i, i + 1, E, A, I, rho) for i in range(num_elements)]
    return BeamFrameFEM(nodes, elements, fixed_dofs=[0, 1, 2])


def simply_supported_beam_fem(length=1.0, E=2.0e11, A=1.0e-4, I=8.333e-8, rho=7850.0, num_elements=10):
    """Build a simply-supported beam FEM mesh (pinned at x=0, roller at x=L)."""
    xs = np.linspace(0.0, length, num_elements + 1)
    nodes = np.column_stack([xs, np.zeros_like(xs)])
    elements = [(i, i + 1, E, A, I, rho) for i in range(num_elements)]
    end_node = num_elements
    return BeamFrameFEM(nodes, elements, fixed_dofs=[0, 1, 3 * end_node + 1])


def portal_frame_fem(width=2.0, height=1.5, E=2.0e11, A=4.0e-4, I=2.0e-7, rho=7850.0, elems_per_member=4):
    """Build a 2D symmetric portal frame FEM mesh with fixed column bases."""
    nodes = []
    elements = []
    # Left column bottom (0,0) -> top (0, height)
    for i in range(elems_per_member + 1):
        nodes.append([0.0, height * i / elems_per_member])
    for i in range(elems_per_member):
        elements.append((i, i + 1, E, A, I, rho))
    top_left = elems_per_member

    # Top beam (0, height) -> (width, height)
    for i in range(1, elems_per_member + 1):
        nodes.append([width * i / elems_per_member, height])
    prev = top_left
    for i in range(elems_per_member):
        nxt = top_left + 1 + i
        elements.append((prev, nxt, E, A, I, rho))
        prev = nxt
    top_right = prev

    # Right column top (width, height) -> bottom (width, 0)
    for i in range(1, elems_per_member + 1):
        nodes.append([width, height * (1.0 - i / elems_per_member)])
    prev = top_right
    for i in range(elems_per_member):
        nxt = top_right + 1 + i
        elements.append((prev, nxt, E, A, I, rho))
        prev = nxt
    bot_right = prev

    fixed = [0, 1, 2, 3 * bot_right, 3 * bot_right + 1, 3 * bot_right + 2]
    return BeamFrameFEM(nodes, elements, fixed_dofs=fixed)
