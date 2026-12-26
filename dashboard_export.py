"""Export a mobile-friendly, bilingual (English / Punjabi) offline HTML5 interactive Vibration Lab."""
from pathlib import Path


_DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Mechanical Vibration Comparison Lab — v4.1 Interactive</title>
<style>
  :root {
    --bg: #0b1120;
    --panel: #111827;
    --panel-2: #1e293b;
    --border: #2c3a4f;
    --text: #e2e8f0;
    --muted: #94a3b8;
    --accent: #38bdf8;
    --accent-2: #f97316;
    --accent-3: #22c55e;
    --accent-4: #a855f7;
    --danger: #ef4444;
    --warn: #eab308;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Noto Sans Gurmukhi", sans-serif;
    background: var(--bg);
    color: var(--text);
    line-height: 1.45;
  }
  header {
    padding: 14px 18px;
    border-bottom: 1px solid var(--border);
    background: linear-gradient(90deg, #0f172a, #172554 60%, #0f172a);
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
  }
  header h1 { margin: 0; font-size: 1.15rem; }
  header p { margin: 2px 0 0; font-size: 0.82rem; color: var(--muted); }
  .header-actions { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .lang-btn, .print-btn {
    border: 1px solid rgba(56, 189, 248, 0.45);
    background: rgba(56, 189, 248, 0.14);
    color: var(--accent);
    padding: 7px 12px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 0.82rem;
    font-weight: 600;
    min-height: 36px;
  }
  .print-btn { border-color: rgba(34, 197, 94, 0.45); background: rgba(34, 197, 94, 0.14); color: var(--accent-3); }
  .tabs {
    display: flex;
    gap: 8px;
    padding: 10px 16px;
    border-bottom: 1px solid var(--border);
    overflow-x: auto;
    background: var(--panel);
    -webkit-overflow-scrolling: touch;
  }
  .tab-btn {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--muted);
    padding: 8px 13px;
    border-radius: 8px;
    cursor: pointer;
    font-size: 0.85rem;
    white-space: nowrap;
    min-height: 38px;
  }
  .tab-btn.active { background: var(--accent); color: #0b1120; border-color: var(--accent); font-weight: 700; }
  main { max-width: 1320px; margin: 0 auto; padding: 14px 16px 36px; }
  .tab-panel { display: none; }
  .tab-panel.active { display: block; }
  .grid { display: grid; grid-template-columns: 350px 1fr; gap: 16px; }
  @media (max-width: 920px) { .grid { grid-template-columns: 1fr; } }
  .card {
    background: var(--panel);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 14px;
    min-width: 0;
  }
  .card h2, .card h3 { margin: 0 0 10px; font-size: 0.98rem; color: #f8fafc; }
  .control { margin-bottom: 10px; }
  .control label { display: flex; justify-content: space-between; font-size: 0.82rem; color: var(--muted); margin-bottom: 4px; gap: 8px; }
  .control label span.val { color: var(--text); font-family: ui-monospace, monospace; }
  input[type="range"] { width: 100%; accent-color: var(--accent); min-height: 26px; }
  input[type="number"], select, input[type="file"], button.action {
    width: 100%;
    background: var(--panel-2);
    color: var(--text);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 7px 10px;
    font-size: 0.85rem;
    min-height: 38px;
  }
  button.action {
    cursor: pointer;
    font-weight: 600;
    background: rgba(56, 189, 248, 0.16);
    border-color: rgba(56, 189, 248, 0.45);
    color: var(--accent);
    margin-top: 6px;
  }
  .row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .row-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8px; }
  @media (max-width: 560px) { .row-3 { grid-template-columns: 1fr 1fr; } }
  .metrics { display: grid; grid-template-columns: repeat(auto-fit, minmax(128px, 1fr)); gap: 8px; margin-bottom: 12px; }
  .metric-box { background: var(--panel-2); border: 1px solid var(--border); border-radius: 10px; padding: 9px 11px; }
  .metric-box .k { font-size: 0.72rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.03em; }
  .metric-box .v { font-size: 1.0rem; font-weight: 700; font-family: ui-monospace, monospace; margin-top: 2px; }
  canvas { width: 100%; height: auto; background: #080d1a; border: 1px solid var(--border); border-radius: 10px; display: block; }
  .canvas-stack { display: grid; gap: 12px; min-width: 0; }
  .table-wrap { overflow-x: auto; }
  table { width: 100%; border-collapse: collapse; font-size: 0.82rem; }
  th, td { padding: 7px 9px; border-bottom: 1px solid var(--border); text-align: left; white-space: nowrap; }
  th { color: var(--muted); font-weight: 600; background: rgba(30, 41, 59, 0.65); }
  .zone-pill { display: inline-block; padding: 3px 10px; border-radius: 999px; font-weight: 700; font-size: 0.78rem; }
  .zone-A { background: rgba(34, 197, 94, 0.2); color: #4ade80; }
  .zone-B { background: rgba(56, 189, 248, 0.2); color: #38bdf8; }
  .zone-C { background: rgba(234, 179, 8, 0.22); color: #facc15; }
  .zone-D { background: rgba(239, 68, 68, 0.22); color: #f87171; }
  .note { font-size: 0.78rem; color: var(--muted); margin-top: 8px; }
  @media print {
    body { background: #ffffff; color: #0f172a; }
    .tabs, .header-actions, input[type="range"], button.action, input[type="file"] { display: none !important; }
    .card, .metric-box { background: #ffffff; border-color: #cbd5e1; color: #0f172a; }
    .tab-panel { display: block !important; page-break-after: always; }
    canvas { background: #0f172a; }
  }
</style>
</head>
<body>
<header>
  <div>
    <h1 id="hdr-title">Mechanical Vibration Comparison Lab — v4.1</h1>
    <p id="hdr-sub">CSV FFT/PSD, Parameter ID, Bearing Faults, ISO 20816, Design Comparison PDF, Balancing &amp; 3D/360°</p>
  </div>
  <div class="header-actions">
    <button class="lang-btn" id="lang-toggle">ਪੰਜਾਬੀ / English</button>
    <button class="print-btn" id="print-report-btn">Print / PDF Report</button>
  </div>
</header>

<div class="tabs">
  <button class="tab-btn active" data-tab="sdof" data-i18n="tab_sdof">1. Design A vs B &amp; Bode</button>
  <button class="tab-btn" data-tab="tmd" data-i18n="tab_tmd">2. TMD &amp; Isolator</button>
  <button class="tab-btn" data-tab="rotor" data-i18n="tab_rotor">3. Rotor Orbit &amp; Balancing</button>
  <button class="tab-btn" data-tab="signal" data-i18n="tab_signal">4. CSV FFT/PSD, Bearing &amp; ISO 20816</button>
  <button class="tab-btn" data-tab="explore3d" data-i18n="tab_3d">5. 3D &amp; 360° Explorer</button>
</div>

<main>
  <!-- TAB 1: DESIGN A vs B & SDOF BODE -->
  <section id="tab-sdof" class="tab-panel active">
    <div class="grid">
      <div class="card">
        <h2 data-i18n="design_a_title">Design A (Baseline)</h2>
        <div class="control"><label>Mass mA (kg) <span class="val" id="sdof-m-val">1.00</span></label><input id="sdof-m" type="range" min="0.2" max="10" step="0.1" value="1.0" /></div>
        <div class="control"><label>Stiffness kA (N/m) <span class="val" id="sdof-k-val">100</span></label><input id="sdof-k" type="range" min="20" max="1000" step="5" value="100" /></div>
        <div class="control"><label>Damping cA (N·s/m) <span class="val" id="sdof-c-val">2.0</span></label><input id="sdof-c" type="range" min="0" max="30" step="0.2" value="2.0" /></div>
        <hr style="border-color:var(--border); margin:12px 0;" />
        <h2 data-i18n="design_b_title">Design B (Comparison)</h2>
        <div class="control"><label>Mass mB (kg) <span class="val" id="sdof-mb-val">1.50</span></label><input id="sdof-mb" type="range" min="0.2" max="10" step="0.1" value="1.5" /></div>
        <div class="control"><label>Stiffness kB (N/m) <span class="val" id="sdof-kb-val">160</span></label><input id="sdof-kb" type="range" min="20" max="1000" step="5" value="160" /></div>
        <div class="control"><label>Damping cB (N·s/m) <span class="val" id="sdof-cb-val">6.0</span></label><input id="sdof-cb" type="range" min="0" max="30" step="0.2" value="6.0" /></div>
        <div class="control"><label><span data-i18n="op_freq">Operating Freq (Hz)</span> <span class="val" id="sdof-fop-val">5.0</span></label><input id="sdof-fop" type="range" min="0.5" max="25" step="0.5" value="5.0" /></div>
        <div class="row-2">
          <div class="control">
            <label data-i18n="plot_mode">Plot Mode</label>
            <select id="sdof-mode">
              <option value="mag">Magnification M(f)</option>
              <option value="bode">Bode (dB)</option>
              <option value="trans">Transmissibility T(f)</option>
              <option value="unbalance">Unbalance</option>
            </select>
          </div>
          <div class="control">
            <label data-i18n="transient_mode">Transient</label>
            <select id="sdof-transient">
              <option value="free">Free (x0=20 mm)</option>
              <option value="step">Step (10 N)</option>
              <option value="impulse">Impulse (1 N·s)</option>
            </select>
          </div>
        </div>
      </div>
      <div class="canvas-stack">
        <div class="card">
          <h3 data-i18n="side_by_side">Side-by-Side Design Comparison (A vs B)</h3>
          <div class="table-wrap"><table id="ab-table"></table></div>
        </div>
        <div class="card">
          <canvas id="sdof-frf-canvas" width="840" height="240"></canvas>
          <div style="height:10px"></div>
          <canvas id="sdof-time-canvas" width="840" height="190"></canvas>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 2: TMD & ISOLATOR -->
  <section id="tab-tmd" class="tab-panel">
    <div class="grid">
      <div class="card">
        <h2 data-i18n="tmd_title">Tuned Mass Damper (2-DOF)</h2>
        <div class="control"><label>Primary m1 (kg) <span class="val" id="tmd-m1-val">10.0</span></label><input id="tmd-m1" type="range" min="1" max="50" step="0.5" value="10" /></div>
        <div class="control"><label>Primary k1 (N/m) <span class="val" id="tmd-k1-val">1000</span></label><input id="tmd-k1" type="range" min="100" max="5000" step="50" value="1000" /></div>
        <div class="control"><label>Mass Ratio &mu; <span class="val" id="tmd-mu-val">0.05</span></label><input id="tmd-mu" type="range" min="0.01" max="0.25" step="0.01" value="0.05" /></div>
        <div class="control"><label>Absorber &zeta;2 <span class="val" id="tmd-z2-val">0.134</span></label><input id="tmd-z2" type="range" min="0.005" max="0.5" step="0.005" value="0.134" /></div>
        <button class="action" id="tmd-opt-btn" data-i18n="apply_den_hartog">Apply Den Hartog Optimal</button>
        <hr style="border-color:var(--border); margin:14px 0;" />
        <h2 data-i18n="isolator_title">Passive Isolator Sizing</h2>
        <div class="control"><label>Operating Speed (Hz) <span class="val" id="iso-f-val">30</span></label><input id="iso-f" type="range" min="5" max="120" step="1" value="30" /></div>
        <div class="control"><label>Target T <span class="val" id="iso-t-val">0.10</span></label><input id="iso-t" type="range" min="0.02" max="0.50" step="0.02" value="0.10" /></div>
      </div>
      <div class="canvas-stack">
        <div class="metrics" id="tmd-metrics"></div>
        <div class="card"><canvas id="tmd-canvas" width="840" height="360"></canvas></div>
      </div>
    </div>
  </section>

  <!-- TAB 3: ROTOR ORBIT, BALANCING & BEAM -->
  <section id="tab-rotor" class="tab-panel">
    <div class="grid">
      <div class="card">
        <h2 data-i18n="rotor_title">Anisotropic Jeffcott Rotor &amp; Beam</h2>
        <div class="control"><label>Spin Speed (Hz) <span class="val" id="rot-f-val">18.0</span></label><input id="rot-f" type="range" min="2" max="45" step="0.5" value="18" /></div>
        <div class="control"><label>Anisotropy ky/kx <span class="val" id="rot-ky-val">1.60</span></label><input id="rot-ky" type="range" min="0.5" max="2.5" step="0.05" value="1.6" /></div>
        <div class="control"><label>Damping &zeta; <span class="val" id="rot-z-val">0.08</span></label><input id="rot-z" type="range" min="0.02" max="0.4" step="0.01" value="0.08" /></div>
        <div class="control"><label>Beam BC</label><select id="beam-bc"><option value="simply_supported">Simply Supported</option><option value="cantilever">Cantilever</option><option value="fixed_fixed">Fixed-Fixed</option></select></div>
        <hr style="border-color:var(--border); margin:12px 0;" />
        <h2 data-i18n="balance_title">Single-Plane Rotor Balancing</h2>
        <div class="row-2">
          <div class="control"><label>V0 Amp</label><input id="bal-v0a" type="number" step="0.1" value="5.0" /></div>
          <div class="control"><label>V0 Deg</label><input id="bal-v0d" type="number" step="1" value="30" /></div>
        </div>
        <div class="row-2">
          <div class="control"><label>Vt Amp</label><input id="bal-vta" type="number" step="0.1" value="4.2" /></div>
          <div class="control"><label>Vt Deg</label><input id="bal-vtd" type="number" step="1" value="85" /></div>
        </div>
        <div class="row-2">
          <div class="control"><label>Trial Mass (g)</label><input id="bal-mtm" type="number" step="0.5" value="10" /></div>
          <div class="control"><label>Trial Deg</label><input id="bal-mtd" type="number" step="1" value="0" /></div>
        </div>
        <div class="metrics" id="bal-metrics" style="margin-top:8px;"></div>
      </div>
      <div class="canvas-stack">
        <div class="metrics" id="rot-metrics"></div>
        <div class="card row-2">
          <div><h3 data-i18n="orbit_title">2D Rotor Orbit</h3><canvas id="rot-canvas" width="380" height="290"></canvas></div>
          <div><h3 data-i18n="beam_title">Beam Modes 1–3</h3><canvas id="beam-canvas" width="380" height="290"></canvas></div>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 4: CSV FFT/PSD, PARAMETER ID, BEARING & ISO 20816 -->
  <section id="tab-signal" class="tab-panel">
    <div class="grid">
      <div class="card">
        <h2 data-i18n="csv_title">CSV Upload / Signal Lab</h2>
        <div class="control">
          <label data-i18n="upload_csv">Upload CSV (time_s, value)</label>
          <input id="sig-file" type="file" accept=".csv,.txt" />
        </div>
        <div class="control">
          <label data-i18n="preset_label">Or Demo Preset</label>
          <select id="sig-preset">
            <option value="tones">Multi-Tone + Impact (30, 90 Hz)</option>
            <option value="decay">Free Decay Ring-Down (12 Hz, ζ=0.04)</option>
            <option value="bearing">Bearing Outer Race Demo (BPFO 103.85 Hz)</option>
          </select>
        </div>
        <button class="action" id="sig-reset-btn" data-i18n="load_preset">Load Preset Signal</button>
        <hr style="border-color:var(--border); margin:12px 0;" />
        <h2 data-i18n="bearing_title">Bearing Fault Frequencies</h2>
        <div class="row-2">
          <div class="control"><label>RPM</label><input id="brg-rpm" type="number" value="1800" /></div>
          <div class="control"><label>Balls Nb</label><input id="brg-nb" type="number" value="9" /></div>
        </div>
        <div class="row-3">
          <div class="control"><label>Ball d (mm)</label><input id="brg-d" type="number" step="0.5" value="12" /></div>
          <div class="control"><label>Pitch D (mm)</label><input id="brg-D" type="number" step="0.5" value="52" /></div>
          <div class="control"><label>Angle (&deg;)</label><input id="brg-ang" type="number" step="1" value="0" /></div>
        </div>
        <hr style="border-color:var(--border); margin:12px 0;" />
        <h2 data-i18n="iso_title">ISO 20816 / Legacy 10816 Severity</h2>
        <div class="row-2">
          <div class="control"><label>Vel RMS (mm/s)</label><input id="iso-vrms" type="number" step="0.1" value="1.8" /></div>
          <div class="control"><label>Standard / Class</label>
            <select id="iso-cls">
              <option value="group2_rigid">ISO 20816-3 Group 2 Rigid (15–300 kW)</option>
              <option value="group2_flexible">ISO 20816-3 Group 2 Flex (15–300 kW)</option>
              <option value="group1_rigid">ISO 20816-3 Group 1 Rigid (&gt;300 kW)</option>
              <option value="group1_flexible">ISO 20816-3 Group 1 Flex (&gt;300 kW)</option>
              <option value="class_1">Legacy ISO 10816-1 Class I (&le;15 kW)</option>
              <option value="class_2" selected>Legacy ISO 10816-1 Class II (15–75 kW)</option>
              <option value="class_3">Legacy ISO 10816-1 Class III (Rigid &gt;75 kW)</option>
              <option value="class_4">Legacy ISO 10816-1 Class IV (Flex &gt;75 kW)</option>
            </select>
          </div>
        </div>
        <div id="iso-badge" style="margin-top:6px;"></div>
      </div>

      <div class="canvas-stack">
        <div class="metrics" id="sig-metrics"></div>
        <div class="card">
          <canvas id="sig-time-canvas" width="840" height="175"></canvas>
          <div style="height:10px"></div>
          <div class="row-2">
            <div><h3 data-i18n="fft_title">FFT Amplitude Spectrum</h3><canvas id="sig-fft-canvas" width="410" height="205"></canvas></div>
            <div><h3 data-i18n="psd_title">Welch PSD (unit&sup2;/Hz)</h3><canvas id="sig-psd-canvas" width="410" height="205"></canvas></div>
          </div>
        </div>
        <div class="card row-2">
          <div>
            <h3 data-i18n="peaks_title">Top Spectral Peaks</h3>
            <div class="table-wrap"><table id="peaks-table"></table></div>
          </div>
          <div>
            <h3 data-i18n="brg_table_title">Bearing Faults &amp; Extracted Modal</h3>
            <div class="table-wrap"><table id="bearing-table"></table></div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <!-- TAB 5: 3D & 360° EXPLORER -->
  <section id="tab-explore3d" class="tab-panel">
    <div class="grid">
      <div class="card">
        <h2 data-i18n="d3_title">3D &amp; 360° Model Controls</h2>
        <div class="control">
          <label>3D Model</label>
          <select id="d3-model">
            <option value="plate">3D Plate Mode Surface (m, n)</option>
            <option value="mag">3D SDOF Magnification M(r, &zeta;)</option>
            <option value="spiral">3D Phase-Space Decay Spiral</option>
            <option value="rotor3d">3D Jeffcott Rotor Shaft &amp; Orbit</option>
          </select>
        </div>
        <div class="control">
          <label>Plate Mode (m, n) <span class="val" id="d3-mn-val">(2, 2)</span></label>
          <div class="row-2"><input id="d3-m" type="range" min="1" max="4" step="1" value="2" /><input id="d3-n" type="range" min="1" max="4" step="1" value="2" /></div>
        </div>
        <div class="control"><label>Damping &zeta; <span class="val" id="d3-z-val">0.06</span></label><input id="d3-z" type="range" min="0.02" max="0.40" step="0.01" value="0.06" /></div>
        <div class="control"><label>Azimuth 360° <span class="val" id="d3-az-val">40°</span></label><input id="d3-az" type="range" min="0" max="360" step="1" value="40" /></div>
        <div class="control"><label>Elevation <span class="val" id="d3-el-val">28°</span></label><input id="d3-el" type="range" min="5" max="80" step="1" value="28" /></div>
        <button class="action" id="d3-spin-btn">Pause 360° Auto-Rotation</button>
      </div>
      <div class="canvas-stack">
        <div class="metrics" id="d3-metrics"></div>
        <div class="card"><canvas id="d3-canvas" width="840" height="420" style="cursor:grab;"></canvas></div>
      </div>
    </div>
  </section>
</main>

<script>
const $ = (id) => document.getElementById(id);

const I18N = {
  en: {
    hdr_title: "Mechanical Vibration Comparison Lab — v4.1",
    hdr_sub: "CSV FFT/PSD, Parameter ID, Bearing Faults, ISO 20816, Design Comparison PDF, Balancing & 3D/360°",
    print_btn: "Print / PDF Report",
    tab_sdof: "1. Design A vs B & Bode",
    tab_tmd: "2. TMD & Isolator",
    tab_rotor: "3. Rotor Orbit & Balancing",
    tab_signal: "4. CSV FFT/PSD, Bearing & ISO 20816",
    tab_3d: "5. 3D & 360° Explorer",
    design_a_title: "Design A (Baseline)",
    design_b_title: "Design B (Comparison)",
    side_by_side: "Side-by-Side Design Comparison (A vs B)",
    op_freq: "Operating Freq (Hz)",
    plot_mode: "Plot Mode",
    transient_mode: "Transient",
    tmd_title: "Tuned Mass Damper (2-DOF)",
    apply_den_hartog: "Apply Den Hartog Optimal",
    isolator_title: "Passive Isolator Sizing",
    rotor_title: "Anisotropic Jeffcott Rotor & Beam",
    balance_title: "Single-Plane Rotor Balancing",
    orbit_title: "2D Rotor Orbit",
    beam_title: "Beam Modes 1–3",
    csv_title: "CSV Upload / Signal Lab",
    upload_csv: "Upload CSV (time_s, value)",
    preset_label: "Or Demo Preset",
    load_preset: "Load Preset Signal",
    bearing_title: "Bearing Fault Frequencies",
    iso_title: "ISO 20816 Severity",
    fft_title: "FFT Amplitude Spectrum",
    psd_title: "Welch PSD (unit²/Hz)",
    peaks_title: "Top Spectral Peaks",
    brg_table_title: "Bearing Faults & Extracted Modal",
    d3_title: "3D & 360° Model Controls",
  },
  pa: {
    hdr_title: "ਮਕੈਨੀਕਲ ਵਾਈਬ੍ਰੇਸ਼ਨ ਕੰਪੈਰੀਜ਼ਨ ਲੈਬ — v4.1",
    hdr_sub: "CSV FFT/PSD, ਪੈਰਾਮੀਟਰ ਪਛਾਣ, ਬੇਅਰਿੰਗ ਫਾਲਟ, ISO 20816, PDF ਰਿਪੋਰਟ, ਬੈਲੈਂਸਿੰਗ ਅਤੇ 3D/360°",
    print_btn: "ਪ੍ਰਿੰਟ / PDF ਰਿਪੋਰਟ",
    tab_sdof: "1. ਡਿਜ਼ਾਈਨ A vs B ਤੇ Bode",
    tab_tmd: "2. TMD ਤੇ ਆਈਸੋਲੇਟਰ",
    tab_rotor: "3. ਰੋਟਰ ਆਰਬਿਟ ਤੇ ਬੈਲੈਂਸਿੰਗ",
    tab_signal: "4. CSV FFT/PSD, ਬੇਅਰਿੰਗ ਤੇ ISO",
    tab_3d: "5. 3D ਤੇ 360° ਐਕਸਪਲੋਰਰ",
    design_a_title: "ਡਿਜ਼ਾਈਨ A (ਬੇਸਲਾਈਨ)",
    design_b_title: "ਡਿਜ਼ਾਈਨ B (ਤੁਲਨਾ)",
    side_by_side: "ਦੋ ਡਿਜ਼ਾਈਨਾਂ ਦੀ ਨਾਲ-ਨਾਲ ਤੁਲਨਾ (A vs B)",
    op_freq: "ਓਪਰੇਟਿੰਗ ਫ੍ਰੀਕੁਐਂਸੀ (Hz)",
    plot_mode: "ਪਲਾਟ ਮੋਡ",
    transient_mode: "ਟ੍ਰਾਂਜ਼ੀਐਂਟ",
    tmd_title: "ਟਿਊਨਡ ਮਾਸ ਡੈਂਪਰ (TMD)",
    apply_den_hartog: "Den Hartog Optimal ਲਾਗੂ ਕਰੋ",
    isolator_title: "ਪੈਸਿਵ ਆਈਸੋਲੇਟਰ ਡਿਜ਼ਾਈਨ",
    rotor_title: "ਜੈਫਕੋਟ ਰੋਟਰ ਤੇ ਬੀਮ ਮੋਡਸ",
    balance_title: "ਸਿੰਗਲ-ਪਲੇਨ ਰੋਟਰ ਬੈਲੈਂਸਿੰਗ",
    orbit_title: "2D ਰੋਟਰ ਆਰਬਿਟ",
    beam_title: "ਬੀਮ ਮੋਡਸ 1–3",
    csv_title: "CSV ਅੱਪਲੋਡ / ਸਿਗਨਲ ਲੈਬ",
    upload_csv: "CSV ਅੱਪਲੋਡ ਕਰੋ (time_s, value)",
    preset_label: "ਜਾਂ ਡੈਮੋ ਸਿਗਨਲ ਚੁਣੋ",
    load_preset: "ਪ੍ਰੀਸੈੱਟ ਸਿਗਨਲ ਲੋਡ ਕਰੋ",
    bearing_title: "ਬੇਅਰਿੰਗ ਫਾਲਟ ਫ੍ਰੀਕੁਐਂਸੀਜ਼",
    iso_title: "ISO 20816 ਗੰਭੀਰਤਾ ਜਾਂਚ",
    fft_title: "FFT ਐਂਪਲੀਟਿਊਡ ਸਪੈਕਟ੍ਰਮ",
    psd_title: "Welch PSD (unit²/Hz)",
    peaks_title: "ਮੁੱਖ ਸਪੈਕਟ੍ਰਲ ਪੀਕਸ",
    brg_table_title: "ਬੇਅਰਿੰਗ ਫਾਲਟ ਤੇ ਡੈਂਪਿੰਗ ਪਛਾਣ",
    d3_title: "3D ਤੇ 360° ਮਾਡਲ ਕੰਟਰੋਲ",
  }
};
let curLang = "en";
function applyLang() {
  const dict = I18N[curLang];
  $("hdr-title").textContent = dict.hdr_title;
  $("hdr-sub").textContent = dict.hdr_sub;
  $("print-report-btn").textContent = dict.print_btn;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const k = el.getAttribute("data-i18n");
    if (dict[k]) el.textContent = dict[k];
  });
}
$("lang-toggle").addEventListener("click", () => { curLang = curLang === "en" ? "pa" : "en"; applyLang(); updateISO(); });
$("print-report-btn").addEventListener("click", () => window.print());

document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    $("tab-" + btn.dataset.tab).classList.add("active");
  });
});

function drawAxes(ctx, w, h, pad, xLabel, yLabel, xMin, xMax, yMin, yMax) {
  ctx.clearRect(0, 0, w, h);
  ctx.strokeStyle = "#1e293b";
  ctx.lineWidth = 1;
  for (let i = 0; i <= 5; i++) {
    const gy = pad.t + ((h - pad.t - pad.b) * i) / 5;
    ctx.beginPath(); ctx.moveTo(pad.l, gy); ctx.lineTo(w - pad.r, gy); ctx.stroke();
    const gx = pad.l + ((w - pad.l - pad.r) * i) / 5;
    ctx.beginPath(); ctx.moveTo(gx, pad.t); ctx.lineTo(gx, h - pad.b); ctx.stroke();
  }
  ctx.strokeStyle = "#475569";
  ctx.beginPath(); ctx.moveTo(pad.l, pad.t); ctx.lineTo(pad.l, h - pad.b); ctx.lineTo(w - pad.r, h - pad.b); ctx.stroke();
  ctx.fillStyle = "#94a3b8"; ctx.font = "11px ui-monospace, monospace";
  for (let i = 0; i <= 5; i++) {
    const yv = yMax - ((yMax - yMin) * i) / 5, gy = pad.t + ((h - pad.t - pad.b) * i) / 5;
    ctx.fillText(yv.toFixed(2), 4, gy + 4);
    const xv = xMin + ((xMax - xMin) * i) / 5, gx = pad.l + ((w - pad.l - pad.r) * i) / 5;
    ctx.fillText(xv.toFixed(1), gx - 10, h - pad.b + 15);
  }
  ctx.fillStyle = "#cbd5e1"; ctx.font = "12px sans-serif";
  ctx.fillText(xLabel, w / 2 - 35, h - 5);
  ctx.save(); ctx.translate(13, h / 2 + 22); ctx.rotate(-Math.PI / 2); ctx.fillText(yLabel, 0, 0); ctx.restore();
}

function plotLine(ctx, xs, ys, xMin, xMax, yMin, yMax, w, h, pad, color, dashed = false) {
  ctx.save(); ctx.strokeStyle = color; ctx.lineWidth = 2.2;
  if (dashed) ctx.setLineDash([6, 4]);
  ctx.beginPath();
  const pw = w - pad.l - pad.r, ph = h - pad.t - pad.b;
  for (let i = 0; i < xs.length; i++) {
    const px = pad.l + ((xs[i] - xMin) / (xMax - xMin || 1)) * pw;
    const yc = Math.max(yMin, Math.min(yMax, ys[i]));
    const py = h - pad.b - ((yc - yMin) / (yMax - yMin || 1)) * ph;
    if (i === 0) ctx.moveTo(px, py); else ctx.lineTo(px, py);
  }
  ctx.stroke(); ctx.restore();
}

// ---------------- TAB 1: DESIGN A vs B ----------------
function sdofStats(m, k, c, fOp) {
  const wn = Math.sqrt(k / m), fn = wn / (2 * Math.PI), z = c / (2 * Math.sqrt(m * k));
  const q = z === 0 ? Infinity : 1 / (2 * z);
  const peakM = z === 0 ? Infinity : z < 0.7071 ? 1 / (2 * z * Math.sqrt(1 - z * z)) : 1.0;
  const ts = z === 0 ? Infinity : -Math.log(0.02) / (z * wn);
  const rOp = fOp / fn;
  const trOp = Math.sqrt((1 + (2 * z * rOp) ** 2) / ((1 - rOp * rOp) ** 2 + (2 * z * rOp) ** 2));
  return { wn, fn, z, q, peakM, ts, trOp };
}
function sdofCurveVal(m, k, c, fHz, mode) {
  const wn = Math.sqrt(k / m), z = c / (2 * Math.sqrt(m * k)), r = (2 * Math.PI * fHz) / wn;
  const M = 1 / Math.sqrt((1 - r * r) ** 2 + (2 * z * r) ** 2);
  if (mode === "mag") return M;
  if (mode === "bode") return 20 * Math.log10(Math.max(M, 1e-6));
  if (mode === "trans") return Math.sqrt((1 + (2 * z * r) ** 2) / ((1 - r * r) ** 2 + (2 * z * r) ** 2));
  return r * r * M;
}
function sdofTime(m, k, c, t, trMode) {
  const wn = Math.sqrt(k / m), z = c / (2 * Math.sqrt(m * k));
  if (z < 1 - 1e-6) {
    const wd = wn * Math.sqrt(1 - z * z);
    if (trMode === "free") return Math.exp(-z * wn * t) * (0.02 * Math.cos(wd * t) + ((z * wn * 0.02) / wd) * Math.sin(wd * t));
    if (trMode === "step") { const xst = 10 / k; return xst + Math.exp(-z * wn * t) * (-xst * Math.cos(wd * t) + ((-z * wn * xst) / wd) * Math.sin(wd * t)); }
    return Math.exp(-z * wn * t) * (Math.sin(wd * t) / (m * wd));
  }
  const a = wn * (z - Math.sqrt(Math.max(0, z * z - 1)));
  if (trMode === "step") return (10 / k) * (1 - Math.exp(-a * t));
  if (trMode === "free") return 0.02 * Math.exp(-a * t);
  return (t / m) * Math.exp(-wn * t);
}

function updateSDOF() {
  const mA = parseFloat($("sdof-m").value), kA = parseFloat($("sdof-k").value), cA = parseFloat($("sdof-c").value);
  const mB = parseFloat($("sdof-mb").value), kB = parseFloat($("sdof-kb").value), cB = parseFloat($("sdof-cb").value);
  const fOp = parseFloat($("sdof-fop").value), mode = $("sdof-mode").value, trMode = $("sdof-transient").value;

  $("sdof-m-val").textContent = mA.toFixed(2); $("sdof-k-val").textContent = kA.toFixed(0); $("sdof-c-val").textContent = cA.toFixed(1);
  $("sdof-mb-val").textContent = mB.toFixed(2); $("sdof-kb-val").textContent = kB.toFixed(0); $("sdof-cb-val").textContent = cB.toFixed(1);
  $("sdof-fop-val").textContent = fOp.toFixed(1);

  const sA = sdofStats(mA, kA, cA, fOp), sB = sdofStats(mB, kB, cB, fOp);
  const fmt = (v, u = "") => isFinite(v) ? v.toFixed(3) + u : "∞";
  const pct = (a, b) => (isFinite(a) && isFinite(b) && a !== 0) ? (((b - a) / a) * 100).toFixed(1) + "%" : "-";
  $("ab-table").innerHTML = `<tr><th>Metric</th><th>Design A (Blue)</th><th>Design B (Orange)</th><th>Delta</th></tr>` +
    [
      ["fn (Hz)", fmt(sA.fn), fmt(sB.fn), pct(sA.fn, sB.fn)],
      ["Damping ζ", fmt(sA.z), fmt(sB.z), pct(sA.z, sB.z)],
      ["Q-Factor", fmt(sA.q), fmt(sB.q), pct(sA.q, sB.q)],
      ["Peak Mag", fmt(sA.peakM), fmt(sB.peakM), pct(sA.peakM, sB.peakM)],
      ["Settling 2% (s)", fmt(sA.ts), fmt(sB.ts), pct(sA.ts, sB.ts)],
      [`T @ ${fOp.toFixed(1)} Hz`, fmt(sA.trOp), fmt(sB.trOp), pct(sA.trOp, sB.trOp)],
    ].map((r) => `<tr><td>${r[0]}</td><td>${r[1]}</td><td>${r[2]}</td><td>${r[3]}</td></tr>`).join("");

  const fMax = Math.max(6, sA.fn * 2.4, sB.fn * 2.4, fOp * 1.4);
  const freqs = [], yA = [], yB = [];
  for (let i = 0; i <= 300; i++) {
    const f = 0.05 + (fMax * i) / 300;
    freqs.push(f); yA.push(sdofCurveVal(mA, kA, cA, f, mode)); yB.push(sdofCurveVal(mB, kB, cB, f, mode));
  }
  const allY = yA.concat(yB);
  const yMin = mode === "bode" ? Math.max(-40, Math.min(...allY)) : 0;
  const yMax = mode === "bode" ? Math.max(...allY) + 3 : Math.min(20, Math.max(...allY) * 1.1);
  const pad = { l: 52, r: 14, t: 14, b: 32 };
  const c1 = $("sdof-frf-canvas"), ctx1 = c1.getContext("2d");
  drawAxes(ctx1, c1.width, c1.height, pad, "Frequency (Hz)", mode === "bode" ? "Mag (dB)" : "Ratio", 0, fMax, yMin, yMax);
  plotLine(ctx1, freqs, yA, 0, fMax, yMin, yMax, c1.width, c1.height, pad, "#38bdf8", false);
  plotLine(ctx1, freqs, yB, 0, fMax, yMin, yMax, c1.width, c1.height, pad, "#f97316", true);

  const tMax = 4.0, ts = [], xA = [], xB = [];
  for (let i = 0; i <= 360; i++) {
    const t = (tMax * i) / 360; ts.push(t);
    xA.push(sdofTime(mA, kA, cA, t, trMode) * 1000); xB.push(sdofTime(mB, kB, cB, t, trMode) * 1000);
  }
  const absMax = Math.max(1e-3, Math.max(...xA.map(Math.abs), ...xB.map(Math.abs)) * 1.15);
  const c2 = $("sdof-time-canvas"), ctx2 = c2.getContext("2d");
  drawAxes(ctx2, c2.width, c2.height, pad, "Time (s)", "Disp (mm)", 0, tMax, -absMax, absMax);
  plotLine(ctx2, ts, xA, 0, tMax, -absMax, absMax, c2.width, c2.height, pad, "#38bdf8", false);
  plotLine(ctx2, ts, xB, 0, tMax, -absMax, absMax, c2.width, c2.height, pad, "#f97316", true);
}
["sdof-m", "sdof-k", "sdof-c", "sdof-mb", "sdof-kb", "sdof-cb", "sdof-fop", "sdof-mode", "sdof-transient"].forEach((id) => $(id).addEventListener("input", updateSDOF));

// ---------------- TAB 2: TMD & ISOLATOR ----------------
function tmdMag(m1, k1, c1, m2, k2, c2, w) {
  const a11r = k1 + k2 - w * w * m1, a11i = w * (c1 + c2), a12r = -k2, a12i = -w * c2, a22r = k2 - w * w * m2, a22i = w * c2;
  const dr = (a11r * a22r - a11i * a22i) - (a12r * a12r - a12i * a12i), di = (a11r * a22i + a11i * a22r) - 2 * a12r * a12i;
  const d2 = dr * dr + di * di || 1e-18;
  return Math.hypot((k1 * (a22r * dr + a22i * di)) / d2, (k1 * (a22i * dr - a22r * di)) / d2);
}
function updateTMD() {
  const m1 = parseFloat($("tmd-m1").value), k1 = parseFloat($("tmd-k1").value), mu = parseFloat($("tmd-mu").value), z2 = parseFloat($("tmd-z2").value);
  const isoF = parseFloat($("iso-f").value), isoT = parseFloat($("iso-t").value);
  $("tmd-m1-val").textContent = m1.toFixed(1); $("tmd-k1-val").textContent = k1.toFixed(0);
  $("tmd-mu-val").textContent = mu.toFixed(2); $("tmd-z2-val").textContent = z2.toFixed(3);
  $("iso-f-val").textContent = isoF.toFixed(0); $("iso-t-val").textContent = isoT.toFixed(2);
  const w1 = Math.sqrt(k1 / m1), fn1 = w1 / (2 * Math.PI), m2 = mu * m1, w2 = w1 / (1 + mu), k2 = m2 * w2 * w2;
  const zOpt = Math.sqrt((3 * mu) / (8 * (1 + mu))), c2 = 2 * z2 * Math.sqrt(m2 * k2), c2Opt = 2 * zOpt * Math.sqrt(m2 * k2), c1 = 2 * 0.02 * Math.sqrt(m1 * k1);
  const zIso = 0.05, t2 = isoT * isoT, qb = -(2 * t2 + 4 * zIso * zIso * (1 - t2)), rIso = Math.sqrt((-qb + Math.sqrt(qb * qb - 4 * t2 * (t2 - 1))) / (2 * t2));
  const fnIso = isoF / rIso, kIso = m1 * (2 * Math.PI * fnIso) ** 2;
  $("tmd-metrics").innerHTML = [
    ["Primary fn1", fn1.toFixed(2) + " Hz"], ["Optimal ζ2", zOpt.toFixed(3)], ["Absorber k2", k2.toFixed(1) + " N/m"],
    ["Isolator fn", fnIso.toFixed(2) + " Hz"], ["Isolator k", kIso.toFixed(0) + " N/m"], ["Isolation", ((1 - isoT) * 100).toFixed(0) + "%"],
  ].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  const rArr = [], yNo = [], yCur = [], yOpt = [];
  for (let i = 0; i <= 300; i++) {
    const r = 0.4 + (1.2 * i) / 300, w = r * w1; rArr.push(r);
    yNo.push(1 / Math.sqrt((1 - r * r) ** 2 + (2 * 0.02 * r) ** 2));
    yCur.push(tmdMag(m1, k1, c1, m2, k2, c2, w)); yOpt.push(tmdMag(m1, k1, c1, m2, k2, c2Opt, w));
  }
  const yMax = Math.min(28, Math.max(...yCur, ...yOpt) * 1.15), pad = { l: 52, r: 14, t: 14, b: 32 };
  const cv = $("tmd-canvas"), ctx = cv.getContext("2d");
  drawAxes(ctx, cv.width, cv.height, pad, "Ratio r = ω/ω1", "Magnification", 0.4, 1.6, 0, yMax);
  plotLine(ctx, rArr, yNo, 0.4, 1.6, 0, yMax, cv.width, cv.height, pad, "#ef4444", true);
  plotLine(ctx, rArr, yOpt, 0.4, 1.6, 0, yMax, cv.width, cv.height, pad, "#22c55e", true);
  plotLine(ctx, rArr, yCur, 0.4, 1.6, 0, yMax, cv.width, cv.height, pad, "#38bdf8", false);
}
$("tmd-opt-btn").addEventListener("click", () => { $("tmd-z2").value = Math.sqrt((3 * parseFloat($("tmd-mu").value)) / (8 * (1 + parseFloat($("tmd-mu").value)))).toFixed(3); updateTMD(); });
["tmd-m1", "tmd-k1", "tmd-mu", "tmd-z2", "iso-f", "iso-t"].forEach((id) => $(id).addEventListener("input", updateTMD));

// ---------------- TAB 3: ROTOR, BALANCING & BEAM ----------------
function updateBalancing() {
  const cFrom = (amp, deg) => [amp * Math.cos((deg * Math.PI) / 180), amp * Math.sin((deg * Math.PI) / 180)];
  const v0 = cFrom(parseFloat($("bal-v0a").value) || 0, parseFloat($("bal-v0d").value) || 0);
  const vt = cFrom(parseFloat($("bal-vta").value) || 0, parseFloat($("bal-vtd").value) || 0);
  const mt = cFrom(parseFloat($("bal-mtm").value) || 1, parseFloat($("bal-mtd").value) || 0);
  const dvr = vt[0] - v0[0], dvi = vt[1] - v0[1];
  const mt2 = mt[0] * mt[0] + mt[1] * mt[1] || 1e-12;
  const ur = (dvr * mt[0] + dvi * mt[1]) / mt2, ui = (dvi * mt[0] - dvr * mt[1]) / mt2;
  const u2 = ur * ur + ui * ui || 1e-12;
  const mcr = -(v0[0] * ur + v0[1] * ui) / u2, mci = -(v0[1] * ur - v0[0] * ui) / u2;
  const mcMass = Math.hypot(mcr, mci), mcDeg = ((Math.atan2(mci, mcr) * 180) / Math.PI + 360) % 360;
  $("bal-metrics").innerHTML = [
    ["Correction Mass", mcMass.toFixed(2) + " g"],
    ["Angle", mcDeg.toFixed(1) + "°"],
    ["Influence |u|", Math.hypot(ur, ui).toFixed(3)],
  ].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
}
["bal-v0a", "bal-v0d", "bal-vta", "bal-vtd", "bal-mtm", "bal-mtd"].forEach((id) => $(id).addEventListener("input", updateBalancing));

let animPhase = 0;
function drawRotorAndBeam() {
  animPhase += 0.06;
  const fSpin = parseFloat($("rot-f").value), kyRatio = parseFloat($("rot-ky").value), zeta = parseFloat($("rot-z").value), bc = $("beam-bc").value;
  $("rot-f-val").textContent = fSpin.toFixed(1); $("rot-ky-val").textContent = kyRatio.toFixed(2); $("rot-z-val").textContent = zeta.toFixed(2);
  const m = 1.0, kx = (2 * Math.PI * 15.0) ** 2, ky = kx * kyRatio, cx = 2 * zeta * Math.sqrt(m * kx), cy = 2 * zeta * Math.sqrt(m * ky);
  const w = 2 * Math.PI * fSpin, fMag = 0.002 * w * w;
  const dxR = kx - m * w * w, dxI = w * cx, dyR = ky - m * w * w, dyI = w * cy;
  const Xr = (fMag * dxR) / (dxR * dxR + dxI * dxI), Xi = (-fMag * dxI) / (dxR * dxR + dxI * dxI);
  const Yr = (-fMag * dyI) / (dyR * dyR + dyI * dyI), Yi = (-fMag * dyR) / (dyR * dyR + dyI * dyI);
  const whirl = (Xi * Yr - Xr * Yi) >= 0 ? "Forward" : "Backward";
  $("rot-metrics").innerHTML = [
    ["Critical fx", (Math.sqrt(kx / m) / (2 * Math.PI)).toFixed(1) + " Hz"],
    ["Critical fy", (Math.sqrt(ky / m) / (2 * Math.PI)).toFixed(1) + " Hz"],
    ["|X| Amp", (Math.hypot(Xr, Xi) * 1000).toFixed(2) + " mm"],
    ["|Y| Amp", (Math.hypot(Yr, Yi) * 1000).toFixed(2) + " mm"],
    ["Whirl", whirl],
  ].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");

  const rc = $("rot-canvas"), rctx = rc.getContext("2d"), cx0 = rc.width / 2, cy0 = rc.height / 2;
  rctx.clearRect(0, 0, rc.width, rc.height);
  rctx.strokeStyle = "#1e293b"; rctx.beginPath(); rctx.moveTo(0, cy0); rctx.lineTo(rc.width, cy0); rctx.moveTo(cx0, 0); rctx.lineTo(cx0, rc.height); rctx.stroke();
  const pts = []; let maxR = 1e-6;
  for (let i = 0; i <= 100; i++) {
    const th = (2 * Math.PI * i) / 100, x = Xr * Math.cos(th) - Xi * Math.sin(th), y = Yr * Math.cos(th) - Yi * Math.sin(th);
    maxR = Math.max(maxR, Math.abs(x), Math.abs(y)); pts.push([x, y]);
  }
  const scale = 105 / maxR;
  rctx.strokeStyle = whirl === "Forward" ? "#38bdf8" : "#f97316"; rctx.lineWidth = 2.2; rctx.beginPath();
  pts.forEach(([x, y], i) => { const px = cx0 + x * scale, py = cy0 - y * scale; if (i === 0) rctx.moveTo(px, py); else rctx.lineTo(px, py); });
  rctx.stroke();
  rctx.fillStyle = "#22c55e";
  rctx.beginPath(); rctx.arc(cx0 + (Xr * Math.cos(animPhase) - Xi * Math.sin(animPhase)) * scale, cy0 - (Yr * Math.cos(animPhase) - Yi * Math.sin(animPhase)) * scale, 5.5, 0, 2 * Math.PI); rctx.fill();

  const bcv = $("beam-canvas"), bctx = bcv.getContext("2d"), padL = 20, bw = bcv.width - 40, by0 = bcv.height / 2;
  bctx.clearRect(0, 0, bcv.width, bcv.height);
  bctx.strokeStyle = "#334155"; bctx.beginPath(); bctx.moveTo(padL, by0); bctx.lineTo(bcv.width - padL, by0); bctx.stroke();
  const cols = ["#38bdf8", "#f97316", "#a855f7"], cantBL = [1.8751, 4.6941, 7.8548], fixBL = [4.7300, 7.8532, 10.9956];
  for (let mIdx = 0; mIdx < 3; mIdx++) {
    const vals = [];
    for (let i = 0; i <= 70; i++) {
      const xi = i / 70;
      if (bc === "simply_supported") vals.push(Math.sin((mIdx + 1) * Math.PI * xi));
      else {
        const bl = bc === "cantilever" ? cantBL[mIdx] : fixBL[mIdx];
        const sig = bc === "cantilever" ? (Math.cosh(bl) + Math.cos(bl)) / (Math.sinh(bl) + Math.sin(bl)) : (Math.cosh(bl) - Math.cos(bl)) / (Math.sinh(bl) - Math.sin(bl));
        vals.push(Math.cosh(bl * xi) - Math.cos(bl * xi) - sig * (Math.sinh(bl * xi) - Math.sin(bl * xi)));
      }
    }
    const vmax = Math.max(...vals.map(Math.abs)) || 1, osc = Math.cos(animPhase * (mIdx + 1) * 0.65);
    bctx.strokeStyle = cols[mIdx]; bctx.lineWidth = 2; bctx.beginPath();
    vals.forEach((v, i) => { const px = padL + (bw * i) / 70, py = by0 - (v / vmax) * 65 * osc; if (i === 0) bctx.moveTo(px, py); else bctx.lineTo(px, py); });
    bctx.stroke();
  }
  requestAnimationFrame(drawRotorAndBeam);
}

// ---------------- TAB 4: FAST RADIX-2 FFT, WELCH PSD, PARAMETER ID, BEARING & ISO 20816 ----------------
function fftRadix2(re, im) {
  const N = re.length;
  for (let i = 1, j = 0; i < N; i++) {
    let bit = N >> 1;
    for (; j & bit; bit >>= 1) j ^= bit;
    j ^= bit;
    if (i < j) { [re[i], re[j]] = [re[j], re[i]]; [im[i], im[j]] = [im[j], im[i]]; }
  }
  for (let len = 2; len <= N; len <<= 1) {
    const ang = (-2 * Math.PI) / len, wlenR = Math.cos(ang), wlenI = Math.sin(ang);
    for (let i = 0; i < N; i += len) {
      let wR = 1, wI = 0;
      for (let j = 0; j < len / 2; j++) {
        const uR = re[i + j], uI = im[i + j];
        const vR = re[i + j + len / 2] * wR - im[i + j + len / 2] * wI;
        const vI = re[i + j + len / 2] * wI + im[i + j + len / 2] * wR;
        re[i + j] = uR + vR; im[i + j] = uI + vI;
        re[i + j + len / 2] = uR - vR; im[i + j + len / 2] = uI - vI;
        const nxtR = wR * wlenR - wI * wlenI;
        wI = wR * wlenI + wI * wlenR; wR = nxtR;
      }
    }
  }
}

function computeFFTPsd(x, fs) {
  let N = 1; while (N * 2 <= x.length && N < 4096) N *= 2;
  const mean = x.slice(0, N).reduce((a, b) => a + b, 0) / N;
  const re = new Float64Array(N), im = new Float64Array(N);
  let wSum = 0;
  for (let i = 0; i < N; i++) {
    const w = 0.5 * (1 - Math.cos((2 * Math.PI * i) / (N - 1)));
    re[i] = (x[i] - mean) * w; wSum += w;
  }
  fftRadix2(re, im);
  const half = N / 2, freqs = [], amps = [];
  for (let k = 0; k <= half; k++) {
    let mag = Math.hypot(re[k], im[k]) / wSum;
    if (k > 0 && k < half) mag *= 2;
    freqs.push((k * fs) / N); amps.push(mag);
  }
  // Welch PSD
  const segLen = Math.min(256, N), hop = Math.max(1, Math.floor(segLen / 2)), pHalf = segLen / 2;
  const psd = new Float64Array(pHalf + 1), psdFreqs = [];
  let w2Sum = 0; const win = new Float64Array(segLen);
  for (let i = 0; i < segLen; i++) { win[i] = 0.5 * (1 - Math.cos((2 * Math.PI * i) / (segLen - 1))); w2Sum += win[i] * win[i]; }
  let count = 0;
  for (let s = 0; s + segLen <= x.length; s += hop) {
    const sRe = new Float64Array(segLen), sIm = new Float64Array(segLen);
    let sm = 0; for (let i = 0; i < segLen; i++) sm += x[s + i]; sm /= segLen;
    for (let i = 0; i < segLen; i++) sRe[i] = (x[s + i] - sm) * win[i];
    fftRadix2(sRe, sIm);
    for (let k = 0; k <= pHalf; k++) {
      let val = (sRe[k] * sRe[k] + sIm[k] * sIm[k]) / (fs * w2Sum);
      if (k > 0 && k < pHalf) val *= 2;
      psd[k] += val;
    }
    count++;
  }
  for (let k = 0; k <= pHalf; k++) { psdFreqs.push((k * fs) / segLen); if (count > 0) psd[k] /= count; }
  return { freqs, amps, psdFreqs, psd: Array.from(psd) };
}

function extractDecayID(t, x) {
  if (t.length < 10) return null;
  const nLen = x.length;
  const mean = x.reduce((a, b) => a + b, 0) / nLen;
  const xc = x.map((v) => v - mean);
  const dt = (t[nLen - 1] - t[0]) / (nLen - 1);
  const fs = 1 / dt;

  // 1. Estimate dominant frequency via Hann-windowed Radix-2 FFT
  let nFft = 1;
  while (nFft < nLen && nFft < 4096) nFft *= 2;
  const re = new Float64Array(nFft), im = new Float64Array(nFft);
  const copyLen = Math.min(nLen, nFft);
  for (let i = 0; i < copyLen; i++) {
    const w = 0.5 * (1 - Math.cos((2 * Math.PI * i) / Math.max(1, copyLen - 1)));
    re[i] = xc[i] * w;
  }
  fftRadix2(re, im);
  let bestBin = 1, bestMag = -1;
  for (let k = 1; k < nFft / 2; k++) {
    const mag = re[k] * re[k] + im[k] * im[k];
    if (mag > bestMag) { bestMag = mag; bestBin = k; }
  }
  const fDom = bestMag > 0 ? (bestBin * fs) / nFft : 1.0;
  const spc = Math.max(3, fs / Math.max(fDom, 1e-6));

  // 2. Light zero-phase smoothing (~8% of one cycle) to reject crest noise ripples
  let winLen = Math.round(0.08 * spc);
  if (winLen % 2 === 0) winLen += 1;
  winLen = Math.min(Math.max(1, winLen), Math.max(1, Math.floor(0.18 * spc)));
  let xs = xc;
  if (winLen >= 3) {
    const pad = Math.floor(winLen / 2);
    const smoothPass = (arr) => {
      const out = new Array(arr.length);
      for (let i = 0; i < arr.length; i++) {
        let sum = 0;
        for (let k = -pad; k <= pad; k++) {
          let idx = i + k;
          if (idx < 0) idx = -idx;
          if (idx >= arr.length) idx = 2 * arr.length - 2 - idx;
          sum += arr[Math.max(0, Math.min(arr.length - 1, idx))];
        }
        out[i] = sum / winLen;
      }
      return out;
    };
    xs = smoothPass(smoothPass(xc));
  }

  // 3. Distance-suppressed positive peak picking
  const minDist = Math.max(1, Math.round(0.65 * spc));
  const maxXs = Math.max(...xs);
  if (maxXs <= 0) return null;
  const cands = [];
  for (let i = 1; i < xs.length - 1; i++) {
    if (xs[i] > xs[i - 1] && xs[i] >= xs[i + 1] && xs[i] > 0.02 * maxXs) cands.push(i);
  }
  cands.sort((a, b) => xs[b] - xs[a]);
  const accepted = [];
  for (const idx of cands) {
    if (accepted.every((p) => Math.abs(idx - p) >= minDist)) accepted.push(idx);
  }
  accepted.sort((a, b) => a - b);
  if (accepted.length < 3) return null;

  const p0 = xs[accepted[0]];
  const valid = accepted.filter((idx) => xs[idx] > 0.05 * p0);
  if (valid.length < 3) return null;

  const pT = valid.map((idx) => t[idx]);
  const pA = valid.map((idx) => xs[idx]);
  const dts = [];
  for (let i = 1; i < pT.length; i++) dts.push(pT[i] - pT[i - 1]);
  dts.sort((a, b) => a - b);
  const td = dts[Math.floor(dts.length / 2)];
  const fd = 1 / td;

  let sx = 0, sy = 0, sxx = 0, sxy = 0;
  for (let i = 0; i < pA.length; i++) {
    const cy = Math.round((pT[i] - pT[0]) / td);
    const y = Math.log(pA[i]);
    sx += cy; sy += y; sxx += cy * cy; sxy += cy * y;
  }
  const slope = (pA.length * sxy - sx * sy) / (pA.length * sxx - sx * sx || 1);
  const delta = Math.max(0, -slope);
  const zeta = delta / Math.sqrt(4 * Math.PI * Math.PI + delta * delta);
  const fn = fd / Math.sqrt(Math.max(1e-6, 1 - zeta * zeta));
  return { fn, zeta, q: zeta > 0 ? 1 / (2 * zeta) : Infinity };
}

let uploadedSignal = null;
let latestPeaks = [];

function updateBearings() {
  const rpm = parseFloat($("brg-rpm").value) || 1800;
  const nb = parseFloat($("brg-nb").value) || 9;
  const d = parseFloat($("brg-d").value) || 12;
  const D = parseFloat($("brg-D").value) || 52;
  const ang = parseFloat($("brg-ang").value) || 0;
  const fr = rpm / 60, g = (d / D) * Math.cos((ang * Math.PI) / 180);
  const ftf = 0.5 * fr * (1 - g), bpfo = 0.5 * nb * fr * (1 - g), bpfi = 0.5 * nb * fr * (1 + g), bsf = (D / (2 * d)) * fr * (1 - g * g);
  const rows = [["FTF (Cage)", ftf], ["BPFO (Outer)", bpfo], ["BPFI (Inner)", bpfi], ["BSF (Ball)", bsf]];
  const matchTag = (hz) => latestPeaks.some((p) => Math.abs(p.f - hz) <= Math.max(1.5, 0.03 * hz)) ? "MATCH" : "-";
  $("bearing-table").innerHTML = `<tr><th>Fault</th><th>1× (Hz)</th><th>2× (Hz)</th><th>CSV Peak</th></tr>` +
    rows.map(([name, f]) => `<tr><td>${name}</td><td>${f.toFixed(2)}</td><td>${(2 * f).toFixed(2)}</td><td>${matchTag(f)}</td></tr>`).join("");
}

function updateISO() {
  const v = parseFloat($("iso-vrms").value) || 0;
  const cls = $("iso-cls").value;
  const th = {
    class_1: [0.71, 1.8, 4.5],
    class_2: [1.12, 2.8, 7.1],
    class_3: [1.8, 4.5, 11.2],
    class_4: [2.8, 7.1, 18.0],
    group1_rigid: [2.3, 4.5, 7.1],
    group1_flexible: [3.5, 7.1, 11.0],
    group2_rigid: [1.4, 2.8, 4.5],
    group2_flexible: [2.3, 4.5, 7.1],
  }[cls];
  const stdTag = cls.startsWith("class_") ? "Legacy ISO 10816-1" : "ISO 20816-3";
  let zone = "D", msg = curLang === "pa" ? "ਖ਼ਤਰਨਾਕ (D)" : "Unacceptable (Zone D)";
  if (v <= th[0]) { zone = "A"; msg = curLang === "pa" ? "ਵਧੀਆ (Zone A)" : "Good (Zone A)"; }
  else if (v <= th[1]) { zone = "B"; msg = curLang === "pa" ? "ਸੰਤੋਸ਼ਜਨਕ (Zone B)" : "Satisfactory (Zone B)"; }
  else if (v <= th[2]) { zone = "C"; msg = curLang === "pa" ? "ਅਸੰਤੋਸ਼ਜਨਕ (Zone C)" : "Unsatisfactory (Zone C)"; }
  $("iso-badge").innerHTML = `<span class="zone-pill zone-${zone}">${stdTag}: ${msg} — ${v.toFixed(2)} mm/s</span>`;
}

function updateSignal() {
  let t = [], x = [], fs = 1024;
  if (uploadedSignal) { ({ t, x, fs } = uploadedSignal); }
  else {
    const preset = $("sig-preset").value;
    const N = 1024;
    const bpfoDefault = 0.5 * 9 * (1800 / 60) * (1 - 12 / 52);
    for (let i = 0; i < N; i++) {
      const ti = i / fs; t.push(ti);
      if (preset === "decay") {
        const wn = 2 * Math.PI * 12, z = 0.04, wd = wn * Math.sqrt(1 - z * z);
        x.push(2.0 * Math.exp(-z * wn * ti) * Math.cos(wd * ti));
      } else if (preset === "bearing") {
        x.push(0.4 * Math.sin(2 * Math.PI * 30 * ti) + 1.1 * Math.sin(2 * Math.PI * bpfoDefault * ti) + 0.5 * Math.sin(2 * Math.PI * 2 * bpfoDefault * ti));
      } else {
        let v = Math.sin(2 * Math.PI * 30 * ti) + 0.45 * Math.sin(2 * Math.PI * 90 * ti);
        if (ti >= 0.35) v += 1.2 * Math.exp(-18 * (ti - 0.35)) * Math.sin(2 * Math.PI * 180 * (ti - 0.35));
        x.push(v);
      }
    }
  }
  const N = x.length, mean = x.reduce((a, b) => a + b, 0) / N, rms = Math.sqrt(x.reduce((a, b) => a + b * b, 0) / N);
  const peak = Math.max(...x.map(Math.abs)), std = Math.sqrt(x.reduce((a, b) => a + (b - mean) ** 2, 0) / N) || 1e-12;
  const kurt = x.reduce((a, b) => a + ((b - mean) / std) ** 4, 0) / N;
  const { freqs, amps, psdFreqs, psd } = computeFFTPsd(x, fs);

  // Top peaks
  const cands = [];
  for (let i = 1; i < amps.length - 1; i++) {
    if (amps[i] >= amps[i - 1] && amps[i] > amps[i + 1] && freqs[i] > 0.5) cands.push({ f: freqs[i], a: amps[i] });
  }
  cands.sort((a, b) => b.a - a.a);
  latestPeaks = [];
  for (const c of cands) {
    if (latestPeaks.every((p) => Math.abs(p.f - c.f) >= 2.0)) { latestPeaks.push(c); if (latestPeaks.length >= 5) break; }
  }
  const fFund = latestPeaks.length ? latestPeaks[0].f : 1;
  $("peaks-table").innerHTML = `<tr><th>#</th><th>Freq (Hz)</th><th>FFT Amp</th><th>Ratio</th></tr>` +
    latestPeaks.map((p, idx) => `<tr><td>${idx + 1}</td><td>${p.f.toFixed(2)}</td><td>${p.a.toFixed(4)}</td><td>${(p.f / fFund).toFixed(2)}×</td></tr>`).join("");

  const decayID = extractDecayID(t, x);
  $("sig-metrics").innerHTML = [
    ["RMS", rms.toFixed(3)],
    ["Peak", peak.toFixed(3)],
    ["Crest", (rms ? peak / rms : 0).toFixed(2)],
    ["Kurtosis", kurt.toFixed(2)],
    ["Top Peak", latestPeaks.length ? latestPeaks[0].f.toFixed(1) + " Hz" : "-"],
    ["Decay ID fn / ζ", decayID ? `${decayID.fn.toFixed(1)} Hz / ${decayID.zeta.toFixed(3)}` : "Steady Signal"],
  ].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");

  const pad = { l: 50, r: 12, t: 12, b: 30 }, limT = Math.max(0.1, peak * 1.15);
  const cT = $("sig-time-canvas"), ctxT = cT.getContext("2d");
  drawAxes(ctxT, cT.width, cT.height, pad, "Time (s)", "Amp", t[0], t[t.length - 1], -limT, limT);
  plotLine(ctxT, t, x, t[0], t[t.length - 1], -limT, limT, cT.width, cT.height, pad, "#38bdf8", false);

  const fLim = Math.min(fs / 2, 350);
  const subF = [], subA = [];
  for (let i = 0; i < freqs.length; i++) if (freqs[i] <= fLim) { subF.push(freqs[i]); subA.push(amps[i]); }
  const cF = $("sig-fft-canvas"), ctxF = cF.getContext("2d");
  drawAxes(ctxF, cF.width, cF.height, pad, "Freq (Hz)", "FFT", 0, fLim, 0, Math.max(0.05, Math.max(...subA) * 1.15));
  plotLine(ctxF, subF, subA, 0, fLim, 0, Math.max(0.05, Math.max(...subA) * 1.15), cF.width, cF.height, pad, "#a855f7", false);

  const subPF = [], subPA = [];
  for (let i = 0; i < psdFreqs.length; i++) if (psdFreqs[i] <= fLim) { subPF.push(psdFreqs[i]); subPA.push(psd[i]); }
  const cP = $("sig-psd-canvas"), ctxP = cP.getContext("2d");
  drawAxes(ctxP, cP.width, cP.height, pad, "Freq (Hz)", "PSD", 0, fLim, 0, Math.max(1e-4, Math.max(...subPA) * 1.15));
  plotLine(ctxP, subPF, subPA, 0, fLim, 0, Math.max(1e-4, Math.max(...subPA) * 1.15), cP.width, cP.height, pad, "#22c55e", false);

  updateBearings();
}

$("sig-file").addEventListener("change", (ev) => {
  const file = ev.target.files[0]; if (!file) return;
  const reader = new FileReader();
  reader.onload = () => {
    const t = [], x = [];
    for (const line of reader.result.trim().split(/\r?\n/)) {
      const p = line.split(/[,\t;]+/); if (p.length < 2) continue;
      const tv = parseFloat(p[0]), xv = parseFloat(p[1]);
      if (isFinite(tv) && isFinite(xv)) { t.push(tv); x.push(xv); }
    }
    if (t.length >= 16) {
      const dt = (t[t.length - 1] - t[0]) / (t.length - 1);
      uploadedSignal = { t, x, fs: 1 / dt };
      updateSignal();
    }
  };
  reader.readAsText(file);
});
$("sig-reset-btn").addEventListener("click", () => { uploadedSignal = null; $("sig-file").value = ""; updateSignal(); });
["brg-rpm", "brg-nb", "brg-d", "brg-D", "brg-ang"].forEach((id) => $(id).addEventListener("input", updateBearings));
["iso-vrms", "iso-cls"].forEach((id) => $(id).addEventListener("input", updateISO));

// ---------------- TAB 5: 3D & 360° EXPLORER ----------------
let d3Spin = true, d3Phase = 0, d3Drag = false, d3LastX = 0, d3LastY = 0;
function project3D(x, y, z, azDeg, elDeg, cx, cy, scale) {
  const az = (azDeg * Math.PI) / 180, el = (elDeg * Math.PI) / 180;
  const xr = x * Math.cos(az) - y * Math.sin(az), yr = x * Math.sin(az) + y * Math.cos(az);
  const y2 = yr * Math.cos(el) + z * Math.sin(el), z2 = -yr * Math.sin(el) + z * Math.cos(el);
  const persp = 4.2 / (4.2 - y2 * 0.45);
  return { sx: cx + xr * scale * persp, sy: cy - z2 * scale * persp, depth: y2 };
}
function heatColor(t) {
  const u = Math.max(0, Math.min(1, t));
  return `rgb(${Math.round(255 * Math.min(1, Math.max(0, 1.8 * u - 0.35)))},${Math.round(255 * Math.sin(Math.PI * u) * 0.85)},${Math.round(255 * Math.min(1, Math.max(0, 1.3 - 1.6 * u)))})`;
}
function draw3DBox(ctx, az, el, cx, cy, scale, labels) {
  const p = [[-1, -1, -1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]].map(([x, y, z]) => project3D(x, y, z, az, el, cx, cy, scale));
  ctx.strokeStyle = "#334155"; ctx.lineWidth = 1.2;
  [[0, 1], [0, 2], [0, 3]].forEach(([a, b]) => { ctx.beginPath(); ctx.moveTo(p[a].sx, p[a].sy); ctx.lineTo(p[b].sx, p[b].sy); ctx.stroke(); });
  ctx.fillStyle = "#94a3b8"; ctx.font = "12px sans-serif";
  ctx.fillText(labels[0], p[1].sx + 6, p[1].sy + 4); ctx.fillText(labels[1], p[2].sx + 6, p[2].sy + 4); ctx.fillText(labels[2], p[3].sx - 18, p[3].sy - 8);
}
function draw3DExplorer() {
  const cv = $("d3-canvas"), ctx = cv.getContext("2d");
  const model = $("d3-model").value, mMode = parseInt($("d3-m").value, 10), nMode = parseInt($("d3-n").value, 10), zeta = parseFloat($("d3-z").value);
  let az = parseFloat($("d3-az").value); const el = parseFloat($("d3-el").value);
  if (d3Spin) { az = (az + 0.65) % 360; $("d3-az").value = az.toFixed(0); d3Phase += 0.065; }
  $("d3-mn-val").textContent = `(${mMode}, ${nMode})`; $("d3-z-val").textContent = zeta.toFixed(2);
  $("d3-az-val").textContent = Math.round(az) + "°"; $("d3-el-val").textContent = Math.round(el) + "°";
  ctx.clearRect(0, 0, cv.width, cv.height);
  const cx = cv.width / 2, cy = cv.height / 2 + 10, scale = 150;
  if (model === "plate" || model === "mag") {
    const N = 20, quads = [], osc = model === "plate" ? Math.cos(d3Phase) : 1.0, grid = [];
    for (let i = 0; i <= N; i++) {
      grid[i] = [];
      for (let j = 0; j <= N; j++) {
        const u = i / N, v = j / N, x = -1 + 2 * u, y = -1 + 2 * v;
        let zVal = 0, cNorm = 0.5;
        if (model === "plate") { const w = Math.sin(mMode * Math.PI * u) * Math.sin(nMode * Math.PI * v) * osc; zVal = 0.85 * w; cNorm = 0.5 + 0.5 * w; }
        else { const r = 0.1 + 2.4 * u, zt = 0.05 + 0.55 * v, M = Math.min(8.0, 1 / Math.sqrt((1 - r * r) ** 2 + (2 * zt * r) ** 2)); zVal = -0.8 + (M / 8.0) * 1.65; cNorm = M / 8.0; }
        grid[i][j] = { p: project3D(x, y, zVal, az, el, cx, cy, scale), c: cNorm };
      }
    }
    for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
      const p1 = grid[i][j], p2 = grid[i + 1][j], p3 = grid[i + 1][j + 1], p4 = grid[i][j + 1];
      quads.push({ pts: [p1.p, p2.p, p3.p, p4.p], depth: (p1.p.depth + p2.p.depth + p3.p.depth + p4.p.depth) / 4, color: heatColor((p1.c + p2.c + p3.c + p4.c) / 4) });
    }
    quads.sort((a, b) => a.depth - b.depth);
    draw3DBox(ctx, az, el, cx, cy, scale, model === "plate" ? ["x", "y", "W"] : ["r", "ζ", "M"]);
    for (const q of quads) {
      ctx.fillStyle = q.color; ctx.strokeStyle = "rgba(15,23,42,0.4)"; ctx.lineWidth = 0.6;
      ctx.beginPath(); ctx.moveTo(q.pts[0].sx, q.pts[0].sy); ctx.lineTo(q.pts[1].sx, q.pts[1].sy); ctx.lineTo(q.pts[2].sx, q.pts[2].sy); ctx.lineTo(q.pts[3].sx, q.pts[3].sy); ctx.closePath(); ctx.fill(); ctx.stroke();
    }
    $("d3-metrics").innerHTML = [["Model", model === "plate" ? `Plate (${mMode},${nMode})` : "SDOF Surface"], ["Azimuth", Math.round(az) + "°"], ["Elevation", Math.round(el) + "°"]].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  } else if (model === "spiral") {
    draw3DBox(ctx, az, el, cx, cy, scale, ["Time", "x", "v"]);
    const wn = 10.0, wd = wn * Math.sqrt(Math.max(0.01, 1 - zeta * zeta)); ctx.lineWidth = 2.4; let prev = null;
    for (let i = 0; i <= 280; i++) {
      const t = (4.0 * i) / 280, env = Math.exp(-zeta * wn * t);
      const p = project3D(-1 + (2 * t) / 4.0, env * Math.cos(wd * t), -env * (Math.sin(wd * t) + zeta * Math.cos(wd * t)), az, el, cx, cy, scale);
      if (prev) { ctx.strokeStyle = heatColor(1 - i / 280); ctx.beginPath(); ctx.moveTo(prev.sx, prev.sy); ctx.lineTo(p.sx, p.sy); ctx.stroke(); }
      prev = p;
    }
    $("d3-metrics").innerHTML = [["Damping ζ", zeta.toFixed(2)], ["Azimuth", Math.round(az) + "°"]].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  } else {
    draw3DBox(ctx, az, el, cx, cy, scale, ["X", "Y", "Shaft z"]);
    const axR = 0.65, ayR = 0.38;
    ctx.strokeStyle = "#f97316"; ctx.lineWidth = 2; ctx.beginPath();
    for (let i = 0; i <= 64; i++) { const th = (2 * Math.PI * i) / 64, p = project3D(axR * Math.cos(th), ayR * Math.sin(th), 0, az, el, cx, cy, scale); if (i === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy); }
    ctx.stroke();
    const xc = axR * Math.cos(d3Phase), yc = ayR * Math.sin(d3Phase);
    ctx.strokeStyle = "#38bdf8"; ctx.lineWidth = 3; ctx.beginPath();
    for (let i = 0; i <= 36; i++) { const u = i / 36, s = Math.sin(Math.PI * u), p = project3D(xc * s, yc * s, -1 + 2 * u, az, el, cx, cy, scale); if (i === 0) ctx.moveTo(p.sx, p.sy); else ctx.lineTo(p.sx, p.sy); }
    ctx.stroke();
    const pc = project3D(xc, yc, 0, az, el, cx, cy, scale); ctx.fillStyle = "#22c55e"; ctx.beginPath(); ctx.arc(pc.sx, pc.sy, 6, 0, 2 * Math.PI); ctx.fill();
    $("d3-metrics").innerHTML = [["3D Whirl", "Elliptical"], ["Azimuth", Math.round(az) + "°"]].map(([k, v]) => `<div class="metric-box"><div class="k">${k}</div><div class="v">${v}</div></div>`).join("");
  }
  requestAnimationFrame(draw3DExplorer);
}
$("d3-spin-btn").addEventListener("click", () => { d3Spin = !d3Spin; $("d3-spin-btn").textContent = d3Spin ? "Pause 360° Auto-Rotation" : "Resume 360° Auto-Rotation"; });
$("d3-canvas").addEventListener("mousedown", (e) => { d3Drag = true; d3LastX = e.clientX; d3LastY = e.clientY; });
window.addEventListener("mouseup", () => { d3Drag = false; });
window.addEventListener("mousemove", (e) => {
  if (!d3Drag) return;
  const dx = e.clientX - d3LastX, dy = e.clientY - d3LastY; d3LastX = e.clientX; d3LastY = e.clientY;
  $("d3-az").value = ((parseFloat($("d3-az").value) + dx * 0.6 + 360) % 360).toFixed(0);
  $("d3-el").value = Math.max(5, Math.min(80, parseFloat($("d3-el").value) + dy * 0.4)).toFixed(0);
});

updateSDOF(); updateTMD(); updateBalancing(); updateISO(); updateSignal();
requestAnimationFrame(drawRotorAndBeam);
requestAnimationFrame(draw3DExplorer);
</script>
</body>
</html>
"""


def export_interactive_dashboard(output_path="vibration_dashboard.html"):
    """Write the mobile-friendly bilingual offline HTML5 Vibration Lab dashboard."""
    path = Path(output_path)
    path.write_text(_DASHBOARD_HTML, encoding="utf-8")
    return str(path)
