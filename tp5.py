import threading
import time
import random
import tkinter as tk

TOTAL_LUGARES = 5
TOTAL_AUTOS = 15
lugares_estacionamiento = [None] * TOTAL_LUGARES 
cola_de_espera = [] 

barrera = threading.Semaphore(TOTAL_LUGARES)
mutex_interfaz = threading.Lock()

def auto(id_auto):
    with mutex_interfaz:
        cola_de_espera.append(id_auto)
        actualizar_interfaz(f"Auto {id_auto} esperando en la barrera...", "orange")

    barrera.acquire()
    with mutex_interfaz:
        if id_auto in cola_de_espera:
            cola_de_espera.remove(id_auto)
        lugar_asignado = -1
        for i in range(TOTAL_LUGARES):
            if lugares_estacionamiento[i] is None:
                lugares_estacionamiento[i] = id_auto
                lugar_asignado = i
                break
        actualizar_interfaz(f"Auto {id_auto} ENTRÓ al estacionamiento", "green")

    time.sleep(random.uniform(12.0, 18.0)) 

    with mutex_interfaz:
        lugares_estacionamiento[lugar_asignado] = None
        actualizar_interfaz(f"Auto {id_auto} SALIÓ (Liberando lugar)", "red")
    time.sleep(2.0)
    barrera.release()

def iniciar_simulacion():
    for i in range(1, TOTAL_AUTOS + 1):
        t = threading.Thread(target=auto, args=(i,), daemon=True)
        t.start()
        time.sleep(random.uniform(1.8, 2.5)) 

def actualizar_interfaz(mensaje, color):
    ventana.after(0, lambda: etiqueta_accion.config(text=mensaje, fg=color))
    ventana.after(0, redibujar_estacionamiento)

def redibujar_estacionamiento():
    canvas.delete("all")
    

    canvas.create_rectangle(0, 0, 600, 300, fill="#222222", outline="")
    canvas.create_line(0, 160, 600, 160, fill="#FFD700", width=4, dash=(15, 10))

    for i in range(TOTAL_LUGARES):
        x0 = 40 + i * 110
        y0 = 20
        x1 = x0 + 90
        y1 = 120
        
        id_auto = lugares_estacionamiento[i]
        if id_auto is not None:
            canvas.create_rectangle(x0, y0, x1, y1, fill="#5c1a1a", outline="#ff4d4d", width=3)
            canvas.create_text(x0 + 45, y0 + 40, text="🚗", font=("Segoe UI Emoji", 40))
            canvas.create_text(x0 + 45, y0 + 85, text=f"Auto {id_auto}", font=("Arial", 10, "bold"), fill="white")
        else:
            canvas.create_rectangle(x0, y0, x1, y1, fill="#1a401a", outline="#00ff00", width=3, dash=(5, 5))
            canvas.create_text(x0 + 45, y0 + 45, text="🅿️", font=("Segoe UI Emoji", 30))
            canvas.create_text(x0 + 45, y0 + 85, text="LIBRE", font=("Arial", 9, "bold"), fill="#00ff00")

    canvas.create_text(10, 190, text="COLA DE ESPERA (Hilos bloqueados / Autos en fila):", 
                       font=("Arial", 11, "bold"), fill="orange", anchor="w")
    
    for idx, id_espera in enumerate(cola_de_espera):
        ex = 40 + idx * 55
        ey = 230 
        canvas.create_text(ex, ey, text="🚗", font=("Segoe UI Emoji", 25))
        canvas.create_text(ex, ey + 30, text=f"A-{id_espera}", font=("Arial", 8, "bold"), fill="orange")
ventana = tk.Tk()
ventana.title("TP 4 y 5 - Gabriel Avendaño - Estacionamiento Concurrente")
ventana.geometry("600x380")

tk.Label(ventana, text="Estacionamiento con Semáforos", font=("Arial", 16, "bold")).pack(pady=5)
etiqueta_accion = tk.Label(ventana, text="Iniciando...", font=("Arial", 12, "bold"))
etiqueta_accion.pack()

canvas = tk.Canvas(ventana, width=600, height=280, highlightthickness=0)
canvas.pack()

threading.Thread(target=iniciar_simulacion, daemon=True).start()
ventana.mainloop()