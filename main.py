import tkinter as tk
import customtkinter as ctk
import subprocess
import os
import psutil
import webbrowser
import sys

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NGINX_EXE = os.path.join(BASE_DIR, "bin", "nginx", "nginx.exe")
PHP_CGI_EXE = os.path.join(BASE_DIR, "bin", "php", "php-cgi.exe")
NODE_EXE = os.path.join(BASE_DIR, "bin", "node", "node.exe")
MARIADB_EXE = os.path.join(BASE_DIR, "bin", "mariadb", "bin", "mysqld.exe")
WWW_DIR = os.path.join(BASE_DIR, "www")
NODE_SERVER = os.path.join(BASE_DIR, "server.js")

class LaragonProClone(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("PyStack Laragon Ultra-Portable")
        self.geometry("720x550")
        self.resizable(False, False)

        self.processes = {"nginx": None, "php": None, "node": None, "mariadb": None}

        self.title_label = ctk.CTkLabel(self, text="PyStack Control Panel Pro", font=ctk.CTkFont(size=22, weight="bold"))
        self.title_label.pack(pady=15)

        self.services_frame = ctk.CTkFrame(self)
        self.services_frame.pack(pady=10, fill="both", expand=True, padx=20)

        self.create_service_row("Nginx Web Server (Puerto 80)", "nginx", 0, self.toggle_nginx)
        self.create_service_row("PHP FastCGI (Puerto 9000)", "php", 1, self.toggle_php)
        self.create_service_row("Node.js Server (Puerto 3000)", "node", 2, self.toggle_node)
        self.create_service_row("MariaDB Database (Puerto 3306)", "mariadb", 3, self.toggle_mariadb)

        self.utils_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.utils_frame.pack(pady=15)

        ctk.CTkButton(self.utils_frame, text="Abrir Localhost (Nginx)", fg_color="green", hover_color="darkgreen", 
                      command=lambda: webbrowser.open("http://localhost")).grid(row=0, column=0, padx=5)
        
        ctk.CTkButton(self.utils_frame, text="Abrir Node.js Web", fg_color="purple", hover_color="#4a148c", 
                      command=lambda: webbrowser.open("http://localhost:3000")).grid(row=0, column=1, padx=5)

        self.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_service_row(self, label_text, service_key, row, command_func):
        lbl = ctk.CTkLabel(self.services_frame, text=label_text, font=ctk.CTkFont(size=13))
        lbl.grid(row=row, column=0, padx=20, pady=15, sticky="w")
        
        status = ctk.CTkLabel(self.services_frame, text="Detenido", text_color="red", font=ctk.CTkFont(weight="bold"))
        status.grid(row=row, column=1, padx=20, pady=15)
        
        btn = ctk.CTkButton(self.services_frame, text="Iniciar", command=command_func)
        btn.grid(row=row, column=2, padx=20, pady=15)
        
        setattr(self, f"{service_key}_status", status)
        setattr(self, f"btn_{service_key}", btn)

    def update_ui_status(self, service_key, running):
        status_lbl = getattr(self, f"{service_key}_status")
        btn = getattr(self, f"btn_{service_key}")
        if running:
            status_lbl.configure(text="Corriendo", text_color="green")
            btn.configure(text="Detener", fg_color="red", hover_color="darkred")
        else:
            status_lbl.configure(text="Detenido", text_color="red")
            btn.configure(text="Iniciar", fg_color=["#3B8ED0", "#1F6AA5"])

    def toggle_nginx(self):
        if not self.processes["nginx"]:
            nginx_dir = os.path.dirname(NGINX_EXE) if os.path.exists(NGINX_EXE) else None
            exe = NGINX_EXE if os.path.exists(NGINX_EXE) else "nginx"
            try:
                self.processes["nginx"] = subprocess.Popen([exe], cwd=nginx_dir, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.update_ui_status("nginx", True)
            except Exception as e: print(e)
        else:
            if os.path.exists(NGINX_EXE):
                subprocess.run([NGINX_EXE, "-s", "stop"], cwd=os.path.dirname(NGINX_EXE))
            self.terminate_process("nginx")
            self.update_ui_status("nginx", False)

    def toggle_php(self):
        if not self.processes["php"]:
            exe = PHP_CGI_EXE if os.path.exists(PHP_CGI_EXE) else "php-cgi"
            try:
                self.processes["php"] = subprocess.Popen([exe, "-b", "127.0.0.1:9000"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.update_ui_status("php", True)
            except Exception as e: print(e)
        else:
            self.terminate_process("php")
            self.update_ui_status("php", False)

    def toggle_node(self):
        if not self.processes["node"]:
            exe = NODE_EXE if os.path.exists(NODE_EXE) else "node"
            try:
                self.processes["node"] = subprocess.Popen([exe, NODE_SERVER], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.update_ui_status("node", True)
            except Exception as e: print(e)
        else:
            self.terminate_process("node")
            self.update_ui_status("node", False)

    def toggle_mariadb(self):
        if not self.processes["mariadb"]:
            exe = MARIADB_EXE if os.path.exists(MARIADB_EXE) else "mysqld"
            try:
                mariadb_dir = os.path.dirname(os.path.dirname(MARIADB_EXE)) if os.path.exists(MARIADB_EXE) else "."
                data_dir = os.path.join(mariadb_dir, "data")
                self.processes["mariadb"] = subprocess.Popen([exe, f"--datadir={data_dir}", "--standalone"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.update_ui_status("mariadb", True)
            except Exception as e: print(e)
        else:
            self.terminate_process("mariadb")
            self.update_ui_status("mariadb", False)

    def terminate_process(self, key):
        process = self.processes[key]
        if process:
            try:
                parent = psutil.Process(process.pid)
                for child in parent.children(recursive=True): child.terminate()
                parent.terminate()
            except: pass
            self.processes[key] = None
        if key == "nginx": os.system("taskkill /f /im nginx.exe >nul 2>&1")
        elif key == "mariadb": os.system("taskkill /f /im mysqld.exe >nul 2>&1")

    def on_closing(self):
        if os.path.exists(NGINX_EXE):
            subprocess.run([NGINX_EXE, "-s", "stop"], cwd=os.path.dirname(NGINX_EXE))
        for key in self.processes.keys(): self.terminate_process(key)
        self.destroy()

if __name__ == "__main__":
    app = LaragonProClone()
    app.mainloop()
