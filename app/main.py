import asyncio
import os
from pathlib import Path
import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.services.optimizer import LayerProfiler, TensorSparsityEngine, QuantizationSimulator

app = FastAPI(
    title="EcoModel Optimizer API",
    version="1.0.0",
    description="High-performance hardware-acceleration telemetry engine for neural networks."
)

# Define request schemas
class LayerConfigInput(BaseModel):
    name: str
    shape: List[int]
    sparsity_ratio: float = Field(..., ge=0.0, le=100.0, description="Target sparsity percent to inject")

class OptimizeRequest(BaseModel):
    model_name: str = "EcoBERT-Mini"
    sparsity_threshold: float = Field(1e-5, gt=0.0)
    layers: Optional[List[LayerConfigInput]] = None

# Helper to generate weights and calculate metrics
def run_optimization_calculations(
    model_name: str,
    sparsity_threshold: float,
    layers_input: List[Dict[str, Any]]
) -> Dict[str, Any]:
    
    layer_results = []
    total_params = 0
    total_original_vram = 0.0
    total_quantized_vram = 0.0
    total_sparsity_pct = 0.0
    total_error_variance = 0.0
    
    for layer_cfg in layers_input:
        name = layer_cfg["name"]
        shape = tuple(layer_cfg["shape"])
        target_sparsity = layer_cfg["sparsity_ratio"]
        
        # 1. Generate realistic weights matching requested shape and target sparsity
        size = int(np.prod(shape))
        weights = np.random.normal(loc=0.0, scale=0.02, size=size).astype(np.float32)
        
        # Ingest target sparsity by masking a percentage of smallest absolute values
        if target_sparsity > 0:
            k = int(size * (target_sparsity / 100.0))
            if k > 0 and k <= size:
                # Find the boundary absolute value for the k-th smallest element
                abs_weights = np.abs(weights)
                # Partition to find boundary threshold efficiently
                partition_idx = min(k - 1, size - 1)
                threshold_val = np.partition(abs_weights, partition_idx)[partition_idx]
                weights[abs_weights <= threshold_val] = 0.0
                
        # Reshape to final layer structure
        weights = weights.reshape(shape)
        
        # 2. Profile layer
        profile = LayerProfiler.profile(weights)
        
        # 3. Calculate sparsity
        sparsity = TensorSparsityEngine.calculate_sparsity(weights, sparsity_threshold)
        
        # 4. Simulate INT8 quantization
        quant_stats = QuantizationSimulator.simulate_int8(weights)
        
        layer_results.append({
            "name": name,
            "shape": list(shape),
            "params": profile["param_count"],
            "original_vram_mb": profile["memory_mb"],
            "quantized_vram_mb": round(profile["memory_mb"] * 0.25, 4),
            "sparsity_pct": sparsity,
            "quantization_stats": quant_stats
        })
        
        # Aggregations
        total_params += profile["param_count"]
        total_original_vram += profile["memory_mb"]
        total_quantized_vram += (profile["memory_mb"] * 0.25)
        total_sparsity_pct += sparsity
        total_error_variance += quant_stats["error_variance"]
        
    num_layers = len(layers_input)
    avg_sparsity = round(total_sparsity_pct / num_layers, 2) if num_layers > 0 else 0.0
    avg_error_variance = round(total_error_variance / num_layers, 8) if num_layers > 0 else 0.0
    vram_savings = round(total_original_vram - total_quantized_vram, 4)
    
    # Calculate Deployment Readiness Rating
    # "OPTIMAL": high sparsity (>=50%), low error variance (< 1e-4)
    # "HEAVY": low sparsity (<50%) but acceptable variance (< 5e-4)
    # "REDESIGN_REQUIRED": high error variance or very low sparsity
    if avg_sparsity >= 50.0 and avg_error_variance < 0.0001:
        readiness = "OPTIMAL"
    elif avg_sparsity >= 25.0 and avg_error_variance < 0.0005:
        readiness = "HEAVY"
    else:
        readiness = "REDESIGN_REQUIRED"
        
    return {
        "model_name": model_name,
        "readiness": readiness,
        "summary": {
            "total_params": total_params,
            "original_vram_mb": round(total_original_vram, 4),
            "quantized_vram_mb": round(total_quantized_vram, 4),
            "vram_savings_mb": vram_savings,
            "average_sparsity": avg_sparsity,
            "average_error_variance": avg_error_variance
        },
        "layers": layer_results
    }

@app.post("/api/v1/optimize")
async def optimize_model(request: OptimizeRequest):
    """
    Simulates optimization and profiling on neural network layers.
    Offloads heavy NumPy weight generation and mathematical simulation to
    an isolated thread pool to prevent blocking the async loop.
    """
    # Use default layers if none provided
    if not request.layers:
        request.layers = [
            LayerConfigInput(name="attention.query", shape=[784, 784], sparsity_ratio=55.0),
            LayerConfigInput(name="attention.key", shape=[784, 784], sparsity_ratio=50.0),
            LayerConfigInput(name="attention.value", shape=[784, 784], sparsity_ratio=45.0),
            LayerConfigInput(name="mlp.dense1", shape=[784, 3072], sparsity_ratio=60.0),
            LayerConfigInput(name="mlp.dense2", shape=[3072, 784], sparsity_ratio=65.0)
        ]
        
    layers_data = [layer.model_dump() for layer in request.layers]
    
    loop = asyncio.get_running_loop()
    try:
        # Run calculation in execution pool
        result = await loop.run_in_executor(
            None,
            run_optimization_calculations,
            request.model_name,
            request.sparsity_threshold,
            layers_data
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Optimization engine error: {str(e)}")

@app.get("/", response_class=HTMLResponse)
async def read_root():
    """
    Serves the telemetry dashboard UI.
    """
    static_file_path = Path("app/static/index.html")
    if not static_file_path.exists():
        raise HTTPException(status_code=404, detail="Dashboard UI file not found.")
        
    with open(static_file_path, "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(content=html_content)
