# Clear CRT - Comando de Limpieza de Terminal con Estética Retro v0.0.3
### by revirado

Un reemplazo personalizado y estético para el comando estándar `clear` en **Debian 13 (Trixie)** (y sistemas Linux compatibles con terminales ANSI). En lugar de limpiar la pantalla de forma instantánea, el script simula el barrido de un haz de luz de alta intensidad al estilo de un tubo de rayos catódicos (CRT), dejando una estela de persistencia fosforescente que borra el texto de manera fluida y limpia.

## Características

* **Sin dependencias externas:** Escrito 100% en Python 3 utilizando exclusivamente la librería estándar (`os`, `sys`, `time`, `argparse`).
* **Posicionamiento Absoluto:** Utiliza secuencias de escape ANSI para sobreescribir celdas individuales en la matriz de la terminal, evitando por completo saltos de línea innecesarios o desplazamientos de scroll (`scrollback`).
* **Adaptabilidad Dinámica:** Consulta las dimensiones de la terminal en tiempo real (`columns` y `rows`), adaptándose perfectamente a cualquier tamaño de ventana o partición.
* **Duración Constante Garantizada:** Independientemente del tamaño de la terminal, el barrido siempre respeta el tiempo configurado. En pantallas muy anchas, el haz avanza con saltos proporcionales (`step`) para mantener la fluidez sin exceder la duración.
* **Rampa de Estela Escalable:** Cada nivel de brillo (`█`, `▓`, `▒`, `░`, ` `) se repite proporcionalmente al ancho de la terminal mediante un factor de escala configurable (`FACTOR_ANCHURA`).
* **Modos de Animación Duales:**
  * **Barrido Diagonal (por defecto):** Una onda luminosa se desplaza en diagonal cruzando el área de la terminal.
  * **Barrido Horizontal / Scanner (opcional):** Una línea vertical se desplaza horizontalmente de izquierda a derecha simulando un escáner clásico.
* **Parámetro Temporal:** Controla la duración del efecto vía `--time` (validado entre un mínimo proporcional y un máximo de 2.0s).
* **Modo Debug:** Flag `--debug` que muestra métricas de rendimiento en tiempo real durante la animación.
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

### Control de duración

```bash
clear_crt --time 1.2        # Barrido de 1.2 segundos
clear_crt -t 0.5            # Barrido rápido de 0.5 segundos
clear_crt -t 5              # Se capa automáticamente al máximo de 2.0s
```

### Modo debug

```bash
clear_crt --debug           # Muestra métricas en la última fila durante la animación
clear_crt -D -t 1.5         # Debug + duración personalizada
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

### Sincronización Basada en Tiempo Real
El script calcula el tiempo objetivo absoluto para cada frame. Si el renderizado de una pantalla grande consume más tiempo de lo esperado, el sistema **no duerme** y recupera el tiempo en el siguiente ciclo, garantizando que la duración total sea exactamente la configurada.

### Avance Proporcional (Step Dinámico)
Para mantener una fluidez perceptible (~20 fps) sin exceder la duración configurada, el script calcula un `step` (salto en celdas por frame) proporcional al tamaño de la terminal. En pantallas enormes, la onda avanza de a saltos en lugar de celda por celda.

### Rampa de Estela Escalable
La estela se construye a partir de proporciones base (`█:1`, `▓:1`, `▒:2`, `░:4`, ` :1`) multiplicadas por un `ANCHO_NIVEL` calculado como `step × FACTOR_ANCHURA`:

* **Pantallas angostas** (`< 80` cols): se usa `ANCHO_NIVEL = 1`, respetando proporciones base exactas.
* **Pantallas anchas**: cada nivel se extiende proporcionalmente, creando una estela visual más ancha y definida.

La indexación es directa por distancia (`rampa[distancia]`), asegurando que cada celda de la terminal corresponda exactamente a un elemento del gradiente.

### Control de Velocidad Proporcional
* **Ancho >= 30 columnas:** Duración fija = la solicitada por `--time` (default 0.8s, máximo 2.0s).
* **Ancho < 30 columnas:** El tiempo se reduce proporcionalmente (`duración = time × (cols / 30)`), haciendo el efecto más natural en terminales muy estrechas.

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
DURACION_POR_DEFECTO = 0.8          # Tiempo por defecto si no se especifica --time
DURACION_MAXIMA = 2.0               # Límite absoluto superior (segundos)
UMBRAL_ANCHO_MINIMO = 30            # A partir de este ancho hacia abajo, el tiempo baja proporcionalmente
ANCHO_MINIMO_ABSOLUTO = 10          # Nunca se calcula una duración para menos de 10 columnas

# --- CONFIGURACIÓN DE RAMPA / GRADIENTE ---
FACTOR_ANCHURA = 0.5                # Multiplicador del step para el grosor del gradiente
                                    # 1.0 = ancho = step, 0.5 = mitad, 2.0 = doble
UMBRAL_ANCHO_RAMPA = 80             # Por debajo de este ancho se usa ANCHO_NIVEL = 1

RAMPA_BASE = [
    ('█', 1),   # núcleo intenso
    ('▓', 1),
    ('▒', 2),   # difuminado medio
    ('░', 4),   # difuminado extenso
    (' ', 1),   # vacío
]
```

---

## Licencia

---

*Desarrollado con nostalgia por los monitores de fósforo verde.*
