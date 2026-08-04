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
    DURACION_MAXIMA = 0.8         # Tiempo fijo de recorrido (máximo y objetivo)
    UMBRAL_ANCHO_MINIMO = 30      # A partir de este ancho hacia abajo, el tiempo baja proporcionalmente
    # =========================================================================

    parser = argparse.ArgumentParser(description="Comando clear personalizado con efecto CRT.")
    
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

    rampa = ['█', '▓', '▒', '░', ' ']
    largo_estela = len(rampa)
    
    if usar_diagonal:
        max_steps = cols + rows + largo_estela
    else:
        max_steps = cols + largo_estela

    # --- CÁLCULO DE DURACIÓN REAL ---
    if cols >= UMBRAL_ANCHO_MINIMO:
        duracion_real = DURACION_MAXIMA
    else:
        duracion_real = DURACION_MAXIMA * (cols / UMBRAL_ANCHO_MINIMO)
    # --------------------------------

    try:
        tiempo_inicio = time.time()
        
        for t in range(max_steps):
            frame_buffer = []
            
            for y in range(rows):
                for x in range(cols):
                    if usar_diagonal:
                        d = t - (x + y)
                    else:
                        d = t - x
                    
                    if 0 <= d < largo_estela:
                        caracter = rampa[d]
                        frame_buffer.append(f"\033[{y+1};{x+1}H{caracter}")
                    elif d >= largo_estela:
                        frame_buffer.append(f"\033[{y+1};{x+1}H ")

            sys.stdout.write("".join(frame_buffer))
            sys.stdout.flush()
            
            # --- SINCRONIZACIÓN BASADA EN TIEMPO REAL ---
            # Calculamos cuánto tiempo debería haber transcurrido para este frame
            progreso = (t + 1) / max_steps
            tiempo_objetivo = tiempo_inicio + (duracion_real * progreso)
            
            tiempo_actual = time.time()
            if tiempo_actual < tiempo_objetivo:
                # Solo dormimos si vamos adelante del cronograma
                time.sleep(tiempo_objetivo - tiempo_actual)
            # Si vamos atrás (renderizado lento), no dormimos → seguimos inmediatamente
            # --------------------------------------------
            
    finally:
        sys.stdout.write("\033[3J\033[2J\033[H\033[?25h")
        sys.stdout.flush()

if __name__ == "__main__":
    main()