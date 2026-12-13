"""Ejecutor asíncrono en segundo plano con soporte gráfico de pkexec."""

from dataclasses import dataclass
import os
import shutil
import subprocess
import tempfile
from typing import List

from PyQt6.QtCore import QThread, pyqtSignal


@dataclass
class CommandStep:
    label: str
    command: str
    requires_root: bool


class TaskRunnerThread(QThread):
    progress_changed = pyqtSignal(int, str)
    finished_result = pyqtSignal(bool, str)

    def __init__(self, steps: List[CommandStep], clear_backup_on_success: bool = False) -> None:
        super().__init__()
        self.steps = steps
        self.clear_backup_on_success = clear_backup_on_success

    def run(self) -> None:
        if not self.steps:
            self.progress_changed.emit(100, "No había cambios pendientes.")
            self.finished_result.emit(True, "El sistema ya se encuentra en el estado solicitado.")
            return

        user_steps = [s for s in self.steps if not s.requires_root]
        root_steps = [s for s in self.steps if s.requires_root]

        total_phases = len(user_steps) + (1 if root_steps else 0)
        completed = 0

        # 1. Ejecutar tareas de usuario (sin contraseña)
        for step in user_steps:
            pct = int((completed / max(total_phases, 1)) * 90)
            self.progress_changed.emit(pct, step.label)
            res = subprocess.run(["bash", "-c", step.command], capture_output=True, text=True)
            if res.returncode != 0:
                err = res.stderr.strip() or res.stdout.strip() or "Error al ejecutar tarea de usuario."
                self.finished_result.emit(False, f"{step.label}: {err}")
                return
            completed += 1

        # 2. Agrupar tareas de administrador en un único pkexec para pedir la contraseña 1 sola vez
        if root_steps:
            pct = int((completed / max(total_phases, 1)) * 90)
            self.progress_changed.emit(
                pct,
                "Solicitando permiso de administrador (pkexec) para aplicar cambios...",
            )

            pkexec_bin = shutil.which("pkexec")
            if not pkexec_bin:
                self.finished_result.emit(
                    False,
                    "No se encontró 'pkexec' en el sistema. Instala el paquete 'policykit-1'.",
                )
                return

            script_lines = ["#!/bin/bash", "set -e"]
            for idx, step in enumerate(root_steps, start=1):
                safe_label = step.label.replace('"', "'")
                script_lines.append(f'echo "__STEP__:{idx}/{len(root_steps)}:{safe_label}"')
                script_lines.append(step.command)

            script_path = ""
            try:
                with tempfile.NamedTemporaryFile(
                    mode="w", suffix=".sh", prefix="deb11_opt_", delete=False, encoding="utf-8"
                ) as tmp:
                    tmp.write("\n".join(script_lines) + "\n")
                    script_path = tmp.name

                os.chmod(script_path, 0o700)

                process = subprocess.Popen(
                    [pkexec_bin, "bash", script_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                )

                output_lines: List[str] = []
                assert process.stdout is not None
                for raw_line in process.stdout:
                    line = raw_line.strip()
                    if line.startswith("__STEP__:"):
                        parts = line.split(":", 2)
                        if len(parts) == 3:
                            step_info, label = parts[1], parts[2]
                            cur, tot = step_info.split("/")
                            sub_pct = 20 + int((int(cur) / max(int(tot), 1)) * 75)
                            self.progress_changed.emit(sub_pct, label)
                    elif line:
                        output_lines.append(line)

                return_code = process.wait()
                if return_code == 126 or return_code == 127:
                    self.finished_result.emit(
                        False,
                        "Autenticación cancelada o denegada. No se aplicaron cambios de administrador.",
                    )
                    return
                if return_code != 0:
                    tail = "\n".join(output_lines[-6:]) if output_lines else "Error inesperado."
                    self.finished_result.emit(False, f"No se pudieron completar todos los ajustes:\n{tail}")
                    return
            finally:
                if script_path and os.path.exists(script_path):
                    try:
                        os.remove(script_path)
                    except OSError:
                        pass

        self.progress_changed.emit(100, "¡Listo! Cambios aplicados correctamente.")
        self.finished_result.emit(True, "Todos los cambios se aplicaron correctamente.")
