# Deb11 Optimizer 🐧

Aplicación de escritorio moderna en **Python + PyQt6** diseñada específicamente para usuarios principiantes en **Debian 11 (Bullseye)**.

Permite mejorar la fluidez, liberar espacio en disco y desactivar servicios innecesarios con **explicaciones claras sin tecnicismos**, **perfiles de 1 clic**, **copia de seguridad automática** y petición gráfica de contraseña mediante `pkexec` únicamente cuando un ajuste requiere permisos de administrador.

## Características principales

- **Dashboard visual en tiempo real**: medidores claros de uso de RAM, espacio libre en disco y estado general (*Óptimo*, *Aceptable*, *Necesita limpieza*, *Memoria muy cargada*).
- **Perfiles de 1 clic**:
  - 🛡️ **Modo Recomendado (Equilibrado)**: mejora la fluidez sin desactivar funciones importantes.
  - 🚀 **Modo Máximo Rendimiento (PC ligero)**: activa memoria comprimida ZRAM y reduce procesos en segundo plano al máximo.
  - 🧼 **Limpieza Rápida**: libera espacio eliminando caché de paquetes APT, miniaturas y registros antiguos.
  - ↩️ **Restaurar Todo**: devuelve el sistema exactamente a su estado original usando la copia automática guardada en `~/.config/deb11-optimizer/backup.json`.
- **Tarjetas fáciles de entender**: cada ajuste explica qué hace y por qué ayuda. Los comandos de terminal permanecen ocultos dentro de **Ver detalles técnicos**.
- **Sin bloqueos**: todos los comandos se ejecutan en segundo plano con una barra de progreso visual.

## Estructura del repositorio

```text
deb11-optimizer/
├── .github/
│   └── workflows/
│       └── appimage.yml       # Compila el .AppImage x86_64 en GitHub Actions
├── assets/
│   └── deb11-optimizer.png    # Icono 256x256 PNG
├── deb11_optimizer/
│   ├── __init__.py
│   ├── backup_manager.py      # Copia de seguridad automática y restauración
│   ├── runner.py              # Hilo asíncrono y agrupación de permisos con pkexec
│   ├── system_info.py         # Lectura de RAM, disco y estado real en Debian 11
│   ├── tweaks.py              # Catálogo de ajustes seguros y perfiles
│   └── ui/
│       ├── main_window.py     # Ventana principal y lógica de interfaz
│       ├── styles.py          # Tema oscuro moderno (QSS)
│       └── widgets.py         # Interruptores animados, medidores y tarjetas
├── AppRun                     # Script de arranque para AppImage
├── deb11-optimizer.desktop    # Lanzador de escritorio Linux
├── main.py                    # Punto de entrada
└── requirements.txt           # Dependencias Python (PyQt6, psutil)
```

## Cómo ejecutarlo localmente en Debian 11

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip policykit-1
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 main.py
```

## Cómo generar el `.AppImage` automáticamente en GitHub

1. Sube esta carpeta a un repositorio de GitHub (`main` o `master`).
2. Entra en la pestaña **Actions** de tu repositorio.
3. El workflow **Build Deb11 Optimizer AppImage** construirá `Deb11-Optimizer-x86_64.AppImage` y lo dejará listo para descargar en **Artifacts**.
4. En Debian 11, dale permisos de ejecución y ábrelo:

```bash
chmod +x Deb11-Optimizer-x86_64.AppImage
./Deb11-Optimizer-x86_64.AppImage
```
