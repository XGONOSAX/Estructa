import tkinter as tk
from tkinter import ttk

def pedir_clave():
    root=tk.Tk()
    root.title("Estructa | Conectar Jarvis")
    root.resizable(False,False)
    box=ttk.Frame(root,padding=22)
    box.pack()
    ttk.Label(box,text="Clave de Gemini para Estructa",font=("Segoe UI",13,"bold")).grid(row=0,column=0,columnspan=2,sticky="w")
    value=tk.StringVar()
    field=ttk.Entry(box,textvariable=value,show="*",width=40,font=("Segoe UI",11))
    field.grid(row=1,column=0,pady=14,padx=(0,10))
    info=ttk.Label(box)
    info.grid(row=2,column=0,sticky="w")
    result=[]
    def update(*args):
        n=len(value.get().strip())
        info.configure(text=f"{n} caracteres · Solo se usa en esta sesión")
        ok.configure(state="normal" if n else "disabled")
    def paste():
        try:
            value.set(root.clipboard_get().strip())
        except tk.TclError:
            info.configure(text="Copia la clave en Google AI Studio y vuelve a pegar.")
        field.focus_set()
    def accept():
        if value.get().strip():
            result.append(value.get().strip())
            root.destroy()
    ttk.Button(box,text="Pegar",command=paste).grid(row=1,column=1)
    ok=ttk.Button(box,text="Conectar",command=accept)
    ok.grid(row=2,column=1)
    value.trace_add("write",update)
    update()
    root.bind("<Return>",lambda e:accept())
    root.after(100,field.focus_force)
    root.mainloop()
    return result[0] if result else ""
