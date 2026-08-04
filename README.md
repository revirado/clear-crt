# Clear CRT - Comando de Limpieza de Terminal con Estética Retro v0.0.3
### by revirado

Un reemplazo personalizado y estético para el comando estándar `clear` en **Debian 13 (Trixie)** (y sistemas Linux compatibles con terminales ANSI). En lugar de limpiar la pantalla de forma instantánea, el script simula el barrido de un haz de luz de alta intensidad al estilo de un tubo de rayos catódicos (CRT), dejando una estela de persistencia fosforescente que borra el texto de manera fluida y limpia.

## Características

* **Sin dependencias externas:** Escrito 100% en Python 3 utilizando exclusivamente la librería estándar (`os`, `sys`, `time`, `argparse`).
* **Posicionamiento Absoluto:** Utiliza secuencias de escape ANSI para sobreescribir celdas individuales en la matriz de la terminal, evitando por completo saltos de línea innecesarios o desplazamientos de scroll (`scrollback`).
* **Adaptabilidad Dinámica:** Consulta las dimensiones de la terminal en tiempo real (`columns` y `rows`), adaptándose perfectamente a cualquier tamaño de ventana o partición.
* **Control de Velocidad Proporcional:** La duración del barrido es constante e independiente del ancho de la terminal (0.8 segundos por defecto). En terminales ultra estrechas (< 30 columnas), el tiempo se reduce proporcionalmente.
* **Modos de Animación Duales:**
  * **Barrido Diagonal (por defecto):** Una onda luminosa se desplaza en diagonal cruzando el área de la terminal.
  * **Barrido Horizontal / Scanner (opcional):** Una línea vertical se desplaza horizontalmente de izquierda a derecha simulando un escáner clásico.
* **Limpieza Profunda:** Al finalizar la animación, limpia tanto la pantalla activa como el búfer histórico de desplazamiento (`scrollback history`) de la terminal.

---

## Requisitos

* Python 3.x instalado.
* Una terminal compatible con secuencias ANSI (como la terminal por defecto de GNOME, Kitty, Alacritty, Terminator, etc.).

---

## Instalación

### 1. Crear o guardar el script

Guarda el código del script en un archivo, por ejemplo, `clear_crt`.

### 2. Otorgar permisos de ejecución

```bash
chmod +x clear_crt
```

### 3. Mover el script a una ruta del `$PATH`

**Opción A - Instalación global (requiere privilegios de root):**

```bash
sudo mkdir -p /usr/local/bin
sudo mv clear_crt /usr/local/bin/
```

**Opción B - Instalación de usuario (sin privilegios de root):**

```bash
mkdir -p ~/.local/bin
mv clear_crt ~/.local/bin/
```

> **Nota:** Si usas la opción B, asegúrate de que `~/.local/bin` esté en tu `$PATH`. Si no lo está, añade esto a tu `~/.bashrc` o `~/.zshrc`:
> ```bash
> export PATH="$HOME/.local/bin:$PATH"
> ```

### 4. Configurar el alias en tu shell

Abre tu archivo de configuración (`~/.bashrc` o `~/.zshrc`) y añade el alias para que reemplace al comando nativo `clear`:

```bash
alias clear="clear_crt"
```

### 5. Aplicar los cambios

```bash
source ~/.bashrc
# o si usas zsh:
source ~/.zshrc
```

---

## Uso

### Ejecución estándar (Modo Diagonal - por defecto)

```bash
clear
```

### Ejecución alternativa (Modo Horizontal / Scanner)

```bash
clear_crt --horizontal
# o su forma corta:
clear_crt -H
```

### Inversión de modos por defecto

Si deseas que el modo horizontal sea el comportamiento por defecto al escribir `clear`, modifica la bandera interna al inicio del script:

```python
MODO_DIAGONAL_POR_DEFECTO = False
```

Con este cambio, el barrido horizontal será el default y podrás invocar el diagonal con `--diagonal` o `-d`.

---

## Aspectos Técnicos

### Desarrollo Nativo y Ligero
Implementado en Python 3, utilizando exclusivamente la librería estándar (`os`, `sys`, `time`, `argparse`) para garantizar total portabilidad, bajo consumo de recursos y ausencia de dependencias externas.

### Acceso Absoluto por Coordenadas (Matriz Virtual)
Empleando secuencias de escape ANSI (`\033[y;xH`), el script maneja la terminal como una matriz cartesiana, permitiendo posicionar caracteres en cualquier celda (fila, columna).

### Control de Velocidad Proporcional
El script incorpora una lógica de sincronización basada en tiempo real que mantiene una duración total constante e independiente del ancho de la terminal:

* **Ancho >= 30 columnas:** Duración fija de **0.8 segundos**. El barrido se acelera automáticamente en pantallas anchas para mantener este tiempo.
* **Ancho < 30 columnas:** El tiempo se reduce proporcionalmente (`duración = 0.8 * (ancho / 30)`), haciendo el efecto más natural en terminales muy estrechas.

### Efecto Visual de Estela
El barrido utiliza una rampa de caracteres de densidad variable:

```
['█', '▓', '▒', '░', ' ']
```

* Lo que está **por delante** del haz permanece intacto.
* El **núcleo y la estela** sobrescriben y limpian el texto existente en tiempo real.
* La parte **trasera** queda completamente libre de rastro.

### Limpieza Profunda del Búfer
Utiliza secuencias específicas de escape para:
* Restablecer el cursor.
* Ocultarlo durante la animación para evitar parpadeos (`flickering`).
* Borrar por completo el historial de desplazamiento (`scrollback`) al finalizar (`\033[3J\033[2J`), asegurando que la pantalla quede verdaderamente limpia.

---

## Configuración Manual

Al inicio del script encontrarás las siguientes constantes configurables:

```python
# CONFIGURACIÓN MANUAL
MODO_DIAGONAL_POR_DEFECTO = True    # True = diagonal por defecto, False = horizontal por defecto
DURACION_MAXIMA = 0.8               # Tiempo fijo de recorrido en segundos (máximo y objetivo)
UMBRAL_ANCHO_MINIMO = 30            # A partir de este ancho hacia abajo, el tiempo baja proporcionalmente
```

---

## Licencia

---

*Desarrollado con nostalgia por los monitores de fósforo verde.*
