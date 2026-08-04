#!/usr/bin/env python3
import os
import sys
import time
import argparse

def main():
    # =========================================================================
    # CONFIGURACIÓN MANUAL: Puedes cambiar esto si prefieres otro modo por defecto
    # True  -> El modo por defecto es Diagonal
    # False -> El modo por defecto es Horizontal
    MODO_DIAGONAL_POR_DEFECTO = True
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

    # Determinar qué modo usar según la configuración y los argumentos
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

    # Rampa correcta (la misma del script que funcionó: núcleo brillante al frente, estela sutil detrás)
    rampa = ['█', '▓', '▒', '░', ' ']
    largo_estela = len(rampa)
    
    if usar_diagonal:
        max_steps = cols + rows + largo_estela
    else:
        max_steps = cols + largo_estela

    try:
        for t in range(max_steps):
            frame_buffer = []
            
            for y in range(rows):
                for x in range(cols):
                    if usar_diagonal:
                        # Distancia correcta para diagonal
                        d = t - (x + y)
                    else:
                        # Distancia correcta para horizontal (la que funcionó en el test)
                        d = t - x
                    
                    # Si la celda cae dentro de la estela del haz
                    if 0 <= d < largo_estela:
                        caracter = rampa[d]
                        frame_buffer.append(f"\033[{y+1};{x+1}H{caracter}")
                    elif d >= largo_estela:
                        # Zona ya barrida: limpiar por completo la celda
                        frame_buffer.append(f"\033[{y+1};{x+1}H ")
                    # Si d < 0: Delante del haz, el texto original se mantiene intacto.

            sys.stdout.write("".join(frame_buffer))
            sys.stdout.flush()
            
            # Velocidad de animación ajustada a pantalla completa
            time.sleep(0.012)
            
    finally:
        # Limpieza total nativa del búfer, historial de scroll y restaurar cursor
        sys.stdout.write("\033[3J\033[2J\033[H\033[?25h")
        sys.stdout.flush()

if __name__ == "__main__":
    main()