"""
GPU utilization monitoring module.
Uses pynvml for real NVIDIA GPU monitoring with graceful fallback
to demo/simulation mode that generates realistic GPU metrics.
"""

import time
import random
import threading
import os
from datetime import datetime
from typing import Optional, Callable

# Attempt to load pynvml; if unavailable, we use demo mode
try:
    import pynvml

    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False




class GPUMonitor:
    """Monitor GPU utilization, memory, power, and temperature."""

    def __init__(self, demo: bool = False, poll_interval: float = 2.0):
        self.demo = demo
        self.poll_interval = poll_interval
        self._nvml_initialized = False
        self._alerts: list = []
        self._thresholds = {
            "temp_c": 85,
            "util_pct": 95,
            "mem_pct": 90,
            "power_w": 400,
        }
        self._running = False
        self._callbacks: list[Callable] = []

        # Attempt real NVML init
        self._gpu_count = 0
        if not demo and NVML_AVAILABLE:
            try:
                pynvml.nvmlInit()
                self._nvml_initialized = True
                self._gpu_count = pynvml.nvmlDeviceGetCount()
            except Exception:
                self._nvml_initialized = False
                self._gpu_count = 0

        if self._gpu_count == 0:
            self.demo = True

        # Demo GPU state for simulation
        self._demo_state = {
            "gpu_util": random.uniform(15, 60),
            "mem_used": random.uniform(2, 12),
            "mem_total": 24.0,
            "temp": random.uniform(40, 65),
            "power_w": random.uniform(50, 180),
            "power_max_w": 350,
            "processes": random.randint(0, 4),
        }

    def set_thresholds(self, **kwargs):
        """Set alert thresholds."""
        for key in kwargs:
            if key in self._thresholds:
                self._thresholds[key] = kwargs[key]

    def get_metrics(self) -> dict:
        """Get current GPU metrics (real or simulated)."""
        if not self.demo and self._nvml_initialized and self._gpu_count > 0:
            return self._get_real_metrics()
        return self._get_demo_metrics()

    def _get_real_metrics(self) -> dict:
        """Get real GPU metrics via NVML."""
        metrics = {"gpus": [], "timestamp": datetime.utcnow().isoformat()}
        alerts = []

        for i in range(self._gpu_count):
            try:
                handle = pynvml.nvmlDeviceGetHandleByIndex(i)
                name = pynvml.nvmlDeviceGetName(handle)
                if isinstance(name, bytes):
                    name = name.decode("utf-8")

                util = pynvml.nvmlDeviceGetUtilizationRates(handle)
                mem_info = pynvml.nvmlDeviceGetMemoryInfo(handle)
                temp = pynvml.nvmlDeviceGetTemperature(
                    handle, pynvml.NVML_TEMPERATURE_GPU
                )
                power = pynvml.nvmlDeviceGetPowerUsage(handle)
                power_max = pynvml.nvmlDeviceGetEnforcedPowerLimit(handle)

                mem_total_gb = mem_info.total / (1024**3)
                mem_used_gb = mem_info.used / (1024**3)
                mem_pct = (mem_info.used / mem_info.total) * 100

                gpu_data = {
                    "gpu_index": i,
                    "name": name,
                    "gpu_util_pct": util.gpu,
                    "mem_used_gb": round(mem_used_gb, 2),
                    "mem_total_gb": round(mem_total_gb, 2),
                    "mem_pct": round(mem_pct, 1),
                    "temp_c": temp,
                    "power_w": round(power / 1000, 2),
                    "power_max_w": round(power_max / 1000, 2),
                }

                # Check thresholds
                if temp > self._thresholds["temp_c"]:
                    alerts.append(f"GPU{i} TEMP: {temp}°C exceeds {self._thresholds['temp_c']}°C")
                if util.gpu > self._thresholds["util_pct"]:
                    alerts.append(f"GPU{i} UTIL: {util.gpu}% exceeds {self._thresholds['util_pct']}%")
                if mem_pct > self._thresholds["mem_pct"]:
                    alerts.append(f"GPU{i} MEM: {mem_pct:.1f}% exceeds {self._thresholds['mem_pct']}%")

                metrics["gpus"].append(gpu_data)

            except Exception as e:
                metrics["gpus"].append({"gpu_index": i, "error": str(e)})

        metrics["alerts"] = alerts
        self._alerts = alerts
        return metrics

    def _get_demo_metrics(self) -> dict:
        """Generate realistic simulated GPU metrics."""
        # Random walk for realistic simulation
        self._demo_state["gpu_util"] += random.uniform(-8, 8)
        self._demo_state["gpu_util"] = max(0, min(100, self._demo_state["gpu_util"]))

        self._demo_state["mem_used"] += random.uniform(-0.5, 0.5)
        self._demo_state["mem_used"] = max(0.5, min(
            self._demo_state["mem_total"] * 0.95, self._demo_state["mem_used"]
        ))

        self._demo_state["temp"] += random.uniform(-2, 2)
        self._demo_state["temp"] = max(30, min(90, self._demo_state["temp"]))

        self._demo_state["power_w"] += random.uniform(-15, 15)
        self._demo_state["power_w"] = max(20, min(
            self._demo_state["power_max_w"], self._demo_state["power_w"]
        ))

        self._demo_state["processes"] = max(
            0, self._demo_state["processes"] + random.choice([-1, 0, 1])
        )

        mem_pct = (self._demo_state["mem_used"] / self._demo_state["mem_total"]) * 100
        alerts = []

        if self._demo_state["temp"] > self._thresholds["temp_c"]:
            alerts.append(
                f"GPU0 TEMP: {int(self._demo_state['temp'])}°C exceeds {self._thresholds['temp_c']}°C"
            )
        if self._demo_state["gpu_util"] > self._thresholds["util_pct"]:
            alerts.append(
                f"GPU0 UTIL: {int(self._demo_state['gpu_util'])}% exceeds {self._thresholds['util_pct']}%"
            )
        if mem_pct > self._thresholds["mem_pct"]:
            alerts.append(
                f"GPU0 MEM: {mem_pct:.1f}% exceeds {self._thresholds['mem_pct']}%"
            )

        self._alerts = alerts

        return {
            "gpus": [
                {
                    "gpu_index": 0,
                    "name": "NVIDIA A100 (Simulated)",
                    "gpu_util_pct": round(self._demo_state["gpu_util"], 1),
                    "mem_used_gb": round(self._demo_state["mem_used"], 2),
                    "mem_total_gb": self._demo_state["mem_total"],
                    "mem_pct": round(mem_pct, 1),
                    "temp_c": int(self._demo_state["temp"]),
                    "power_w": round(self._demo_state["power_w"], 1),
                    "power_max_w": self._demo_state["power_max_w"],
                    "processes": self._demo_state["processes"],
                }
            ],
            "alerts": alerts,
            "timestamp": datetime.utcnow().isoformat(),
            "mode": "demo",
        }

    def get_alerts(self) -> list:
        """Return accumulated alerts."""
        return self._alerts

    def watch(self, callback: Optional[Callable] = None, duration: Optional[int] = None):
        """Continuously monitor GPU, calling callback or printing metrics."""
        self._running = True
        start = time.time()
        alerts_reported = set()

        try:
            while self._running:
                if duration and (time.time() - start) > duration:
                    break

                metrics = self.get_metrics()
                ts = datetime.now().strftime("%H:%M:%S")

                # Clear screen and print
                os.system("clear" if os.name == "posix" else "cls")
                print(f"\n{'='*60}")
                print(f"  NEO GPU MONITOR — {ts}")
                print(f"{'='*60}")

                for gpu in metrics["gpus"]:
                    util = gpu.get("gpu_util_pct", 0)
                    temp = gpu.get("temp_c", 0)
                    mem_pct = gpu.get("mem_pct", 0)
                    power = gpu.get("power_w", 0)
                    power_max = gpu.get("power_max_w", 0)

                    # Simple bar visualization
                    bar_len = 40
                    util_bar = "█" * int(util / 100 * bar_len)
                    temp_bar = "█" * int(temp / 100 * bar_len)
                    mem_bar = "█" * int(mem_pct / 100 * bar_len)

                    print(f"\n  GPU {gpu['gpu_index']}: {gpu.get('name', 'Unknown')}")
                    print(f"  ┌──────────────────────────────────────────┐")
                    print(f"  │ Util:  {util:5.1f}% {util_bar:<40} │")
                    print(f"  │ Temp:  {temp:3d}°C {temp_bar:<40} │")
                    print(f"  │ Mem:   {mem_pct:5.1f}% {mem_bar:<40} │")
                    print(f"  │ Power: {power:6.1f}W / {power_max}W        │")
                    print(f"  └──────────────────────────────────────────┘")

                if metrics.get("alerts"):
                    print(f"\n  ⚠ ALERTS:")
                    for alert in metrics["alerts"]:
                        if alert not in alerts_reported:
                            print(f"    🔴 {alert}")
                            alerts_reported.add(alert)

                print(f"\n  Press Ctrl+C to stop monitoring...")
                if callback:
                    callback(metrics)

                time.sleep(self.poll_interval)
        except KeyboardInterrupt:
            pass
        finally:
            self._running = False

    def stop_watch(self):
        """Stop continuous monitoring."""
        self._running = False