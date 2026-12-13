"""Lectura en tiempo real del estado del sistema Debian 11 para el Dashboard."""

from dataclasses import dataclass
from pathlib import Path
import shutil
import subprocess
from typing import Dict

import psutil

from deb11_optimizer.tweaks import TWEAKS, TweakItem


@dataclass
class SystemMetrics:
    ram_total_gb: float
    ram_used_gb: float
    ram_free_gb: float
    ram_percent: float
    disk_total_gb: float
    disk_used_gb: float
    disk_free_gb: float
    disk_percent: float
    cleanable_mb: float
    os_name: str
    cpu_cores: int
    status_label: str
    status_hint: str
    status_level: str  # "good" | "warning" | "critical"


def _dir_size_bytes(path: Path) -> int:
    total = 0
    if not path.exists():
        return 0
    try:
        for entry in path.rglob("*"):
            if entry.is_file() and not entry.is_symlink():
                try:
                    total += entry.stat().st_size
                except OSError:
                    pass
    except OSError:
        pass
    return total


def _read_os_name() -> str:
    os_release = Path("/etc/os-release")
    if os_release.exists():
        try:
            for line in os_release.read_text(encoding="utf-8", errors="ignore").splitlines():
                if line.startswith("PRETTY_NAME="):
                    return line.split("=", 1)[1].strip().strip('"')
        except OSError:
            pass
    return "Debian GNU/Linux 11 (bullseye)"


def _estimate_cleanable_mb() -> float:
    thumbs = _dir_size_bytes(Path.home() / ".cache" / "thumbnails")
    apt_cache = _dir_size_bytes(Path("/var/cache/apt/archives"))
    return round((thumbs + apt_cache) / (1024 * 1024), 1)


def collect_metrics() -> SystemMetrics:
    mem = psutil.virtual_memory()
    disk = shutil.disk_usage("/")

    gb = 1024 ** 3
    ram_total_gb = round(mem.total / gb, 1)
    ram_used_gb = round((mem.total - mem.available) / gb, 1)
    ram_free_gb = round(mem.available / gb, 1)
    ram_percent = round(mem.percent, 1)

    disk_total_gb = round(disk.total / gb, 1)
    disk_used_gb = round(disk.used / gb, 1)
    disk_free_gb = round(disk.free / gb, 1)
    disk_percent = round((disk.used / disk.total) * 100, 1) if disk.total else 0.0

    cleanable_mb = _estimate_cleanable_mb()

    if disk_percent >= 88 or cleanable_mb >= 800:
        status_label = "Necesita limpieza"
        status_hint = f"Hay ~{cleanable_mb:.0f} MB recuperables o poco espacio libre en disco."
        status_level = "warning"
    elif ram_percent >= 85:
        status_label = "Memoria muy cargada"
        status_hint = "Casi toda la RAM está ocupada. El Modo Máximo Rendimiento puede ayudarte."
        status_level = "critical"
    elif ram_percent >= 70 or cleanable_mb >= 300:
        status_label = "Aceptable (mejorable)"
        status_hint = "Funciona bien, pero puedes ganar fluidez y liberar espacio con un clic."
        status_level = "warning"
    else:
        status_label = "Óptimo"
        status_hint = "Tu sistema Debian 11 funciona ligero y con buen espacio disponible."
        status_level = "good"

    return SystemMetrics(
        ram_total_gb=ram_total_gb,
        ram_used_gb=ram_used_gb,
        ram_free_gb=ram_free_gb,
        ram_percent=ram_percent,
        disk_total_gb=disk_total_gb,
        disk_used_gb=disk_used_gb,
        disk_free_gb=disk_free_gb,
        disk_percent=disk_percent,
        cleanable_mb=cleanable_mb,
        os_name=_read_os_name(),
        cpu_cores=psutil.cpu_count(logical=True) or 1,
        status_label=status_label,
        status_hint=status_hint,
        status_level=status_level,
    )


def _is_service_disabled(unit_name: str) -> bool:
    try:
        res = subprocess.run(
            ["systemctl", "is-enabled", unit_name],
            capture_output=True,
            text=True,
            timeout=2,
        )
        state = res.stdout.strip()
        # Si no existe o está disabled/masked/static consideramos desactivado si tampoco está activo
        if state in {"disabled", "masked"}:
            return True
        if res.returncode != 0 and "not-found" in res.stderr.lower():
            return False
        return False
    except Exception:
        return False


def _is_package_installed(package: str) -> bool:
    try:
        res = subprocess.run(
            ["dpkg-query", "-W", "-f=${Status}", package],
            capture_output=True,
            text=True,
            timeout=2,
        )
        return res.returncode == 0 and "install ok installed" in res.stdout
    except Exception:
        return False


def check_tweak_state(tweak: TweakItem) -> bool:
    if tweak.check_type == "sysctl":
        target = Path(tweak.check_target)
        if target.exists():
            try:
                return target.read_text(encoding="utf-8").strip() == tweak.expected_value
            except OSError:
                return False
        return False
    if tweak.check_type == "file_exists":
        return Path(tweak.check_target).exists()
    if tweak.check_type == "service_disabled":
        return _is_service_disabled(tweak.check_target)
    if tweak.check_type == "package_installed":
        return _is_package_installed(tweak.check_target)
    return False


def detect_all_tweak_states() -> Dict[str, bool]:
    return {tweak.id: check_tweak_state(tweak) for tweak in TWEAKS}
