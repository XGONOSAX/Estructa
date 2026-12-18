import os, webbrowser
from pathlib import Path
from tkinter import messagebox
from local import Local, ThreadingHTTPServer
from clave import pedir_clave

def estado(texto):
    print(texto,flush=True)
    Path("estado-inicio.txt").write_text(texto,encoding="utf8")

def iniciar():
    fase="abrir el puerto 8766"
    try:
        with ThreadingHTTPServer(("127.0.0.1",8766),Local) as server:
            fase="abrir la ventana de la clave"
            estado("Esperando la clave en la ventana de Estructa.")
            key=pedir_clave()
            if not key:
                estado("Se canceló el ingreso de la clave.")
                return
            os.environ["GOOGLE_API_KEY"]=key
            fase="iniciar la web local"
            estado(f"Web lista. Jarvis conectará con Gemini en la primera consulta. Abre http://127.0.0.1:8766/ y deja esta ventana abierta.")
            try:
                webbrowser.open("http://127.0.0.1:8766/")
            except Exception:
                pass
            server.serve_forever()
    except KeyboardInterrupt:
        estado("Servidor detenido.")
    except Exception as error:
        detalle=str(error).lower()
        motivo=type(error).__name__
        for codigo,texto in [('429','Cuota o límite temporal de Gemini.'),('api_key_invalid','Google rechazó la clave.'),('403','Google denegó el acceso.'),('404','Revisa la disponibilidad del modelo.'),('503','Servicio temporalmente no disponible.'),('timeout','Se agotó el tiempo de conexión.'),('10048','El puerto ya está ocupado.')]:
            if codigo in detalle:
                motivo=texto
                break
        aviso=f"No se pudo {fase}. {motivo}"
        estado(aviso)
        messagebox.showerror("Estructa | Error de inicio",aviso)

if __name__=="__main__":
    iniciar()

