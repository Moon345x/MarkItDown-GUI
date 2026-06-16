import customtkinter as ctk
import subprocess
import os
from markitdown import MarkItDown

# Configuración de colores
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class MarkItDownApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("MarkItDown Batch GUI")
        self.minsize(650, 500)
        self.resizable(True, True) # Compatible con Niri

        self.input_files = [] # Lista de rutas de archivos
        self.output_directory = "" # Directorio de salida

        # Contenedor principal
        self.main_container = ctk.CTkFrame(self, fg_color="transparent")
        self.main_container.pack(expand=True, fill="both", padx=20, pady=20)

        # Título
        self.title_label = ctk.CTkLabel(self.main_container, text="Conversor MarkItDown (Lote)", font=ctk.CTkFont(size=24, weight="bold"))
        self.title_label.pack(pady=(0, 15))

        # --- Panel Superior (Controles) ---
        self.controls_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        self.controls_frame.pack(fill="x", pady=5)

        self.btn_add = ctk.CTkButton(self.controls_frame, text="+ Añadir Archivos", command=self.add_files, width=130)
        self.btn_add.pack(side="left", padx=(0, 10))

        self.btn_clear = ctk.CTkButton(self.controls_frame, text="Limpiar Todo", command=self.clear_files, width=100, fg_color="#444444", hover_color="#666666")
        self.btn_clear.pack(side="left", padx=10)

        self.btn_out_dir = ctk.CTkButton(self.controls_frame, text="Carpeta de Salida", command=self.select_output_dir, width=130, fg_color="transparent", border_width=2)
        self.btn_out_dir.pack(side="right", padx=(10, 0))

        self.lbl_out_dir = ctk.CTkLabel(self.controls_frame, text="(Guardar en origen)", text_color="gray")
        self.lbl_out_dir.pack(side="right", padx=10)

        # --- Zona Central (Lista Interactiva) ---
        self.files_frame = ctk.CTkScrollableFrame(self.main_container, corner_radius=10)
        self.files_frame.pack(expand=True, fill="both", pady=15)

        # Diccionario para rastrear los widgets y actualizar su estado
        self.file_cards = {}

        # --- Zona Inferior (Conversión) ---
        self.btn_convert = ctk.CTkButton(self.main_container, text="Convertir Todo a Markdown", command=self.convert_files, height=45, font=ctk.CTkFont(size=16, weight="bold"))
        self.btn_convert.pack(pady=(5, 10))

        self.lbl_status = ctk.CTkLabel(self.main_container, text="Esperando archivos...", font=ctk.CTkFont(size=14), text_color="gray")
        self.lbl_status.pack()

    def add_files(self):
        try:
            # Zenity con soporte para selección múltiple
            result = subprocess.run(
                ["zenity", "--file-selection", "--multiple", "--separator=|", "--title=Seleccionar archivos"],
                capture_output=True, text=True, check=True
            )
            # Zenity devuelve las rutas separadas por el símbolo |
            paths = result.stdout.strip().split("|")
            
            for path in paths:
                if path and path not in self.input_files:
                    self.input_files.append(path)
                    self.create_file_card(path)
                    
            self.lbl_status.configure(text=f"{len(self.input_files)} archivos en cola.", text_color="white")
        except subprocess.CalledProcessError:
            pass # El usuario cerró Zenity

    def create_file_card(self, path):
        nombre_archivo = os.path.basename(path)
        ext = os.path.splitext(nombre_archivo)[1].upper().replace(".", "")
        if not ext: ext = "FILE"

        # Colores dinámicos estilo insignias dependiendo de la extensión
        colores_ext = {"PDF": "#D32F2F", "DOCX": "#1976D2", "XLSX": "#388E3C", "PPTX": "#F57C00", "HTML": "#E65100"}
        color_badge = colores_ext.get(ext, "#757575")

        # Tarjeta (Frame)
        card = ctk.CTkFrame(self.files_frame, corner_radius=8, border_width=1, border_color="#333333")
        card.pack(fill="x", pady=5, padx=5)

        # Insignia (Badge)
        lbl_ext = ctk.CTkLabel(card, text=ext, font=ctk.CTkFont(size=12, weight="bold"), fg_color=color_badge, corner_radius=4, width=45, height=25)
        lbl_ext.pack(side="left", padx=10, pady=10)

        # Nombre del archivo
        lbl_name = ctk.CTkLabel(card, text=nombre_archivo, font=ctk.CTkFont(size=14), anchor="w")
        lbl_name.pack(side="left", padx=10, fill="x", expand=True)

        # Estado individual
        lbl_stat = ctk.CTkLabel(card, text="Pendiente", text_color="gray", width=80)
        lbl_stat.pack(side="right", padx=10)

        # Guardamos la referencia para cambiarla de color durante la conversión
        self.file_cards[path] = {"card": card, "status": lbl_stat}

    def clear_files(self):
        self.input_files.clear()
        self.file_cards.clear()
        for widget in self.files_frame.winfo_children():
            widget.destroy()
        self.lbl_status.configure(text="Lista vaciada.", text_color="gray")

    def select_output_dir(self):
        try:
            # Zenity en modo directorio
            result = subprocess.run(
                ["zenity", "--file-selection", "--directory", "--title=Seleccionar carpeta de destino"],
                capture_output=True, text=True, check=True
            )
            out_dir = result.stdout.strip()
            if out_dir:
                self.output_directory = out_dir
                nombre_carpeta = os.path.basename(out_dir)
                self.lbl_out_dir.configure(text=f"Destino: {nombre_carpeta}")
        except subprocess.CalledProcessError:
            pass

    def convert_files(self):
        if not self.input_files:
            self.lbl_status.configure(text="Error: No hay archivos en la lista.", text_color="#FF5555")
            return

        self.btn_convert.configure(state="disabled")
        self.btn_add.configure(state="disabled")
        self.lbl_status.configure(text="Iniciando procesamiento por lotes...", text_color="#55A0FF")
        self.update() # Forzar refresco de la GUI

        md = MarkItDown()
        exitos = 0

        for path in self.input_files:
            # 1. Actualizar UI a "Procesando"
            self.file_cards[path]["status"].configure(text="Procesando...", text_color="#55A0FF")
            self.file_cards[path]["card"].configure(border_color="#55A0FF")
            self.files_frame._parent_canvas.yview_moveto(1.0) # Autoscroll hacia abajo opcional
            self.update()

            try:
                # 2. Convertir
                result = md.convert(path)

                # 3. Determinar dónde guardar
                base = os.path.splitext(os.path.basename(path))[0]
                if self.output_directory:
                    out_path = os.path.join(self.output_directory, f"{base}.md")
                else:
                    out_dir = os.path.dirname(path)
                    out_path = os.path.join(out_dir, f"{base}.md")

                # 4. Guardar archivo
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(result.text_content)

                # 5. Actualizar UI a "¡Listo!"
                self.file_cards[path]["status"].configure(text="¡Listo!", text_color="#55FF55")
                self.file_cards[path]["card"].configure(border_color="#55FF55")
                exitos += 1

            except Exception as e:
                # Actualizar UI a Error
                self.file_cards[path]["status"].configure(text="Error", text_color="#FF5555")
                self.file_cards[path]["card"].configure(border_color="#FF5555")

            self.update()

        # Restaurar botones
        self.btn_convert.configure(state="normal")
        self.btn_add.configure(state="normal")
        
        if exitos == len(self.input_files):
            self.lbl_status.configure(text="¡Todos los archivos convertidos con éxito!", text_color="#55FF55")
        else:
            self.lbl_status.configure(text=f"Finalizado: {exitos} exitosos, {len(self.input_files)-exitos} errores.", text_color="#F57C00")

if __name__ == "__main__":
    app = MarkItDownApp()
    app.mainloop()
