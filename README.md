# GravityFlow: Structural Load Takedown Engine
## ASCE 7-22 Compliant Gravity Analysis Hub

**GravityFlow** is a professional-grade structural engineering utility designed for automated axial load accumulation and live load reduction. It features an interactive Streamlit dashboard, 3D building visualizations, and high-fidelity project exports.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red)
![ASCE 7-22](https://img.shields.io/badge/Compliance-ASCE%207--22-green)

---

## 🚀 Key Features

*   **ASCE 7-2022 Reduction Engine**: Automatic Live Load reduction (Section 4.7) for interior, edge, and corner columns.
*   **3D Interactive Grid**: Real-time 3D wireframe heatmap of axial load distribution.
*   **Axial Accumulation Charts**: Level-by-level load tracking with visualization of live load reduction "savings".
*   **Multi-Format Export**: 
    *   **Excel Reports**: Formula-based high-fidelity reports with conditional formatting.
    *   **ETABS Integration**: CSV files formatted for direct structural software database import.
*   **Empirical Validation**: Includes a benchmark suite verified against manual structural calculations.

## 🛠️ Installation

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/YOUR_USERNAME/gravity-flow.git
   cd gravity-flow
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the App**:
   ```bash
   streamlit run app.py
   ```

## 📊 Engineering Basis

- **Reduction Rule**: Applied per Eq. 4.7-1: $L = L_o [0.25 + 4.57/\sqrt{K_{LL} A_T}]$.
- **Limits**: $0.4 L_o$ for multi-storey, $0.5 L_o$ for single storey.
- **Constraints**: No reduction for Roof LL or loads > 4.79 kPa (100 psf).

---

## 🏗️ Project Structure
```text
├── app.py              # Main Streamlit entrance
├── engine/             # Takedown & Tributary math
├── inputs/             # ASCE 7-22 Logic & Data schemas
├── ui/                 # Modular dashboard components
├── outputs/            # Plots & Export generators
└── tests/              # Mathematical validation benchmarks
```

---
*Disclaimer: This tool is intended for structural engineering assistance. Final design verification must be performed by a licensed Professional Engineer.*
