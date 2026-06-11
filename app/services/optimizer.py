import numpy as np
from typing import Dict, Any, Tuple

class LayerProfiler:
    """
    Profiles model weight layers to calculate shapes, parameter counts,
    and VRAM memory footprints.
    """
    @staticmethod
    def profile(weights: np.ndarray) -> Dict[str, Any]:
        shape = weights.shape
        param_count = int(weights.size)
        # FP32 uses 4 bytes per parameter
        memory_bytes = param_count * 4
        memory_mb = memory_bytes / (1024 * 1024)
        
        return {
            "shape": shape,
            "param_count": param_count,
            "memory_mb": round(memory_mb, 4)
        }

class TensorSparsityEngine:
    """
    Analyzes weights to calculate exact sparsity below a given threshold
    without using any Python row-by-row loops.
    """
    @staticmethod
    def calculate_sparsity(weights: np.ndarray, threshold: float = 1e-5) -> float:
        if weights.size == 0:
            return 0.0
        # Count values below threshold using vectorized NumPy comparisons
        below_threshold = np.sum(np.abs(weights) < threshold)
        sparsity_pct = (below_threshold / weights.size) * 100.0
        return float(round(sparsity_pct, 4))

class QuantizationSimulator:
    """
    Simulates Float32 to INT8 down-casting, tracks statistical parameters,
    and computes memory savings and scaling error variance.
    """
    @staticmethod
    def simulate_int8(weights: np.ndarray) -> Dict[str, Any]:
        if weights.size == 0:
            return {
                "min": 0.0,
                "max": 0.0,
                "mean": 0.0,
                "std": 0.0,
                "memory_drop_pct": 75.0,
                "error_variance": 0.0
            }
            
        # 1. Gather distributions
        tensor_min = float(np.min(weights))
        tensor_max = float(np.max(weights))
        tensor_mean = float(np.mean(weights))
        tensor_std = float(np.std(weights))
        
        # 2. Simulate symmetric INT8 quantization
        # Range of signed INT8 is [-128, 127]. We scale absmax to 127.
        absmax = max(abs(tensor_min), abs(tensor_max))
        if absmax == 0:
            scale = 1.0
        else:
            scale = absmax / 127.0
            
        # Quantize: divide by scale, round to nearest integer, and clip to [-128, 127]
        quantized = np.clip(np.round(weights / scale), -128, 127).astype(np.int8)
        
        # Dequantize back to float32 to calculate error
        dequantized = quantized.astype(np.float32) * scale
        
        # 3. Calculate scaling error variance
        error = weights - dequantized
        error_variance = float(np.var(error))
        
        # Memory drop is exactly 75.0% going from FP32 (4 bytes) to INT8 (1 byte)
        memory_drop_pct = 75.0
        
        return {
            "min": round(tensor_min, 6),
            "max": round(tensor_max, 6),
            "mean": round(tensor_mean, 6),
            "std": round(tensor_std, 6),
            "memory_drop_pct": memory_drop_pct,
            "error_variance": round(error_variance, 8)
        }
