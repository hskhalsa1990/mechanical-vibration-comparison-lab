# Mechanical Vibration Comparison Lab

Educational Python toolkit and offline browser dashboard for mechanical vibration analysis (SI units).

> Educational use only. Not a certified engineering or machine-diagnostic tool.

**Known limitation:** damping identification from free-decay data is unreliable for fast or noisy decays.

## Quick start

```bash
pip install -r requirements.txt
python -m pytest -q
python run_demo.py
python vibration_cli.py --help
```

Open `vibration_dashboard.html` in a browser.

## Governing equations

**Single degree of freedom**

$$m\ddot{x}+c\dot{x}+kx=F(t),\quad \omega_n=\sqrt{k/m},\quad \zeta=\frac{c}{2\sqrt{km}},\quad \omega_d=\omega_n\sqrt{1-\zeta^2}$$

**Magnification and transmissibility** ($r=\omega/\omega_n$)

$$M=\frac{1}{\sqrt{(1-r^2)^2+(2\zeta r)^2}},\qquad T=\sqrt{\frac{1+(2\zeta r)^2}{(1-r^2)^2+(2\zeta r)^2}}$$

**Logarithmic decrement**

$$\delta=\frac{2\pi\zeta}{\sqrt{1-\zeta^2}}$$

**Tuned mass damper (Den Hartog)**, $\mu=m_2/m_1$

$$\frac{\omega_2}{\omega_1}=\frac{1}{1+\mu},\qquad \zeta_2=\sqrt{\frac{3\mu}{8(1+\mu)^3}}$$

**Multi degree of freedom**

$$\mathbf{M}\ddot{\mathbf{x}}+\mathbf{C}\dot{\mathbf{x}}+\mathbf{K}\mathbf{x}=\mathbf{f}(t),\qquad (\mathbf{K}-\omega^2\mathbf{M})\boldsymbol{\phi}=0$$

**Euler–Bernoulli beam**

$$EI\frac{\partial^4 w}{\partial x^4}+\rho A\frac{\partial^2 w}{\partial t^2}=0,\qquad \omega_n=\beta_n^2\sqrt{\frac{EI}{\rho A}}$$

**Simply supported plate**

$$\omega_{mn}=\pi^2\left[\left(\tfrac{m}{a}\right)^2+\left(\tfrac{n}{b}\right)^2\right]\sqrt{\frac{D}{\rho h}},\qquad D=\frac{Eh^3}{12(1-\nu^2)}$$

**Bearing fault frequencies** ($f_r$ shaft speed, $N$ balls, $\gamma=(d/D)\cos\beta$)

$$\mathrm{FTF}=\frac{f_r}{2}(1-\gamma),\quad \mathrm{BPFO}=\frac{Nf_r}{2}(1-\gamma),\quad \mathrm{BPFI}=\frac{Nf_r}{2}(1+\gamma),\quad \mathrm{BSF}=\frac{Df_r}{2d}(1-\gamma^2)$$

**Rotor balancing (single plane)**

$$\alpha=\frac{V_t-V_0}{m_t},\qquad m_c=-\frac{V_0}{\alpha}$$

**Duffing and Coulomb friction oscillators**

$$m\ddot{x}+c\dot{x}+kx+\alpha x^3=F\cos\omega t,\qquad m\ddot{x}+c\dot{x}+kx+\mu N\,\mathrm{sgn}(\dot{x})=F(t)$$

## Diagrams

### Beam Modes 3D

![Beam Modes 3D](beam_modes_3d.png)

### Beam Modes Upgraded

![Beam Modes Upgraded](beam_modes_upgraded.png)

### Campbell 3D

![Campbell 3D](campbell_3d.png)

### Envelope And Psd

![Envelope And Psd](envelope_and_psd.png)

### Fem Frame Beam Modes

![Fem Frame Beam Modes](fem_frame_beam_modes.png)

### Fft Spectrum

![Fft Spectrum](fft_spectrum.png)

### Frequency Comparison

![Frequency Comparison](frequency_comparison.png)

### Frequency Comparison Upgraded

![Frequency Comparison Upgraded](frequency_comparison_upgraded.png)

### Magnification 3D

![Magnification 3D](magnification_3d.png)

### Mdof 3Dof Diagram 3D

![Mdof 3Dof Diagram 3D](mdof_3dof_diagram_3d.png)

### Mdof Mode Shapes

![Mdof Mode Shapes](mdof_mode_shapes.png)

### Nonlinear Duffing Coulomb

![Nonlinear Duffing Coulomb](nonlinear_duffing_coulomb.png)

### Phase Space 3D

![Phase Space 3D](phase_space_3d.png)

### Plate Modes 3D

![Plate Modes 3D](plate_modes_3d.png)

### Rotor Orbit Upgraded

![Rotor Orbit Upgraded](rotor_orbit_upgraded.png)

### Runup Coastdown Orders

![Runup Coastdown Orders](runup_coastdown_orders.png)

### Sdof Bode 3D

![Sdof Bode 3D](sdof_bode_3d.png)

### Shock Response Spectrum

![Shock Response Spectrum](shock_response_spectrum.png)

### Systems 3D Comparison

![Systems 3D Comparison](systems_3d_comparison.png)

### Tmd Absorber Comparison

![Tmd Absorber Comparison](tmd_absorber_comparison.png)

### Tmd Surface 3D

![Tmd Surface 3D](tmd_surface_3d.png)

### Transmissibility 3D

![Transmissibility 3D](transmissibility_3d.png)

### Vibration Spectrogram

![Vibration Spectrogram](vibration_spectrogram.png)

### Waterfall 3D

![Waterfall 3D](waterfall_3d.png)

### Magnification Surface 360

![Magnification Surface 360](magnification_surface_360.gif)

### Phase Space 360

![Phase Space 360](phase_space_360.gif)

### Plate Mode 360

![Plate Mode 360](plate_mode_360.gif)

### Rotor Orbit 360

![Rotor Orbit 360](rotor_orbit_360.gif)

### Rotor Whirl 3D 360

![Rotor Whirl 3D 360](rotor_whirl_3d_360.gif)

### Tmd Surface 360

![Tmd Surface 360](tmd_surface_360.gif)

### Waterfall 360

![Waterfall 360](waterfall_360.gif)

## License

MIT. See `LICENSE`.
