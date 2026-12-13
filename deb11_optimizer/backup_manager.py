"""Copia de seguridad automática y restauración exacta del estado original."""

from datetime import datetime
import json
from pathlib import Path
import subprocess
from typing import Dict, List, Optional, Tuple


BACKUP_DIR = Path.home() / ".config" / "deb11-optimizer"
BACKUP_FILE = BACKUP_DIR / "backup.json"


def _read_sysctl(param_path: str, default: str) -> str:
    path = Path(param_path)
    if path.exists():
        try:
            return path.read_text(encoding="utf-8").strip()
        except OSError:
            pass
    return default


def _service_was_enabled(unit: str) -> bool:
    try:
        res = subprocess.run(
            ["systemctl", "is-enabled", unit],
            capture_output=True,
            text=True,
            timeout=2,
        )
        return res.returncode == 0 and res.stdout.strip() == "enabled"
    except Exception:
        return False


def _package_installed(pkg: str) -> bool:
    try:
        res = subprocess.run(
            ["dpkg-query", "-W", "-f=${Status}", pkg],
            capture_output=True,
            text=True,
            timeout=2,
        )
        return res.returncode == 0 and "install ok installed" in res.stdout
    except Exception:
        return False


def load_backup() -> Dict:
    if not BACKUP_FILE.exists():
        return {}
    try:
        return json.loads(BACKUP_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def has_backup() -> bool:
    data = load_backup()
    return bool(data.get("entries"))


def get_backup_timestamp() -> Optional[str]:
    data = load_backup()
    return data.get("created_at")


def capture_initial_state(tweak_ids: List[str]) -> None:
    """Guarda el estado original de cada ajuste antes de modificarlo por primera vez."""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    data = load_backup()
    if "created_at" not in data:
        data["created_at"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    entries: Dict = data.setdefault("entries", {})

    for tid in tweak_ids:
        if tid in entries:
            # No sobrescribimos la captura original para poder volver al punto de partida real
            continue
        if tid == "swappiness_10":
            entries[tid] = {"sysctl": _read_sysctl("/proc/sys/vm/swappiness", "60")}
        elif tid == "vfs_cache_50":
            entries[tid] = {"sysctl": _read_sysctl("/proc/sys/vm/vfs_cache_pressure", "100")}
        elif tid == "zram_swap":
            entries[tid] = {"installed": _package_installed("zram-tools")}
        elif tid == "journald_limit":
            conf = Path("/etc/systemd/journald.conf.d/99-deb11-optimizer.conf")
            entries[tid] = {"had_file": conf.exists()}
        elif tid == "disable_modemmanager":
            entries[tid] = {"enabled": _service_was_enabled("ModemManager.service")}
        elif tid == "disable_cups":
            entries[tid] = {
                "cups": _service_was_enabled("cups.service"),
                "cups_browsed": _service_was_enabled("cups-browsed.service"),
            }
        elif tid == "disable_bluetooth":
            entries[tid] = {"enabled": _service_was_enabled("bluetooth.service")}
        elif tid == "disable_apt_timers":
            entries[tid] = {
                "apt_daily": _service_was_enabled("apt-daily.timer"),
                "apt_upgrade": _service_was_enabled("apt-daily-upgrade.timer"),
            }

    data["updated_at"] = datetime.now().strftime("%d/%m/%Y %H:%M")
    BACKUP_FILE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def build_restore_commands() -> Tuple[List[str], bool]:
    """Construye los comandos exactos para restaurar el sistema según backup.json."""
    data = load_backup()
    entries = data.get("entries", {})
    cmds: List[str] = []

    if not entries:
        return [], False

    if "swappiness_10" in entries:
        orig = entries["swappiness_10"].get("sysctl", "60")
        cmds.append(f"sysctl -w vm.swappiness={orig}")

    if "vfs_cache_50" in entries:
        orig = entries["vfs_cache_50"].get("sysctl", "100")
        cmds.append(f"sysctl -w vm.vfs_cache_pressure={orig}")

    cmds.append("rm -f /etc/sysctl.d/99-deb11-optimizer.conf")

    if "zram_swap" in entries and not entries["zram_swap"].get("installed", False):
        cmds.append(
            "systemctl disable --now zramswap 2>/dev/null || true && "
            "DEBIAN_FRONTEND=noninteractive apt-get remove -y zram-tools || true"
        )

    if "journald_limit" in entries and not entries["journald_limit"].get("had_file", False):
        cmds.append(
            "rm -f /etc/systemd/journald.conf.d/99-deb11-optimizer.conf && "
            "systemctl restart systemd-journald"
        )

    if "disable_modemmanager" in entries and entries["disable_modemmanager"].get("enabled", False):
        cmds.append("systemctl enable --now ModemManager.service 2>/dev/null || true")

    if "disable_cups" in entries:
        if entries["disable_cups"].get("cups", False):
            cmds.append("systemctl enable --now cups.service 2>/dev/null || true")
        if entries["disable_cups"].get("cups_browsed", False):
            cmds.append("systemctl enable --now cups-browsed.service 2>/dev/null || true")

    if "disable_bluetooth" in entries and entries["disable_bluetooth"].get("enabled", False):
        cmds.append("systemctl enable --now bluetooth.service 2>/dev/null || true")

    if "disable_apt_timers" in entries:
        if entries["disable_apt_timers"].get("apt_daily", False):
            cmds.append("systemctl enable --now apt-daily.timer 2>/dev/null || true")
        if entries["disable_apt_timers"].get("apt_upgrade", False):
            cmds.append("systemctl enable --now apt-daily-upgrade.timer 2>/dev/null || true")

    return cmds, True


def clear_backup() -> None:
    if BACKUP_FILE.exists():
        try:
            BACKUP_FILE.unlink()
        except OSError:
            pass
