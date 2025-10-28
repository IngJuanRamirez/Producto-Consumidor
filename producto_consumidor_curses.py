import threading
import random
import time
import curses

# ====== Variables Globales y de Configuración ======
CAPACIDAD_BUFFER = 15
buffer = ['-'] * CAPACIDAD_BUFFER
in_index = 0
out_index = 0
programa_en_ejecucion = True

# ====== Semáforos para la Sincronización ======
mutex = threading.Semaphore(1)
empty = threading.Semaphore(CAPACIDAD_BUFFER)
full = threading.Semaphore(0)
# Semáforo para controlar el dibujado en pantalla y evitar condiciones de carrera
screen_lock = threading.Lock()

# ====== Funciones de Dibujado ======
def setup_colors():
    """Inicializa pares de colores para usar en ncurses."""
    curses.start_color()
    curses.init_pair(1, curses.COLOR_MAGENTA, curses.COLOR_BLACK) # Header
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)   # Buffer
    curses.init_pair(3, curses.COLOR_GREEN, curses.COLOR_BLACK)  # Productor
    curses.init_pair(4, curses.COLOR_BLUE, curses.COLOR_BLACK)   # Consumidor
    curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)    # Fail/Alerta
    curses.init_pair(6, curses.COLOR_YELLOW, curses.COLOR_BLACK) # Warning/Info

def imprimir_estado_global(stdscr, estado_productor, estado_consumidor):
    """
    Imprime el estado actual del buffer y de los hilos usando ncurses.
    Esta versión incluye un borrado explícito para evitar artefactos visuales.
    """
    with screen_lock:
        # Usamos clear() para un borrado más completo
        stdscr.clear() # <<< CAMBIO 1

        height, width = stdscr.getmaxyx()

        # ====== DIBUJA EL HEADER (sin cambios) ======
        header_text_1 = "=" * 50
        header_text_2 = "      PROBLEMA DEL PRODUCTOR-CONSUMIDOR"
        stdscr.addstr(0, (width - len(header_text_1)) // 2, header_text_1, curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(1, (width - len(header_text_2)) // 2, header_text_2, curses.color_pair(1) | curses.A_BOLD)
        stdscr.addstr(2, (width - len(header_text_1)) // 2, header_text_1, curses.color_pair(1) | curses.A_BOLD)

        # ====== DIBUJA EL BUFFER ======
        buffer_start_x = (width - (CAPACIDAD_BUFFER * 5)) // 2
        
        # <<< CAMBIO 2: Borrado explícito de las líneas del buffer antes de redibujar >>>
        stdscr.addstr(4, 0, ' ' * (width - 1)) # Limpia la línea de indicadores
        stdscr.addstr(5, 0, ' ' * (width - 1)) # Limpia la línea de contenido
        
        stdscr.addstr(4, buffer_start_x - 8, "Buffer: ", curses.color_pair(2))
        
        # Dibuja los índices P y C
        for i in range(CAPACIDAD_BUFFER):
            x_pos = buffer_start_x + (i * 5)
            if i == in_index and i == out_index:
                stdscr.addstr(4, x_pos, "|P/C|", curses.color_pair(5) | curses.A_BOLD)
            elif i == in_index:
                stdscr.addstr(4, x_pos, "| P |", curses.color_pair(3) | curses.A_BOLD)
            elif i == out_index:
                stdscr.addstr(4, x_pos, "| C |", curses.color_pair(4) | curses.A_BOLD)
            else:
                stdscr.addstr(4, x_pos, "|   |")

        # Dibuja el contenido del buffer
        for i, item in enumerate(buffer):
            x_pos = buffer_start_x + (i * 5)
            color = curses.color_pair(3) if item == '■' else curses.A_NORMAL
            stdscr.addstr(5, x_pos, f"[{item:^3}]", color)

        # Imprime la leyenda de los índices (sin cambios)
        stdscr.addstr(7, buffer_start_x, f"- P: Próxima posición del Productor ({in_index})", curses.color_pair(3))
        stdscr.addstr(8, buffer_start_x, f"- C: Próxima posición del Consumidor ({out_index})", curses.color_pair(4))
        
        # ====== DIBUJA ESTADOS Y FOOTER (sin cambios, el limpiado ya se hizo arriba) ======
        status_start_y = 10
        separator = "-" * 50
        stdscr.addstr(status_start_y, (width - len(separator)) // 2, separator, curses.color_pair(6))
        
        prod_label = "Productor: "
        cons_label = "Consumidor: "
        stdscr.addstr(status_start_y + 1, (width - len(separator)) // 2, prod_label, curses.color_pair(3) | curses.A_BOLD)
        stdscr.addstr(estado_productor)
        
        stdscr.addstr(status_start_y + 2, (width - len(separator)) // 2, cons_label, curses.color_pair(4) | curses.A_BOLD)
        stdscr.addstr(estado_consumidor)

        stdscr.addstr(status_start_y + 3, (width - len(separator)) // 2, separator, curses.color_pair(6))
        
        footer_text = "Presiona la tecla 'ESC' para terminar el programa."
        stdscr.addstr(height - 2, (width - len(footer_text)) // 2, footer_text, curses.color_pair(6))

        stdscr.refresh()

# ====== Clases del Productor y Consumidor (Modificadas para ncurses) ======
class Productor(threading.Thread):
    def __init__(self, stdscr):
        super().__init__()
        self.stdscr = stdscr
        self.estado = "Iniciando..."

    def run(self):
        global in_index, programa_en_ejecucion, buffer
        while programa_en_ejecucion:
            tiempo_dormido = random.uniform(1, 4)
            self.estado = f"Durmiendo por {tiempo_dormido:.2f} segundos."
            imprimir_estado_global(self.stdscr, self.estado, consumidor.get_estado())
            time.sleep(tiempo_dormido)
            if not programa_en_ejecucion: 
                break

            cantidad_a_producir = random.randint(1, 4)
            self.estado = f"Despertó. Intentando producir {cantidad_a_producir} elementos."
            imprimir_estado_global(self.stdscr, self.estado, consumidor.get_estado())
            time.sleep(1)
            
            for _ in range(cantidad_a_producir):
                if not programa_en_ejecucion:
                    break
                
                self.estado = "Intentando ingresar al contenedor (esperando espacio...)"
                imprimir_estado_global(self.stdscr, self.estado, consumidor.get_estado())
                empty.acquire()
                mutex.acquire()

                self.estado = "Dentro del contenedor, produciendo..."
                imprimir_estado_global(self.stdscr, self.estado, consumidor.get_estado())
                buffer[in_index] = '■'
                in_index = (in_index + 1) % CAPACIDAD_BUFFER
                time.sleep(random.uniform(0.5, 1.5))

                mutex.release()
                full.release()
                
                self.estado = "Produjo un elemento y salió del contenedor."
                imprimir_estado_global(self.stdscr, self.estado, consumidor.get_estado())
                time.sleep(0.5)

class Consumidor(threading.Thread):
    def __init__(self, stdscr):
        super().__init__()
        self.stdscr = stdscr
        self.estado = "Iniciando..."

    def get_estado(self):
        return self.estado
    
    def run(self):
        global out_index, programa_en_ejecucion, buffer
        while programa_en_ejecucion:
            tiempo_dormido = random.uniform(2, 5)
            self.estado = f"Durmiendo por {tiempo_dormido:.2f} segundos."
            time.sleep(tiempo_dormido) # El productor actualiza la pantalla
            if not programa_en_ejecucion:
                break

            cantidad_a_consumir = random.randint(1, 4)
            self.estado = f"Despertó. Intentando consumir {cantidad_a_consumir} elementos."
            time.sleep(1)

            for _ in range(cantidad_a_consumir):
                if not programa_en_ejecucion:
                    break
                self.estado = "Intentando ingresar al contenedor (esperando producto...)"
                full.acquire()
                mutex.acquire()
                
                self.estado = "Dentro del contenedor, consumiendo..."
                buffer[out_index] = '-'
                out_index = (out_index + 1) % CAPACIDAD_BUFFER
                time.sleep(random.uniform(0.5, 1.5))

                mutex.release()
                empty.release()
                
                self.estado = "Consumió un elemento y salió del contenedor."
                time.sleep(0.5)

# ====== Función Principal que envuelve ncurses ======
def main(stdscr):
    global programa_en_ejecucion, productor, consumidor
    
    # Configuración inicial de ncurses
    curses.curs_set(0) # Oculta el cursor
    stdscr.nodelay(True) # Hace que getch() no sea bloqueante
    setup_colors()

    # Crea e inicia los hilos, pasando el objeto stdscr
    productor = Productor(stdscr)
    consumidor = Consumidor(stdscr)
    productor.start()
    consumidor.start()

    while programa_en_ejecucion:
        # Revisa si se presionó una tecla
        key = stdscr.getch()
        if key == 27: # 27 es el código ASCII para la tecla ESC
            programa_en_ejecucion = False
            # Libera los semáforos para que los hilos no se queden bloqueados
            empty.release()
            full.release()
    
        time.sleep(0.03)

    productor.join()
    consumidor.join()

if __name__ == "__main__":
    # curses.wrapper se encarga de inicializar y restaurar la terminal
    curses.wrapper(main)
    print("Programa finalizado.")