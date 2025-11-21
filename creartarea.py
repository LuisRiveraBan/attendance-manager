import os
import sys
from datetime import datetime

def crear_tarea(nombre_tarea, frecuencia, hora):
    ruta_python = sys.executable
    ruta_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pruebamarca2.exe")

    comando = f'schtasks /Create /F /TN "{nombre_tarea}" /TR "{ruta_script}" /SC {frecuencia} /ST {hora} /RL HIGHEST'
    
    resultado = os.system(comando)
    if resultado == 0:
        print(f"✅ Tarea '{nombre_tarea}' creada exitosamente para ejecutarse {frecuencia} a las {hora}.")
    else:
        print(f"❌ Error al crear la tarea '{nombre_tarea}'.")

def mostrar_menu():
    print("=== Configurar tarea programada ===")
    print("Selecciona la frecuencia de ejecución:")
    print("1. Diaria")
    print("2. Semanal")
    print("3. Mensual")
    print("4. Anual")

    opcion = input("Opción (1-4): ").strip()
    frecuencias = {"1": "DAILY", "2": "WEEKLY", "3": "MONTHLY", "4": "MONTHLY"}  # Windows no tiene /SC ANNUAL
    frecuencia = frecuencias.get(opcion)

    if not frecuencia:
        print("❌ Opción inválida.")
        return

    hora = input("Introduce la hora en formato HH:MM (24h): ").strip()

    try:
        datetime.strptime(hora, "%H:%M")
    except ValueError:
        print("❌ Formato de hora inválido.")
        return

    crear_tarea("Marcaciones_ZKT", frecuencia, hora)

if __name__ == "__main__":
    mostrar_menu()
