#!/usr/bin/env python3
import os
import sys
import time

def main():
    # 1. Ocultar cursor
    sys.stdout.write("\033[?25l")
    sys.stdout.flush()
    
    try:
        total_cols, total_rows = os.get_terminal_size()
    except OSError:
        total_cols, total_rows = 80, 24

    # Mantenemos tu prueba en la mitad de la pantalla para seguir validando con seguridad, 
    # o puedes cambiarlo a total_cols/total_rows cuando lo veas perfecto.
    cols = total_cols // 2
    rows = total_rows // 2

    # Rampa corregida: El núcleo de alta intensidad al frente, y la estela desvaneciéndose hacia atrás
    # Secuencia visual: ['█', '▓', '▒', '░', ' ']
    rampa = ['█', '▓', '▒', '░', ' ']
    largo_estela = len(rampa)
    
    max_steps = cols + largo_estela
    
    try:
        for t in range(max_steps):
            frame_buffer = []
            
            for y in range(rows):
                for x in range(cols):
                    # Distancia del píxel actual respecto al frente de onda en el paso t
                    # Si 't' avanza hacia la derecha, el haz está en la columna t.
                    d = t - x
                    
                    # Si la celda está dentro del rango de la estela detrás del haz
                    if 0 <= d < largo_estela:
                        caracter = rampa[d]
                        frame_buffer.append(f"\033[{y+1};{x+1}H{caracter}")
                    elif d >= largo_estela:
                        # Zona ya cruzada: dejamos la celda completamente vacía (limpia)
                        frame_buffer.append(f"\033[{y+1};{x+1}H ")
                    # Si d < 0: El haz aún no llega, el texto original del usuario no se toca.

            sys.stdout.write("".join(frame_buffer))
            sys.stdout.flush()
            
            time.sleep(0.03)
            
    finally:
        # Limpieza total nativa del búfer y de la terminal al finalizar
        sys.stdout.write("\033[3J\033[2J\033[H\033[?25h")
        sys.stdout.flush()

if __name__ == "__main__":
    main()
