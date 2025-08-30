import os
import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import subprocess
import platform
import string # --- NUEVO --- Importado para obtener el abecedario.

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Gestor de Carpetas de Estudio Jurídico")
        self.geometry("800x600")
        self.configure(bg="white")

        # Establecer el directorio base
        self.base_dir = os.path.join(os.getcwd(), "ARCABUZ")
        os.makedirs(self.base_dir, exist_ok=True)
        os.chdir(self.base_dir)

        self.history = [self.base_dir]
        self.create_main_menu()

    def clear_frame(self):
        """Limpia todos los widgets del frame principal."""
        for widget in self.winfo_children():
            widget.destroy()

    def create_main_menu(self):
        """Crea los 6 botones principales (carpetas abuelo)."""
        self.clear_frame()
        self.title("ARCABUZ - Menú Principal")

        main_frame = tk.Frame(self, bg="white")
        main_frame.pack(expand=True)

        tk.Label(main_frame, text="Seleccione un Fuero", font=("Helvetica", 16, "bold"), bg="white").pack(pady=20)

        carpetas_abuelo = {
            "CIVIL": "lightblue",
            "COMERCIAL": "lightgreen",
            "ADMINISTRATIVO": "plum1",
            "PENAL": "lightcoral",
            "FAMILIA": "lightyellow",
            "OTROS PROCESOS": "sandy brown"
        }

        for nombre in sorted(carpetas_abuelo.keys()):
            color = carpetas_abuelo[nombre]
            path_abuelo = os.path.join(self.base_dir, nombre)
            os.makedirs(path_abuelo, exist_ok=True)
            btn = tk.Button(main_frame, text=nombre, bg=color, font=("Helvetica", 12), width=20, height=3,
                            command=lambda p=path_abuelo: self.view_folder(p))
            btn.pack(pady=10)

        
    def view_folder(self, current_path):
        """Muestra el contenido de una carpeta (padre o hijo)."""
        self.clear_frame()
        self.history.append(current_path)
        os.chdir(current_path)
        
        relative_path = os.path.relpath(current_path, self.base_dir)
        depth = len(relative_path.split(os.sep)) if relative_path != '.' else 0

        self.title(f"Explorando: {os.path.basename(current_path)}")
        
        action_frame = tk.Frame(self, bg="white")
        action_frame.pack(fill="x", pady=10, padx=20)

        tk.Button(action_frame, text="Atrás", command=self.go_back).pack(side="left")

        if depth == 1: # Nivel Padre (dentro de un fuero)
            tk.Button(action_frame, text="Crear Carpeta", command=lambda: self.create_folder(current_path, "padre")).pack(side="right")
            
            # --- MODIFICACIÓN: Contenedor para ambas búsquedas ---
            search_container = tk.Frame(action_frame, bg="white")
            search_container.pack(side="left", padx=20)

            # Búsqueda por nombre completo
            search_by_name_frame = tk.Frame(search_container, bg="white")
            search_by_name_frame.pack(side="left")
            
            tk.Label(search_by_name_frame, text="Buscar por Nombre:", bg="white").pack(side="left")
            self.search_entry = tk.Entry(search_by_name_frame, width=25)
            self.search_entry.pack(side="left", padx=5)
            search_button = tk.Button(search_by_name_frame, text="Buscar", command=lambda: self.search_parent_folder(current_path))
            search_button.pack(side="left")

            # --- NUEVO: Botón para búsqueda por letra inicial ---
            search_by_letter_button = tk.Button(search_container, text="Buscar por Letra", command=lambda: self.search_by_initial_letter(current_path))
            search_by_letter_button.pack(side="left", padx=10)


        elif depth == 2: # Nivel Hijo
             tk.Button(action_frame, text="Crear Subcarpeta", command=lambda: self.create_folder(current_path, "hijo")).pack(side="right")
        elif depth >= 3: # Dentro de Hijo
             tk.Button(action_frame, text="Crear Archivo .doc", command=lambda: self.create_doc_file(current_path)).pack(side="right")

        list_frame = tk.Frame(self, bg="white")
        list_frame.pack(expand=True, fill="both", padx=20, pady=10)
        
        try:
            items = os.listdir(current_path)
        except FileNotFoundError:
            messagebox.showerror("Error", "La carpeta no existe.")
            self.go_back()
            return
            
        if not items:
            tk.Label(list_frame, text="Esta carpeta está vacía.", bg="white").pack(pady=10)
        else:
            for item in sorted(items, key=str.lower):
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path):
                    btn = tk.Button(list_frame, text=f"📁 {item}", anchor="w",
                                    command=lambda p=item_path: self.view_folder(p))
                    btn.pack(fill="x", pady=2)
                else:
                    frame = tk.Frame(list_frame)
                    frame.pack(fill='x', pady=2)
                    lbl = tk.Label(frame, text=f"📄 {item}", anchor="w")
                    lbl.pack(side='left', fill='x', expand=True)
                    
                    if item.lower().endswith((".doc", ".docx", ".pdf", ".png", ".jpg", ".jpeg",".odt")):
                        open_btn = tk.Button(frame, text="Abrir", command=lambda p=item_path: self.open_file(p))
                        open_btn.pack(side='right')

    # --- NUEVO ---
    def search_by_initial_letter(self, current_path):
        """Pide una letra y busca carpetas que comiencen con ella."""
        letter = simpledialog.askstring("Búsqueda por Letra", "Ingrese la primera letra de la carpeta:")
        
        if not letter or len(letter) != 1 or not letter.isalpha():
            messagebox.showwarning("Entrada inválida", "Por favor, ingrese una única letra.")
            return

        matching_folders = []
        try:
            for item in os.listdir(current_path):
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path) and item.lower().startswith(letter.lower()):
                    matching_folders.append(item)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo leer el directorio:\n{e}")
            return

        if not matching_folders:
            messagebox.showinfo("Sin resultados", f"No se encontraron carpetas que comiencen con la letra '{letter.upper()}'.")
        else:
            self.show_letter_search_results(current_path, sorted(matching_folders, key=str.lower), letter)

    # --- NUEVO ---
    def show_letter_search_results(self, current_path, folder_list, letter):
        """Muestra una nueva ventana con la lista de carpetas encontradas."""
        results_window = tk.Toplevel(self)
        results_window.title(f"Carpetas que empiezan con '{letter.upper()}'")
        results_window.geometry("400x300")
        results_window.configure(bg="white")
        
        # Hace que la ventana de resultados sea modal (bloquea la ventana principal)
        results_window.transient(self)
        results_window.grab_set()

        tk.Label(results_window, text="Seleccione una carpeta:", bg="white", font=("Helvetica", 12)).pack(pady=10)

        listbox_frame = tk.Frame(results_window)
        listbox_frame.pack(expand=True, fill="both", padx=10, pady=5)
        
        listbox = tk.Listbox(listbox_frame, font=("Helvetica", 11))
        scrollbar = tk.Scrollbar(listbox_frame, orient="vertical", command=listbox.yview)
        listbox.config(yscrollcommand=scrollbar.set)
        
        scrollbar.pack(side="right", fill="y")
        listbox.pack(side="left", expand=True, fill="both")

        for folder_name in folder_list:
            listbox.insert(tk.END, folder_name)

        def on_select():
            try:
                selected_index = listbox.curselection()[0]
                selected_folder = listbox.get(selected_index)
                full_path = os.path.join(current_path, selected_folder)
                results_window.destroy() # Cierra la ventana de resultados
                self.view_folder(full_path) # Navega a la carpeta seleccionada
            except IndexError:
                messagebox.showwarning("Sin selección", "Por favor, seleccione una carpeta de la lista.", parent=results_window)

        button_frame = tk.Frame(results_window, bg="white")
        button_frame.pack(pady=10)

        open_button = tk.Button(button_frame, text="Abrir Carpeta", command=on_select)
        open_button.pack(side="left", padx=10)

        cancel_button = tk.Button(button_frame, text="Cancelar", command=results_window.destroy)
        cancel_button.pack(side="left", padx=10)

    def search_parent_folder(self, current_path):
        """Busca una carpeta padre por nombre y navega a ella si la encuentra."""
        query = self.search_entry.get().strip()
        if not query:
            messagebox.showwarning("Búsqueda vacía", "Por favor, ingrese un nombre para buscar.")
            return

        try:
            items_in_dir = os.listdir(current_path)
            for item in items_in_dir:
                item_path = os.path.join(current_path, item)
                if os.path.isdir(item_path) and item.lower() == query.lower():
                    self.view_folder(item_path)
                    return 
            
            messagebox.showinfo("Búsqueda", f"No se encontró la carpeta '{query}'.")

        except Exception as e:
            messagebox.showerror("Error", f"Ocurrió un error durante la búsqueda:\n{e}")

    def create_folder(self, parent_path, folder_type):
        """Crea una carpeta padre o hijo."""
        if folder_type == "padre":
            folder_name = simpledialog.askstring("Crear Carpeta Padre", "Ingrese el nombre de la carpeta padre:")
        elif folder_type == "hijo":
            from datetime import datetime
            today = datetime.now().strftime("%Y_%m_%d")
            nombre_base = simpledialog.askstring("Crear Carpeta Hijo", "Ingrese el nombre descriptivo:")
            if nombre_base:
                folder_name = f"{today}_{nombre_base}"
            else:
                folder_name = None
        
        if folder_name:
            try:
                new_path = os.path.join(parent_path, folder_name)
                os.makedirs(new_path)
                self.view_folder(parent_path)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear la carpeta:\n{e}")

    def create_doc_file(self, parent_path):
        """Crea un archivo .doc y pregunta si se desea abrir."""
        file_name = simpledialog.askstring("Crear Archivo", "Ingrese el nombre del archivo (sin extensión .doc):")
        if file_name:
            file_name += ".doc"
            file_path = os.path.join(parent_path, file_name)
            try:
                with open(file_path, 'w') as f:
                    pass
                if messagebox.askyesno("Archivo Creado", f"Se ha creado '{file_name}'.\n¿Desea abrirlo ahora?"):
                    self.open_file(file_path)
                self.view_folder(parent_path)
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo crear el archivo:\n{e}")
    
    def open_file(self, file_path):
        """Abre un archivo con el programa predeterminado del sistema."""
        try:
            if platform.system() == 'Darwin': # macOS
                subprocess.call(('open', file_path))
            elif platform.system() == 'Windows':
                os.startfile(file_path)
            else: # linux
                subprocess.call(('xdg-open', file_path))
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir el archivo:\n{e}")

    def go_back(self):
        """Navega a la carpeta anterior en el historial."""
        if len(self.history) > 1:
            self.history.pop()
            previous_path = self.history[-1]
            if previous_path == self.base_dir:
                self.create_main_menu()
            else:
                self.history.pop() 
                self.view_folder(previous_path)

if __name__ == "__main__":
    app = App()
    app.mainloop()