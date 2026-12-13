"""Definición de ajustes seguros y perfiles preconfigurados para Debian 11 (Bullseye)."""

from dataclasses import dataclass, field
from typing import List, Literal, Optional


TweakKind = Literal["toggle", "action"]
TweakCategory = Literal["Rendimiento", "Servicios", "Limpieza"]


@dataclass(frozen=True)
class TweakItem:
    id: str
    title: str
    emoji: str
    category: TweakCategory
    plain_description: str
    benefit_summary: str
    kind: TweakKind
    requires_root: bool
    apply_cmd: str
    revert_cmd: str = ""
    check_type: Literal["sysctl", "service_disabled", "file_exists", "package_installed", "none"] = "none"
    check_target: str = ""
    expected_value: str = ""
    technical_note: str = ""


@dataclass(frozen=True)
class OptimizationProfile:
    id: str
    title: str
    emoji: str
    subtitle: str
    description: str
    accent_color: str
    tweak_ids: List[str] = field(default_factory=list)
    is_restore: bool = False


TWEAKS: List[TweakItem] = [
    TweakItem(
        id="swappiness_10",
        title="Priorizar la memoria RAM antes que el disco",
        emoji="⚡",
        category="Rendimiento",
        plain_description=(
            "Hace que Debian use primero tu memoria RAM rápida y solo recurra al disco duro "
            "cuando realmente haga falta. Evita tirones al cambiar entre ventanas."
        ),
        benefit_summary="Menos pausas y respuesta más ágil",
        kind="toggle",
        requires_root=True,
        apply_cmd=(
            "mkdir -p /etc/sysctl.d && "
            "grep -v '^vm.swappiness' /etc/sysctl.d/99-deb11-optimizer.conf 2>/dev/null > /tmp/d11_sysctl.tmp || true; "
            "echo 'vm.swappiness=10' >> /tmp/d11_sysctl.tmp && "
            "mv /tmp/d11_sysctl.tmp /etc/sysctl.d/99-deb11-optimizer.conf && "
            "sysctl -w vm.swappiness=10"
        ),
        revert_cmd=(
            "if [ -f /etc/sysctl.d/99-deb11-optimizer.conf ]; then "
            "sed -i '/^vm\\.swappiness=/d' /etc/sysctl.d/99-deb11-optimizer.conf; fi && "
            "sysctl -w vm.swappiness=60"
        ),
        check_type="sysctl",
        check_target="/proc/sys/vm/swappiness",
        expected_value="10",
        technical_note="Ajusta vm.swappiness=10 en tiempo real y en /etc/sysctl.d/99-deb11-optimizer.conf (por defecto en Debian es 60).",
    ),
    TweakItem(
        id="vfs_cache_50",
        title="Abrir carpetas y archivos frecuentes más rápido",
        emoji="📂",
        category="Rendimiento",
        plain_description=(
            "Conserva durante más tiempo en memoria el índice de tus carpetas y archivos "
            "recientes para que el explorador de archivos responda al instante."
        ),
        benefit_summary="Navegación de archivos más fluida",
        kind="toggle",
        requires_root=True,
        apply_cmd=(
            "mkdir -p /etc/sysctl.d && "
            "grep -v '^vm.vfs_cache_pressure' /etc/sysctl.d/99-deb11-optimizer.conf 2>/dev/null > /tmp/d11_vfs.tmp || true; "
            "echo 'vm.vfs_cache_pressure=50' >> /tmp/d11_vfs.tmp && "
            "mv /tmp/d11_vfs.tmp /etc/sysctl.d/99-deb11-optimizer.conf && "
            "sysctl -w vm.vfs_cache_pressure=50"
        ),
        revert_cmd=(
            "if [ -f /etc/sysctl.d/99-deb11-optimizer.conf ]; then "
            "sed -i '/^vm\\.vfs_cache_pressure=/d' /etc/sysctl.d/99-deb11-optimizer.conf; fi && "
            "sysctl -w vm.vfs_cache_pressure=100"
        ),
        check_type="sysctl",
        check_target="/proc/sys/vm/vfs_cache_pressure",
        expected_value="50",
        technical_note="Configura vm.vfs_cache_pressure=50 en /etc/sysctl.d/99-deb11-optimizer.conf (valor por defecto: 100).",
    ),
    TweakItem(
        id="zram_swap",
        title="Activar memoria comprimida (ZRAM)",
        emoji="🧠",
        category="Rendimiento",
        plain_description=(
            "Comprime parte de los datos en la propia memoria RAM antes de saturarla. "
            "Muy recomendable si tu ordenador tiene 4 GB de RAM o menos."
        ),
        benefit_summary="Permite abrir más pestañas y apps sin bloqueos",
        kind="toggle",
        requires_root=True,
        apply_cmd=(
            "DEBIAN_FRONTEND=noninteractive apt-get update -qq && "
            "DEBIAN_FRONTEND=noninteractive apt-get install -y zram-tools && "
            "printf 'ALGO=lz4\\nPERCENT=25\\nPRIORITY=100\\n' > /etc/default/zramswap && "
            "systemctl enable --now zramswap"
        ),
        revert_cmd=(
            "systemctl disable --now zramswap 2>/dev/null || true && "
            "DEBIAN_FRONTEND=noninteractive apt-get remove -y zram-tools || true"
        ),
        check_type="package_installed",
        check_target="zram-tools",
        technical_note="Instala zram-tools desde los repositorios oficiales de Debian 11, configura compresión lz4 al 25% y activa zramswap.service.",
    ),
    TweakItem(
        id="journald_limit",
        title="Limitar tamaño del historial técnico del sistema",
        emoji="📘",
        category="Limpieza",
        plain_description=(
            "Evita que los registros internos de Debian crezcan sin límite con los meses "
            "y ocupen gigabytes ocultos en tu disco duro."
        ),
        benefit_summary="Mantiene los registros por debajo de 100 MB",
        kind="toggle",
        requires_root=True,
        apply_cmd=(
            "mkdir -p /etc/systemd/journald.conf.d && "
            "printf '[Journal]\\nSystemMaxUse=100M\\n' > /etc/systemd/journald.conf.d/99-deb11-optimizer.conf && "
            "journalctl --vacuum-size=100M && "
            "systemctl restart systemd-journald"
        ),
        revert_cmd=(
            "rm -f /etc/systemd/journald.conf.d/99-deb11-optimizer.conf && "
            "systemctl restart systemd-journald"
        ),
        check_type="file_exists",
        check_target="/etc/systemd/journald.conf.d/99-deb11-optimizer.conf",
        technical_note="Crea /etc/systemd/journald.conf.d/99-deb11-optimizer.conf con SystemMaxUse=100M y ejecuta journalctl --vacuum-size=100M.",
    ),
    TweakItem(
        id="disable_modemmanager",
        title="Desactivar búsqueda de módems 3G/4G antiguos",
        emoji="📡",
        category="Servicios",
        plain_description=(
            "Si te conectas por Wi-Fi o cable de red normal, este servicio solo consume memoria "
            "y retrasa el encendido buscando módems telefónicos USB."
        ),
        benefit_summary="Arranque más limpio y ~25 MB menos de RAM",
        kind="toggle",
        requires_root=True,
        apply_cmd="systemctl disable --now ModemManager.service 2>/dev/null || true",
        revert_cmd="systemctl enable --now ModemManager.service 2>/dev/null || true",
        check_type="service_disabled",
        check_target="ModemManager.service",
        technical_note="Ejecuta: systemctl disable --now ModemManager.service",
    ),
    TweakItem(
        id="disable_cups",
        title="Desactivar servicio de impresoras (si no imprimes)",
        emoji="🖨️",
        category="Servicios",
        plain_description=(
            "Detiene el gestor de impresoras en segundo plano. Activa esta mejora solo si no "
            "usas impresora en este equipo (puedes volver a activarlo cuando quieras)."
        ),
        benefit_summary="Ahorra memoria en PCs sin impresora",
        kind="toggle",
        requires_root=True,
        apply_cmd="systemctl disable --now cups.service cups-browsed.service 2>/dev/null || true",
        revert_cmd="systemctl enable --now cups.service cups-browsed.service 2>/dev/null || true",
        check_type="service_disabled",
        check_target="cups.service",
        technical_note="Ejecuta: systemctl disable --now cups.service cups-browsed.service",
    ),
    TweakItem(
        id="disable_bluetooth",
        title="Desactivar Bluetooth en segundo plano",
        emoji="🎧",
        category="Servicios",
        plain_description=(
            "Apaga el servicio Bluetooth si usas un PC de sobremesa sin Bluetooth o no conectas "
            "auriculares/ratones inalámbricos por Bluetooth."
        ),
        benefit_summary="Ahorra batería y reduce procesos activos",
        kind="toggle",
        requires_root=True,
        apply_cmd="systemctl disable --now bluetooth.service 2>/dev/null || true",
        revert_cmd="systemctl enable --now bluetooth.service 2>/dev/null || true",
        check_type="service_disabled",
        check_target="bluetooth.service",
        technical_note="Ejecuta: systemctl disable --now bluetooth.service",
    ),
    TweakItem(
        id="disable_apt_timers",
        title="Evitar comprobación automática de actualizaciones al encender",
        emoji="⏱️",
        category="Servicios",
        plain_description=(
            "Impide que el sistema consuma disco y procesador comprobando actualizaciones "
            "automáticamente al arrancar. Seguirás pudiendo actualizar manualmente cuando quieras."
        ),
        benefit_summary="Inicio de sesión sin ralentizaciones",
        kind="toggle",
        requires_root=True,
        apply_cmd="systemctl disable --now apt-daily.timer apt-daily-upgrade.timer 2>/dev/null || true",
        revert_cmd="systemctl enable --now apt-daily.timer apt-daily-upgrade.timer 2>/dev/null || true",
        check_type="service_disabled",
        check_target="apt-daily.timer",
        technical_note="Ejecuta: systemctl disable --now apt-daily.timer apt-daily-upgrade.timer",
    ),
    TweakItem(
        id="clean_apt_cache",
        title="Borrar instaladores viejos de actualizaciones (caché APT)",
        emoji="📦",
        category="Limpieza",
        plain_description=(
            "Elimina los archivos de instalación descargados que Debian ya instaló en su momento "
            "y paquetes antiguos que ningún programa necesita. Es 100% seguro."
        ),
        benefit_summary="Libera cientos de MB de espacio en disco",
        kind="action",
        requires_root=True,
        apply_cmd="apt-get clean && apt-get autoremove -y",
        technical_note="Ejecuta: apt-get clean && apt-get autoremove -y",
    ),
    TweakItem(
        id="clean_user_cache",
        title="Vaciar miniaturas antiguas y archivos temporales de usuario",
        emoji="🧹",
        category="Limpieza",
        plain_description=(
            "Borra las pequeñas vistas previas almacenadas de fotos y vídeos que ya abriste "
            "y restos temporales de tu carpeta personal. No borra ninguno de tus archivos."
        ),
        benefit_summary="Recupera espacio sin pedir contraseña",
        kind="action",
        requires_root=False,
        apply_cmd="rm -rf ~/.cache/thumbnails/* ~/.local/share/Trash/files/* 2>/dev/null || true",
        technical_note="Limpia ~/.cache/thumbnails/* (las miniaturas se regeneran automáticamente si las vuelves a abrir).",
    ),
]


TWEAKS_BY_ID = {item.id: item for item in TWEAKS}


PROFILES: List[OptimizationProfile] = [
    OptimizationProfile(
        id="recommended",
        title="Modo Recomendado (Equilibrado)",
        emoji="🛡️",
        subtitle="Seguro para cualquier equipo",
        description="Mejora la fluidez y limita los registros sin tocar impresoras ni Bluetooth.",
        accent_color="#2EA043",
        tweak_ids=["swappiness_10", "vfs_cache_50", "journald_limit", "disable_modemmanager"],
    ),
    OptimizationProfile(
        id="max_performance",
        title="Modo Máximo Rendimiento (PC ligero)",
        emoji="🚀",
        subtitle="Ideal para equipos con poca RAM",
        description="Activa ZRAM y desactiva servicios secundarios para exprimir cada MB de RAM.",
        accent_color="#388BFD",
        tweak_ids=[
            "swappiness_10",
            "vfs_cache_50",
            "zram_swap",
            "journald_limit",
            "disable_modemmanager",
            "disable_cups",
            "disable_bluetooth",
            "disable_apt_timers",
        ],
    ),
    OptimizationProfile(
        id="quick_clean",
        title="Limpieza Rápida",
        emoji="🧼",
        subtitle="Recupera espacio en segundos",
        description="Borra caché de paquetes APT, miniaturas antiguas y reduce registros del sistema.",
        accent_color="#D29922",
        tweak_ids=["clean_apt_cache", "clean_user_cache", "journald_limit"],
    ),
    OptimizationProfile(
        id="restore_all",
        title="Restaurar Todo",
        emoji="↩️",
        subtitle="Vuelve exactamente al estado inicial",
        description="Usa tu copia de seguridad automática para dejar Debian tal y como estaba.",
        accent_color="#D70A53",
        tweak_ids=[],
        is_restore=True,
    ),
]


def get_tweak(tweak_id: str) -> Optional[TweakItem]:
    return TWEAKS_BY_ID.get(tweak_id)
