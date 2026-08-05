#!/usr/bin/env python3
import os
import sys
import time
import argparse

def main():
    # =========================================================================
    # CONFIGURACIÓN MANUAL
    MODO_DIAGONAL_POR_DEFECTO = True
    
    # Parámetros de Duración y Umbral
    DURACION_POR_DEFECTO = 0.8
    DURACION_MAXIMA = 2.0
    UMBRAL_ANCHO_MINIMO = 30
    ANCHO_MINIMO_ABSOLUTO = 10

    # --- CONFIGURACIÓN DE RAMPA / GRADIENTE ---
    # FACTOR_ANCHURA: multiplicador del 'step' para determinar el grosor de cada
    # nivel de brillo en la estela.
    #   1.0 = cada nivel base ocupa 'step' celdas de terminal.
    #   0.5 = cada nivel base ocupa la mitad de 'step' celdas (más estrecho).
    #   0.0 o valores bajos = se fuerza a 1 (mínimo una celda por nivel base).
    FACTOR_ANCHURA = 0.1
    
    # A partir de este ancho se aplica la rampa escalada por step.
    # Por debajo de este valor se usa ANCHO_NIVEL = 1 (proporciones base exactas).
    UMBRAL_ANCHO_RAMPA = 80
    
    # Proporciones base de la estela (carácter, repeticiones relativas)
    RAMPA_BASE = [
        ('█', 1),   # núcleo intenso
        ('▓', 2),
        ('▒', 3),   # difuminado medio
        ('░', 4),   # difuminado extenso
        (' ', 1),   # vacío
    ]
    # ------------------------------------------

    # =========================================================================

    DURACION_MINIMA = DURACION_POR_DEFECTO * (ANCHO_MINIMO_ABSOLUTO / UMBRAL_ANCHO_MINIMO)

    parser = argparse.ArgumentParser(description="Comando clear personalizado con efecto CRT.")
    
    parser.add_argument(
        "-t", "--time",
        type=float,
        default=DURACION_POR_DEFECTO,
        help=f"Duración máxima del barrido en segundos (default: {DURACION_POR_DEFECTO}, min: {DURACION_MINIMA:.2f}, max: {DURACION_MAXIMA})."
    )
    
    parser.add_argument(
        "-D", "--debug",
        action="store_true",
        help="Muestra información de rendimiento en pantalla durante la animación."
    )
    
    if MODO_DIAGONAL_POR_DEFECTO:
        parser.add_argument(
            "-H", "--horizontal", 
            action="store_true", 
            help="Cambia al barrido horizontal tipo scanner (por defecto es diagonal)."
        )
    else:
        parser.add_argument(
            "-d", "--diagonal", 
            action="store_true", 
            help="Cambia al barrido diagonal (por defecto es horizontal)."
        )
        
    args = parser.parse_args()

    # --- VALIDACIÓN DEL PARÁMETRO TEMPORAL ---
    duracion_solicitada = args.time
    if duracion_solicitada > DURACION_MAXIMA:
        duracion_solicitada = DURACION_MAXIMA
    elif duracion_solicitada < DURACION_MINIMA:
        duracion_solicitada = DURACION_MINIMA

    if MODO_DIAGONAL_POR_DEFECTO:
        usar_diagonal = not args.horizontal
    else:
        usar_diagonal = args.diagonal

    # Ocultar cursor
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()
    
    try:
        cols, rows = os.get_terminal_size()
    except OSError:
        cols, rows = 80, 24

    # --- CÁLCULO DE STEP (velocidad de avance por frame) ---
    if usar_diagonal:
        max_pos = cols + rows
    else:
        max_pos = cols
    
    fps_minimo = 20
    frames_maximos = max(1, int(duracion_solicitada * fps_minimo))
    step = max(1, (max_pos + frames_maximos - 1) // frames_maximos)
    # -------------------------------------------------------

    # --- CÁLCULO DE ANCHO_NIVEL ---
    if cols < UMBRAL_ANCHO_RAMPA:
        # Pantalla angosta: proporciones base exactas, sin escalar
        ANCHO_NIVEL = 1
    else:
        # Pantalla ancha: escalar por step × factor
        ANCHO_NIVEL = max(1, round(step * FACTOR_ANCHURA))
    # ------------------------------

    # --- CONSTRUCCIÓN DE LA RAMPA ---
    # Cada nivel base se repite exactamente (reps_base × ANCHO_NIVEL) veces.
    # La indexación es directa por distancia: rampa[0] = frente, rampa[1] = +1 celda, etc.
    rampa = []
    for char, reps_base in RAMPA_BASE:
        reps_final = reps_base * ANCHO_NIVEL
        rampa.extend([char] * reps_final)
    
    largo_rampa = len(rampa)
    ancho_estela = largo_rampa  # Ahora el ancho visual es exactamente el largo del array
    # --------------------------------

    # --- DURACIÓN REAL ---
    if cols >= UMBRAL_ANCHO_MINIMO:
        duracion_real = duracion_solicitada
    else:
        ancho_efectivo = max(cols, ANCHO_MINIMO_ABSOLUTO)
        duracion_real = duracion_solicitada * (ancho_efectivo / UMBRAL_ANCHO_MINIMO)

    # --- TOTAL DE FRAMES ---
    max_t = (max_pos + ancho_estela) // step + 2

    # Posición del debug: última fila, columna 1
    debug_row = rows
    debug_col = 1

    try:
        tiempo_inicio = time.time()
        
        for t in range(max_t):
            frame_buffer = []
            
            for y in range(rows):
                for x in range(cols):
                    if usar_diagonal:
                        pos = x + y
                    else:
                        pos = x
                    
                    # Distancia desde el frente de la onda (en celdas de terminal)
                    distancia = (t * step) - pos
                    
                    # Si está dentro de la estela, pinta el carácter correspondiente
                    if 0 <= distancia < ancho_estela:
                        caracter = rampa[distancia]
                        frame_buffer.append(f"\033[{y+1};{x+1}H{caracter}")
                    # Si la onda ya pasó, limpia con espacio
                    elif distancia >= ancho_estela:
                        frame_buffer.append(f"\033[{y+1};{x+1}H ")

            # --- DEBUG AL FINAL DE CADA FRAME (se dibuja encima de todo) ---
            if args.debug:
                elapsed = time.time() - tiempo_inicio
                
                debug_text = (
                    f"DEBUG t:{t:3d}/{max_t} step:{step:2d} ancho_nivel:{ANCHO_NIVEL:2d} "
                    f"rampa:{largo_rampa:3d} estela:{ancho_estela:4d} dur:{duracion_real:.2f}s"
                )
                debug_text = debug_text[:cols-1]
                
                frame_buffer.append(
                    f"\033[{debug_row};{debug_col}H"
                    f"\033[7m{debug_text}\033[0m"
                    f"\033[K"
                )
            # ---------------------------------------------------------------

            sys.stdout.write("".join(frame_buffer))
            sys.stdout.flush()
            
            # --- SINCRONIZACIÓN BASADA EN TIEMPO REAL ---
            progreso = (t + 1) / max_t
            tiempo_objetivo = tiempo_inicio + (duracion_real * progreso)
            
            tiempo_actual = time.time()
            if tiempo_actual < tiempo_objetivo:
                time.sleep(tiempo_objetivo - tiempo_actual)
            
    finally:
        sys.stdout.write("\033[3J\033[2J\033[H\033[?25h")
        sys.stdout.flush()

if __name__ == "__main__":
    main()