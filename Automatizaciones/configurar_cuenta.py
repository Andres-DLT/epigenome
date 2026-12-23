"""Configuración exclusivamente interactiva desde la cuenta de Windows."""
from tkinter import Tk, StringVar, Label, Entry, Button, Frame, messagebox
import webbrowser, acceso

def ventana():
    app=Tk()
    app.title('Laboratorio X1 · Cuenta privada')
    app.configure(bg='white')
    app.resizable(False,False)
    existe=acceso.ARCHIVO.exists()
    color='#153e3d'
    marco=Frame(app,bg='white',padx=30,pady=26)
    marco.pack()
    def titulo(t,size=11,negrita=False):
        Label(marco,text=t,font=('Segoe UI',size,'bold' if negrita else 'normal'),
              fg=color,bg='white',justify='left',wraplength=410).pack(anchor='w')
    titulo('Laboratorio X1',11,True)
    titulo('Cambiar cuenta' if existe else 'Crea tu cuenta privada',19,True)
    titulo('Define tus datos de acceso al panel. Usa una frase exclusiva de 15 a 128 caracteres.')
    entradas=[]
    for i,etiqueta in enumerate(['Usuario','Contraseña','Repite la contraseña']):
        Label(marco,text=etiqueta,font=('Segoe UI',10,'bold'),fg=color,bg='white').pack(anchor='w',pady=(12,3))
        field=Entry(marco,font=('Segoe UI',12),width=40,relief='solid',bd=1,show='•' if i else '')
        field.pack(fill='x',ipady=5)
        entradas.append(field)
    aviso=StringVar()
    Label(marco,textvariable=aviso,fg='#9b2a19',bg='white',wraplength=400,justify='left').pack(pady=7,anchor='w')
    def confirmar(event=None):
        u,p,r=[field.get() for field in entradas]
        if p!=r:return aviso.set('Las contraseñas no coinciden.')
        if existe and not messagebox.askyesno('Reemplazar cuenta','Se sustituirá el acceso anterior y se invalidarán sus sesiones. ¿Continuar?',default='no'):return
        try:acceso.guardar(u.strip(),p,reemplazar=existe)
        except ValueError as err:return aviso.set(str(err))
        except FileExistsError:return aviso.set('La cuenta ya se creó. Cierra la ventana y vuelve a abrirla.')
        except Exception:return aviso.set('No se pudo guardar la cuenta en este perfil de Windows.')
        app.destroy()
        webbrowser.open('http://127.0.0.1:8765/')
    Button(marco,text='Guardar y abrir el panel',font=('Segoe UI',11,'bold'),bg='#006c60',fg='white',
           relief='flat',pady=9,command=confirmar).pack(fill='x')
    app.bind('<Return>',confirmar)
    entradas[0].focus_set()
    app.mainloop()

if __name__=='__main__':ventana()

