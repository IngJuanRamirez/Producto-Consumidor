# Para los hilos y procesos
import threading
import random
import time
import os
# Para llamar la tecla ESC para salir del programa 
from pynput import keyboard


# ====== Clase para Colores en la Consola ======
class bcolors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'  # Resetea el color
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    # Colores adicionales
    PRODUCER_COLOR = '\033[92m'  # Verde
    CONSUMER_COLOR = '\033[94m'  # Azul
    BUFFER_COLOR = '\033[96m'    # Cian
    INFO_COLOR = '\033[93m'      # Amarillo

# ====== Variables Globales y de Configuración ======
# Tamaño del contenedor del buffer
CAPACIDAD_BUFFER = 15

# Buffer circular compartido entre productor y consumidor
buffer = ['-'] * CAPACIDAD_BUFFER

# Índices para el productor y consumidor
in_index = 0
out_index = 0

# Bandera para controlar la ejecución del programa
programa_en_ejecucion = True

# ====== Semáforos para la Sincronización ======
# Mutex para asegurar el acceso exclusivo al buffer
mutex = threading.Semaphore(1)

# Semáforo que cuenta los espacios vacíos en el buffer
# Inicia con la capacidad total del buffer, ya que al principio está todo vacío.
empty = threading.Semaphore(CAPACIDAD_BUFFER)

# Semáforo que cuenta los espacios llenos en el buffer
# Inicia en 0, ya que al principio no hay ningún elemento.
full = threading.Semaphore(0)


# ====== Funciones de Utilidad ======
def limpiar_consola():
    """Limpia la pantalla de la consola."""
    os.system('cls' if os.name == 'nt' else 'clear')

def imprimir_estado_global(estado_productor, estado_consumidor):
    """Imprime el estado actual del buffer y de los hilos con colores."""
    limpiar_consola()
    print(f"{bcolors.BOLD}{bcolors.HEADER}{'=' * 50}{bcolors.ENDC}")
    print(f"{bcolors.BOLD}{bcolors.HEADER}      PROBLEMA DEL PRODUCTOR-CONSUMIDOR{bcolors.ENDC}")
    print(f"{bcolors.BOLD}{bcolors.HEADER}{'=' * 50}{bcolors.ENDC}")
    
    # Dibuja el buffer con los índices
    print(f"{bcolors.BUFFER_COLOR}Buffer:   {bcolors.ENDC}", end="")
    for i in range(CAPACIDAD_BUFFER):
        if i == in_index and i == out_index:
            print(f"{bcolors.BOLD}{bcolors.FAIL}|P/C|{bcolors.ENDC}", end="")
        elif i == in_index:
            print(f"{bcolors.BOLD}{bcolors.PRODUCER_COLOR}| P |{bcolors.ENDC}", end="")
        elif i == out_index:
            print(f"{bcolors.BOLD}{bcolors.CONSUMER_COLOR}| C |{bcolors.ENDC}", end="")
        else:
            print("|   |", end="")
            
    print("\n          ", end="")
    for item in buffer:
        if item == '■':
            print(f"[{bcolors.PRODUCER_COLOR}{item:^3}{bcolors.ENDC}]", end="")
        else:
            print(f"[{item:^3}]", end="")
            
    print(f"\n\n- {bcolors.PRODUCER_COLOR}P: Próxima posición del Productor ({in_index}){bcolors.ENDC}")
    print(f"- {bcolors.CONSUMER_COLOR}C: Próxima posición del Consumidor ({out_index}){bcolors.ENDC}")
    print(f"{bcolors.INFO_COLOR}{'-' * 50}{bcolors.ENDC}")
    
    # Imprime el estado de los hilos
    print(f"{bcolors.BOLD}{bcolors.PRODUCER_COLOR}Productor:{bcolors.ENDC} {estado_productor}")
    print(f"{bcolors.BOLD}{bcolors.CONSUMER_COLOR}Consumidor:{bcolors.ENDC} {estado_consumidor}")
    print(f"{bcolors.INFO_COLOR}{'-' * 50}{bcolors.ENDC}")
    print(f"{bcolors.WARNING}Presiona la tecla 'ESC' para terminar el programa.{bcolors.ENDC}")

# ====== Clases del Productor y Consumidor ======
class Productor(threading.Thread):
    def run(self):
        global in_index, programa_en_ejecucion, buffer
        estado = "Iniciando..."

        while programa_en_ejecucion:
            # Duerme por un tiempo entre 1 y 4 segundos
            tiempo_dormido = random.uniform(1, 4)
            estado = f"{bcolors.INFO_COLOR}Durmiendo por {tiempo_dormido:.2f} segundos.{bcolors.ENDC}"
            imprimir_estado_global(estado, consumidor.get_estado())
            time.sleep(tiempo_dormido)
            
            if not programa_en_ejecucion:
                break

            # Intenta producir de 1 a 4 elementos
            cantidad_a_producir = random.randint(1, 4)
            estado = f"Despertó. Intentando producir {cantidad_a_producir} elementos."
            imprimir_estado_global(estado, consumidor.get_estado())
            time.sleep(1)
            
            for _ in range(cantidad_a_producir):
                if not programa_en_ejecucion:
                    break
                
                estado = f"{bcolors.WARNING}Intentando ingresar al contenedor (esperando espacio...){bcolors.ENDC}"
                imprimir_estado_global(estado, consumidor.get_estado())

                empty.acquire()
                mutex.acquire()

                # --- Sección Crítica ---
                estado = f"{bcolors.OKGREEN}Dentro del contenedor, produciendo...{bcolors.ENDC}"
                imprimir_estado_global(estado, consumidor.get_estado())
                
                producto = '■'
                buffer[in_index] = producto
                in_index = (in_index + 1) % CAPACIDAD_BUFFER
                
                time.sleep(random.uniform(0.5, 1.5))
                # --- Fin de la Sección Crítica ---

                mutex.release()
                full.release()
                
                estado = "Produjo un elemento y salió del contenedor."
                imprimir_estado_global(estado, consumidor.get_estado())
                time.sleep(0.5)

class Consumidor(threading.Thread):
    def __init__(self):
        super().__init__()
        self.estado = "Iniciando..."

    def get_estado(self):
        return self.estado
    
    def run(self):
        global out_index, programa_en_ejecucion, buffer
        
        while programa_en_ejecucion:
            # Duerme por un tiempo aleatorio
            tiempo_dormido = random.uniform(2, 5)
            self.estado = f"{bcolors.INFO_COLOR}Durmiendo por {tiempo_dormido:.2f} segundos.{bcolors.ENDC}"
            time.sleep(tiempo_dormido)

            if not programa_en_ejecucion:
                break

            # Intenta consumir de 1 a 4 elementos
            cantidad_a_consumir = random.randint(1, 4)
            self.estado = f"Despertó. Intentando consumir {cantidad_a_consumir} elementos."
            time.sleep(1)

            for _ in range(cantidad_a_consumir):
                if not programa_en_ejecucion:
                    break

                self.estado = f"{bcolors.WARNING}Intentando ingresar al contenedor (esperando producto...){bcolors.ENDC}"

                full.acquire()
                mutex.acquire()
                
                # --- Sección Crítica ---
                self.estado = f"{bcolors.OKBLUE}Dentro del contenedor, consumiendo...{bcolors.ENDC}"
                
                buffer[out_index] = '-'
                out_index = (out_index + 1) % CAPACIDAD_BUFFER
                
                time.sleep(random.uniform(0.5, 1.5))
                # --- Fin de la Sección Crítica ---

                mutex.release()
                empty.release()
                
                self.estado = "Consumió un elemento y salió del contenedor."
                time.sleep(0.5)

# ====== Manejo de la Tecla ESC ======
def on_press(key):
    global programa_en_ejecucion
    if key == keyboard.Key.esc:
        print(f"\n\n{bcolors.FAIL}[Se presionó ESC. Terminando hilos...]{bcolors.ENDC}")
        programa_en_ejecucion = False
        empty.release()
        full.release()
        return False

# ====== Función Principal ======
if __name__ == "__main__":
    listener = keyboard.Listener(on_press=on_press)
    listener.start()
    
    productor = Productor()
    consumidor = Consumidor()
    
    productor.start()
    consumidor.start()
    
    productor.join()
    consumidor.join()
    listener.join()
    
    print("Programa finalizado.")