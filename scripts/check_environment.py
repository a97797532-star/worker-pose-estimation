"""Report local project and runtime information without making changes."""

import importlib
import importlib.util
import platform
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from types import ModuleType

PROJECT_ROOT = Path(__file__).resolve().parents[1]


def command_version(*command: str) -> str:
    """Run a version query and summarize an unavailable command."""
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=10, check=False
        )
    except FileNotFoundError:
        return "not on PATH"
    except (OSError, subprocess.TimeoutExpired) as error:
        return f"query failed: {error}"
    return (result.stdout or result.stderr).strip() or f"exit code {result.returncode}"


def report_package(name: str) -> ModuleType | None:
    """Distinguish a missing package from a package that fails to import."""
    try:
        if importlib.util.find_spec(name) is None:
            print(f"{name}: not installed")
            return None
        module = importlib.import_module(name)
    except Exception as error:
        print(f"{name}: import failed ({type(error).__name__}: {error})")
        return None
    print(f"{name}: {getattr(module, '__version__', 'installed')}")
    return module


def report_cuda(torch: ModuleType) -> None:
    """Report build and runtime separately and attempt a tiny tensor operation."""
    print(f"PyTorch path: {torch.__file__}")
    print(f"PyTorch build CUDA: {torch.version.cuda}")
    try:
        available = torch.cuda.is_available()
        print(f"CUDA available: {available}")
        for index in range(torch.cuda.device_count() if available else 0):
            gpu = torch.cuda.get_device_properties(index)
            print(f"GPU {index}: {gpu.name}, {gpu.total_memory / 1024**3:.2f} GiB")
        device = "cuda:0" if available else "cpu"
        tensor = torch.ones(1, device=device) + 1
        print(f"PyTorch smoke operation: {tensor.device}, value {tensor.item()}")
    except Exception as error:
        print(f"PyTorch device check failed: {type(error).__name__}: {error}")


def main() -> int:
    """Print the environment report."""
    print(f"OS: {platform.platform()}")
    print(f"uv: {command_version('uv', '--version')}")
    print(
        "NVIDIA driver and hardware:",
        command_version(
            "nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv"
        ),
    )
    print(f"Python: {platform.python_version()}")
    print(f"Executable: {sys.executable}")
    print(f"Virtual environment: {sys.prefix if sys.prefix != sys.base_prefix else 'none'}")
    for path in (
        ".venv", "pyproject.toml", "uv.lock",
        "data/raw", "data/processed", "data/splits", "data/external",
    ):
        print(f"{path}: {'present' if (PROJECT_ROOT / path).exists() else 'absent'}")
    for package in (
        "numpy", "pandas", "cv2", "scipy", "sklearn", "matplotlib", "yaml",
        "torchvision", "ultralytics", "mmpose", "mmcv",
    ):
        report_package(package)
    for distribution in ("pytest", "ruff", "jupyterlab", "ipykernel"):
        try:
            print(f"{distribution}: {version(distribution)}")
        except PackageNotFoundError:
            print(f"{distribution}: not installed")
    torch = report_package("torch")
    if torch is None:
        print("CUDA available: unknown (PyTorch unavailable)")
    else:
        report_cuda(torch)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
