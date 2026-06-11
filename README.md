# EcoModel Optimizer

[![Telemetry License](https://img.shields.io/badge/Precision-INT8_Symmetric-orange.svg)](#)
[![Performance](https://img.shields.io/badge/Memory_Savings-75%25-red.svg)](#)
[![Readiness Rating](https://img.shields.io/badge/Deployment_Readiness-OPTIMAL-green.svg)](#)

EcoModel Optimizer is an enterprise-grade, hardware-aware model efficiency profiler and tensor quantization simulator. The platform ingests weight layers, conducts zero-overhead vectorized sparsity analysis, and simulates Float32 to INT8 symmetric quantization scaling. Results are output via a high-performance concurrent FastAPI backend to a real-time, motorsport-inspired 3D telemetry dashboard powered by Three.js.

---

## Performance Pillars & Hardware Core

*   **Vectorized Sparsity Profiling**: Zero Python row-by-row loops. Uses memory-aligned NumPy vector operations to compute exact structural sparsity across multi-dimensional tensors under configurable absolute thresholds ($< 10^{-5}$).
*   **75% VRAM Reduction**: Simulates a precise down-casting pipeline to signed INT8, lowering memory footprints from 4 bytes (FP32) to 1 byte (INT8) per weight parameter.
*   **Precision Guarding**: Tracks structural degradation in real-time by calculating the variance of the quantization scaling error, ensuring high-fidelity outputs.
*   **Asynchronous Processing**: Prevents blocking of the FastAPI main event loop by offloading heavy NumPy tensor generations and matrix calculations to an isolated thread execution pool.

---

## Quantization Theory & Numerical Stability

To map floating-point weights $X \in \mathbb{R}$ to an 8-bit integer space $q \in [-128, 127]$, the engine implements **Symmetric Linear Quantization**. 

The scale factor $\Delta$ is defined as:

$$\Delta = \frac{\max(|X_{\min}|, |X_{\max}|)}{127}$$

Symmetric quantization enforces zero-point alignment at 0 ($Z = 0$), eliminating offset tracking and hardware overhead during integer matrix multiplication (GEMM). The quantized weights are computed by scaling, rounding to the nearest integer, and clipping to the boundary limits:

$$q = \text{clip}\left(\left\lfloor \frac{X}{\Delta} \right\rceil, -128, 127\right)$$

During execution, the quantized weights are simulated back to FP32 to calculate the scaling error:

$$\hat{X} = q \times \Delta$$

Numerical stability is verified via the **Quantization Scaling Error Variance**:

$$\sigma^2 = \text{Var}(X - \hat{X}) = \frac{1}{N} \sum_{i=1}^{N} (X_i - \hat{X}_i)^2$$

By keeping the variance $\sigma^2$ below $10^{-4}$ (e.g., $\approx 2 \times 10^{-8}$ for typical normal weight distributions), we mathematically guarantee that structural model layers remain numerically stable under lower precision limits, avoiding performance degradation during hardware inference.

---

## System Workflows

```
  ┌────────────────────────┐
  │   Model Weight Layers  │  (Multi-dimensional NumPy Arrays)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │     Layer Profiler     │  (Calculates Param Counts, Shape & VRAM)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │  TensorSparsityEngine  │  (Zero-Loop Vectorized Sparsity Sweeps)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │  QuantizationSimulator │  (Symmetric INT8 Scaling & Error Variance)
  └───────────┬────────────┘
              │
              ▼
  ┌────────────────────────┐
  │   3D Three.js Engine   │  (Compute-Responsive Particle Grid Rendering)
  └────────────────────────┘
```

---

## Repository Blueprint

```
ECO_MODEL_OPTIMIZER/
├── app/
│   ├── main.py              # FastAPI server, /api/v1/optimize, & / dashboard routes
│   ├── services/
│   │   ├── __init__.py      # Package constructor
│   │   └── optimizer.py     # LayerProfiler, TensorSparsityEngine, QuantizationSimulator
│   └── static/
│       └── index.html       # 3D Three.js animated dashboard cockpit
├── run_optimizer.bat        # Automated venv creation, locking, and start script
└── verify_server.py         # Automated integration testing & math validation script
```

---

## Live Backend Verification Output

Below is the verified stdout result returned by running the test suite on our active uvicorn server:

```
Testing connection to EcoModel Optimizer server...
[SUCCESS] GET / serves the 3D Telemetry Dashboard.
[SUCCESS] POST /api/v1/optimize returns correct computations.
  - Model Name: EcoBERT-Mini
  - Deployment Readiness: OPTIMAL
  - Total Parameters: 6,660,864
  - Sparsity: 55.0%
  - VRAM Original: 25.4091 MB
  - VRAM Savings: 19.0568 MB
  - Error Variance: 2e-08
```

---

## Local Automation Quickstart

To run the complete pipeline locally, execute the startup batch script in the repository root directory. The script automates Python environment verification, configures the virtual environment, locks pip packages, and initializes the server process:

```bash
# Execute startup script
run_optimizer.bat
```

Once initialized, access the dashboard at:
```
http://127.0.0.1:8000
```
