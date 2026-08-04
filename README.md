# Clear CRT - Comando de Limpieza de Terminal con Estética Retro
### by revirado

Un reemplazo personalizado y estético para el comando estándar `clear` en **Debian 13 (Trixie)** (y sistemas Linux compatibles con terminales ANSI). En lugar de limpiar la pantalla de forma instantánea, el script simula el barrido de un haz de luz de alta intensidad al estilo de un tubo de rayos catódicos (CRT), dejando una estela de persistencia fosforescente que borra el texto de manera fluida y limpia.

## Características

* **Sin dependencias externas:** Escrito 100% en Python 3 utilizando exclusivamente la librería estándar (`os`, `sys`, `time`).
* **Posicionamiento Absoluto:** Utiliza secuencias de escape ANSI para sobreescribir celdas individuales en la matriz de la terminal, evitando por completo saltos de línea innecesarios o desplazamientos de scroll (`scrollback`).
* **Adaptabilidad Dinámica:** Consulta las dimensiones de la terminal en tiempo real (`columns` y `rows`), adaptándose perfectamente a cualquier tamaño de ventana o partición.
* **Limpieza Profunda:** Al finalizar la animación, limpia tanto la pantalla activa como el búfer histórico de desplazamiento (`scrollback history`) de la terminal.

---

## Requisitos

* Python 3.x instalado.
* Una terminal compatible con secuencias ANSI (como la terminal por defecto de GNOME, Kitty, Alacritty, Terminator, etc.).

---

## Instalación

1. **Crear o guardar el script:**
   Guarda el código del script de barrido horizontal en un archivo, por ejemplo, `clear_crt.py`.

2. **Otorgar permisos de ejecución:**
   ```bash
   chmod +x clear_crt.py
   bash```


3. **Mover el script a una ruta del $PATH del sistema (requiere privilegios de root):**

   ```bash
   sudo mkdir -p /usr/local/bin
   sudo mv clear_crt.py /usr/local/bin/clear_crt
   bash```


4. **Configurar el alias global en tu shell:**
   Abre tu archivo de configuración (~/.bashrc o ~/.zshrc) y añade el alias para que reemplace al comando nativo clear:

  ```bash
  alias clear="clear_crt"
  bash```

5. **Aplicar los cambios:**

  ```bash
  source ~/.bashrc
  bash```
