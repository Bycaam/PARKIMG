
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import sqlite3
import datetime
import math
import os
import pandas as pd
from barcode import Code128
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw


# ==========================================
# CONSTANTES GLOBALES
# ==========================================
COLORS = {
    'navy': '#1a237e',
    'green': '#2e7d32',
    'light_green': '#2ecc71',
    'red': '#e74c3c',
    'blue': '#3498db',
    'orange': '#e67e22',
    'gold': '#f1c40f',
    'purple': '#9b59b6',
    'light_gray': '#f0f2f5',
    'white': 'white'
}

TARIFAS_DEFAULT = {
    'CARRO': '80',
    'MOTO': '40',
    'BICI': '20',
    'DESC_VIP': '0.20',
    'MIN_COBRO': '30',
    'NOM_NEGOCIO': 'PARKING GOLD',
    'DIRECCION': 'Calle Principal #123',
    'TELEFONO': '555-0199'
}

TIPOS_VEHICULO = ["CARRO", "MOTO", "BICI"]
ROLES = ["EMPLEADO", "ADMIN"]

# ==========================================
# CLASE: GESTOR DE IMPRESIÓN (TICKETS Y REPORTES)
# ==========================================
class TicketManager:
    TEMP_DIR = "temp_tickets"
    
    def __init__(self):
        if not os.path.exists(self.TEMP_DIR):
            os.makedirs(self.TEMP_DIR)
    
    @staticmethod
    def generar_ticket(datos, config, es_salida=False):
        try:
            alto = 950 if es_salida else 750
            img = Image.new('RGB', (400, alto), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            y = 20

            # Encabezado del Negocio
            draw.text((80, y), config.get('NOM_NEGOCIO', 'PARKING '), fill=(0, 0, 0))
            y += 25
            draw.text((100, y), f"Dir: {config.get('DIRECCION', '')}", fill=(0, 0, 0))
            y += 20
            draw.text((120, y), f"Tel: {config.get('TELEFONO', '')}", fill=(0, 0, 0))
            y += 30
            draw.text((40, y), "-" * 45, fill=(0, 0, 0))
            y += 20

            titulo = "FACTURA DE VENTA" if es_salida else "TICKET DE ENTRADA"
            draw.text((110, y), titulo, fill=(0, 0, 0))
            y += 40

            # Datos de la transacción
            for k, v in datos.items():
                draw.text((40, y), f"{k}: {v}", fill=(0, 0, 0))
                y += 30

            draw.text((40, y), "-" * 45, fill=(0, 0, 0))
            y += 20

            # Código de Barras basado en la Placa
            temp_barcode = os.path.join(TicketManager.TEMP_DIR, "temp_barcode")
            codigo = Code128(datos["PLACA"], writer=ImageWriter())
            codigo.save(temp_barcode)
            barcode_img = Image.open(f"{temp_barcode}.png").resize((300, 100))
            img.paste(barcode_img, (50, y))
            y += 130

            # Términos Legales
            draw.text((40, y), "TÉRMINOS Y CONDICIONES:", fill=(0, 0, 0))
            y += 25
            legal = [
                "1. Conserve este ticket para retirar su vehiculo.",
                "2. No nos hacemos responsables por objetos de valor.",
                "3. El pago es por tiempo transcurrido o fraccion.",
                "4. Cobro minimo: 30 minutos.",
                "5. Verifique su vehiculo al retirar."
            ]
            for line in legal:
                draw.text((40, y), line, fill=(0, 0, 0))
                y += 20

            y += 20
            draw.text((120, y), "¡GRACIAS POR SU VISITA!", fill=(0, 0, 0))

            fname = os.path.join(TicketManager.TEMP_DIR, "factura_salida.png" if es_salida else "ticket_entrada.png")
            img.save(fname)
            if os.name == 'nt':
                os.startfile(fname)
            else:
                os.system(f"open {fname}")
        except FileNotFoundError as e:
            messagebox.showerror("Error Ticket", f"Archivo no encontrado: {str(e)}")
        except IOError as e:
            messagebox.showerror("Error Ticket", f"Error de I/O: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error Ticket", f"Error: {str(e)}")

    @staticmethod
    def imprimir_reporte_cierre(datos_cierre, config):
        try:
            alto = 900 + (len(datos_cierre.get('DETALLE', [])) * 30)
            img = Image.new('RGB', (400, alto), color=(255, 255, 255))
            draw = ImageDraw.Draw(img)
            y = 20

            draw.text((80, y), config.get('NOM_NEGOCIO', 'PARKING '), fill=(0, 0, 0))
            y += 25
            draw.text((110, y), "REPORTE DE CIERRE DIARIO", fill=(0, 0, 0))
            y += 40
            draw.text((40, y), f"Fecha: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}", fill=(0, 0, 0))
            y += 30
            draw.text((40, y), "-" * 45, fill=(0, 0, 0))
            y += 20

            draw.text((40, y), f"INGRESOS TOTALES:  ${datos_cierre['INGRESOS']:,.0f}", fill=(0, 0, 0))
            y += 30
            draw.text((40, y), f"GASTOS TOTALES:    ${datos_cierre['GASTOS']:,.0f}", fill=(0, 0, 0))
            y += 30
            draw.text((40, y), f"UTILIDAD NETA:     ${datos_cierre['NETO']:,.0f}", fill=(0, 0, 0))
            y += 40

            draw.text((40, y), "CONTEO DE VEHÍCULOS:", fill=(0, 0, 0))
            y += 30
            for tipo, cantidad in datos_cierre.get('CONTEO', {}).items():
                draw.text((60, y), f"- {tipo}: {cantidad} unidades", fill=(0, 0, 0))
                y += 25
            y += 30

            draw.text((40, y), "DETALLE POR CAJERO:", fill=(0, 0, 0))
            y += 30
            for user, monto in datos_cierre.get('DETALLE', {}).items():
                draw.text((60, y), f"- {user.upper()}: ${monto:,.0f}", fill=(0, 0, 0))
                y += 25

            draw.text((40, y), "-" * 45, fill=(0, 0, 0))
            y += 40
            draw.text((80, y), "FIRMA RESPONSABLE ADMINISTRADOR.", fill=(0, 0, 0))
            y += 60
            draw.text((80, y), "___________________________________", fill=(0, 0, 0))

            fname = os.path.join(TicketManager.TEMP_DIR, "cierre_caja.png")
            img.save(fname)
            if os.name == 'nt':
                os.startfile(fname)
            else:
                os.system(f"open {fname}")
        except FileNotFoundError as e:
            messagebox.showerror("Error Cierre", f"Archivo no encontrado: {str(e)}")
        except KeyError as e:
            messagebox.showerror("Error Cierre", f"Dato faltante: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error Cierre", f"Error: {str(e)}")


# ==========================================
# CLASE: BASE DE DATOS (DataCenter)
# ==========================================
class DataCenter:
    def __init__(self):
        self.db_path = "parking_gold_v8.db"
        self.conn = sqlite3.connect(self.db_path)
        self.cursor = self.conn.cursor()
        self.setup()

    def setup(self):
        self.cursor.execute("CREATE TABLE IF NOT EXISTS usuarios (user TEXT PRIMARY KEY, password TEXT, rol TEXT)")
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS ventas (id INTEGER PRIMARY KEY AUTOINCREMENT, placa TEXT, tipo TEXT, entrada TEXT, salida TEXT, min INTEGER, total REAL, fecha TEXT, cajon TEXT, es_vip INTEGER, cobrado_por TEXT)")
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS gastos (id INTEGER PRIMARY KEY, desc TEXT, monto REAL, fecha TEXT, registrado_por TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS vips (placa TEXT PRIMARY KEY, nombre TEXT)")
        self.cursor.execute(
            "CREATE TABLE IF NOT EXISTS mapa (id TEXT PRIMARY KEY, estado TEXT, placa TEXT, hora TEXT, tipo TEXT)")
        self.cursor.execute("CREATE TABLE IF NOT EXISTS config (clave TEXT PRIMARY KEY, valor TEXT)")

        # Configuración por defecto
        for c, v in TARIFAS_DEFAULT.items():
            self.cursor.execute("INSERT OR IGNORE INTO config VALUES (?,?)", (c, v))
        
        self.cursor.execute("INSERT OR IGNORE INTO usuarios VALUES ('admin', '1234', 'ADMIN')")

        self.cursor.execute("SELECT COUNT(*) FROM mapa")
        if self.cursor.fetchone()[0] == 0:
            for f in range(5):
                for c in range(1, 9):
                    cid = f"{chr(65 + f)}{c:02d}"
                    self.cursor.execute("INSERT INTO mapa VALUES (?, 'LIBRE', '', '', '')", (cid,))
        
        self.conn.commit()

    def get_config(self):
        self.cursor.execute("SELECT clave, valor FROM config")
        return dict(self.cursor.fetchall())
    
    def close(self):
        if self.conn:
            self.conn.close()


# ==========================================
# CLASE: APLICACIÓN PRINCIPAL (ParkingApp)
# ==========================================
class ParkingApp:
    def __init__(self, db):
        self.db = db
        self.usuario_activo = None
        self.rol_activo = None
        self.cajon_actual = None
        self.botones = {}
        self.tarifas = self.db.get_config()
        self.ticket_manager = TicketManager()
        self.login_window = None
        self.main_window = None
        self.login_ui()

    def login_ui(self):
        self.login_window = tk.Tk()
        self.login_window.title("Acceso Sistema")
        self.login_window.geometry("300x350")
        self.login_window.eval('tk::PlaceWindow . center')
        
        tk.Label(self.login_window, text="PARKING GOLD V8", font=("Arial", 12, "bold")).pack(pady=20)
        tk.Label(self.login_window, text="Usuario:").pack()
        
        self.ent_user = tk.Entry(self.login_window)
        self.ent_user.pack(pady=5)
        
        tk.Label(self.login_window, text="Contraseña:").pack()
        self.ent_pass = tk.Entry(self.login_window, show="*")
        self.ent_pass.pack(pady=5)
        
        tk.Button(self.login_window, text="ENTRAR", bg=COLORS['navy'], fg=COLORS['white'], width=15, 
                  command=self.validar_login).pack(pady=20)
        
        self.login_window.mainloop()

    def validar_login(self):
        try:
            usuario = self.ent_user.get().lower().strip()
            password = self.ent_pass.get()
            
            if not usuario or not password:
                messagebox.showwarning("Error", "Usuario y contraseña requeridos")
                return
            
            res = self.db.cursor.execute("SELECT rol FROM usuarios WHERE user=? AND password=?",
                                         (usuario, password)).fetchone()
            
            if res:
                self.usuario_activo = usuario
                self.rol_activo = res[0]
                self.login_window.destroy()
                self.main_ui()
            else:
                messagebox.showerror("Error", "Credenciales incorrectas")
                self.ent_pass.delete(0, tk.END)
        except Exception as e:
            messagebox.showerror("Error Login", f"Error al validar: {str(e)}")

    def main_ui(self):
        self.main_window = tk.Tk()
        self.main_window.title(f"Sistema Parking - Usuario: {self.usuario_activo}")
        self.main_window.state('zoomed')
        self.main_window.protocol("WM_DELETE_WINDOW", self.cerrar_app)

        # Barra de Navegación
        nav = tk.Frame(self.main_window, bg=COLORS['navy'], height=50)
        nav.pack(side="top", fill="x")
        tk.Label(nav, text="PARKING GOLD", fg=COLORS['white'], bg=COLORS['navy'], 
                 font=("Arial", 12, "bold")).pack(side="left", padx=20)

        if self.rol_activo == "ADMIN":
            tk.Button(nav, text="⚙️ CONFIG", bg="#cfd8dc", command=self.ventana_config).pack(side="right", padx=5)
            tk.Button(nav, text="👥 USUARIOS", bg=COLORS['purple'], fg=COLORS['white'], 
                      command=self.ventana_usuarios).pack(side="right", padx=5)
            tk.Button(nav, text="📊 EXCEL", command=self.exportar_excel).pack(side="right", padx=5)
            tk.Button(nav, text="💰 CIERRE", bg=COLORS['gold'], command=self.reporte_contable).pack(side="right", padx=5)

        tk.Button(nav, text="+ GASTO", bg=COLORS['orange'], fg=COLORS['white'], 
                  command=self.ventana_gasto).pack(side="right", padx=5)
        tk.Button(nav, text="+ VIP", bg=COLORS['light_green'], fg=COLORS['white'], 
                  command=self.ventana_vip).pack(side="right", padx=5)

        # Panel de Operación
        cuerpo = tk.Frame(self.main_window, bg=COLORS['light_gray'])
        cuerpo.pack(fill="both", expand=True, padx=20, pady=20)
        
        p_ctrl = tk.LabelFrame(cuerpo, text=" PANEL DE CONTROL ", width=350, bg=COLORS['white'])
        p_ctrl.pack(side="left", fill="y")
        p_ctrl.pack_propagate(False)

        tk.Label(p_ctrl, text="PLACA:", bg=COLORS['white']).pack(pady=(20, 0))
        self.ent_placa = tk.Entry(p_ctrl, font=("Arial", 28), justify="center")
        self.ent_placa.pack(fill="x", padx=20, pady=10)
        
        self.cb_tipo = ttk.Combobox(p_ctrl, values=TIPOS_VEHICULO, font=("Arial", 14), state="readonly")
        self.cb_tipo.current(0)
        self.cb_tipo.pack(fill="x", padx=20, pady=10)
        
        self.lbl_cajon = tk.Label(p_ctrl, text="--", font=("Arial", 60, "bold"), 
                                   fg=COLORS['blue'], bg=COLORS['white'])
        self.lbl_cajon.pack(pady=20)
        
        tk.Button(p_ctrl, text="PROCESAR", bg=COLORS['green'], fg=COLORS['white'], 
                  font=("Arial", 16, "bold"), height=2, command=self.procesar).pack(fill="x", padx=20)

        # Mapa de Cajones
        p_mapa = tk.LabelFrame(cuerpo, text=" MAPA DE CAJONES ")
        p_mapa.pack(side="right", fill="both", expand=True, padx=(20, 0))
        grid = tk.Frame(p_mapa, bg=COLORS['white'])
        grid.pack(expand=True)
        
        for f in range(5):
            for c in range(1, 9):
                cid = f"{chr(65 + f)}{c:02d}"
                btn = tk.Button(grid, text=cid, width=10, height=3, 
                               command=lambda id=cid: self.clic_cajon(id))
                btn.grid(row=f, column=c, padx=2, pady=2)
                self.botones[cid] = btn

        self.actualizar_todo()
        self.main_window.mainloop()

    # --- LÓGICA DE NEGOCIO ---
    def procesar(self):
        placa = self.ent_placa.get().upper().strip()
        if not placa:
            messagebox.showwarning("Error", "Ingrese una placa")
            return
        
        try:
            res = self.db.cursor.execute("SELECT id, hora, tipo FROM mapa WHERE placa=?", (placa,)).fetchone()
            if res:
                self.salida(res[0], placa, res[1], res[2])
            else:
                self.entrada(placa)
        except Exception as e:
            messagebox.showerror("Error Proceso", f"Error: {str(e)}")

    def entrada(self, placa):
        if not self._validar_placa(placa):
            messagebox.showwarning("Error", "Placa inválida")
            return
        
        if not self.cajon_actual:
            messagebox.showwarning("Error", "Seleccione un cajón")
            return
        
        try:
            ahora = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            tipo = self.cb_tipo.get()
            self.db.cursor.execute("UPDATE mapa SET estado='OCUPADO', placa=?, hora=?, tipo=? WHERE id=?",
                                   (placa, ahora, tipo, self.cajon_actual))
            self.db.conn.commit()
            
            TicketManager.generar_ticket(
                {"PLACA": placa, "FECHA": ahora, "CAJON": self.cajon_actual, "TIPO": tipo, "CAJERO": self.usuario_activo},
                self.tarifas)
            
            self.actualizar_todo()
            self.limpiar()
        except Exception as e:
            messagebox.showerror("Error Entrada", f"Error: {str(e)}")

    def salida(self, cid, placa, h_ent, tipo):
        try:
            f_ent = datetime.datetime.strptime(h_ent, "%Y-%m-%d %H:%M:%S")
            ahora = datetime.datetime.now()
            mins = math.ceil((ahora - f_ent).total_seconds() / 60)

            # Aplicación de cobro mínimo
            mins_final = max(mins, int(self.tarifas['MIN_COBRO']))
            tarifa = float(self.tarifas[tipo])
            monto = math.ceil(mins_final * (tarifa / 60))

            vip = self.db.cursor.execute("SELECT 1 FROM vips WHERE placa=?", (placa,)).fetchone()
            desc_vip = float(self.tarifas['DESC_VIP'])
            total = monto * (1 - desc_vip) if vip else monto

            if messagebox.askyesno("Cobro", f"Placa: {placa}\nTiempo: {mins} min (Min aplicado)\nTotal: ${total:,.0f}"):
                self.db.cursor.execute(
                    "INSERT INTO ventas (placa, tipo, entrada, salida, min, total, fecha, cajon, es_vip, cobrado_por) VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (placa, tipo, h_ent, ahora.strftime("%H:%M:%S"), mins, total, ahora.strftime("%Y-%m-%d"), cid,
                     1 if vip else 0, self.usuario_activo))
                self.db.cursor.execute("UPDATE mapa SET estado='LIBRE', placa='', hora='', tipo='' WHERE id=?", (cid,))
                self.db.conn.commit()
                
                TicketManager.generar_ticket(
                    {"PLACA": placa, "ENTRADA": h_ent, "SALIDA": ahora.strftime("%H:%M:%S"), "TIEMPO": f"{mins} min",
                     "TOTAL": f"${total:,.0f}", "CAJERO": self.usuario_activo}, self.tarifas, True)
                
                self.actualizar_todo()
                self.limpiar()
        except ValueError:
            messagebox.showerror("Error Salida", "Formato de hora inválido")
        except Exception as e:
            messagebox.showerror("Error Salida", f"Error: {str(e)}")

    # --- VENTANAS DE ADMINISTRACIÓN ---
    def ventana_config(self):
        v = tk.Toplevel(self.main_window)
        v.title("Configuración Global")
        v.geometry("350x550")
        entradas = {}
        
        for c, val in self.db.get_config().items():
            tk.Label(v, text=f"Ajustar {c}:").pack()
            e = tk.Entry(v, justify="center")
            e.insert(0, val)
            e.pack(pady=2)
            entradas[c] = e

        def guardar_config():
            try:
                for c, ent in entradas.items():
                    self.db.cursor.execute("UPDATE config SET valor=? WHERE clave=?", (ent.get(), c))
                self.db.conn.commit()
                self.tarifas = self.db.get_config()
                v.destroy()
                messagebox.showinfo("Éxito", "Configuración actualizada globalmente")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar: {str(e)}")

        tk.Button(v, text="GUARDAR CAMBIOS", bg=COLORS['green'], fg=COLORS['white'], 
                  pady=10, command=guardar_config).pack(pady=20)

    def ventana_usuarios(self):
        v = tk.Toplevel(self.main_window)
        v.title("Usuarios")
        v.geometry("250x300")
        
        tk.Label(v, text="Nombre:").pack()
        e_usuario = tk.Entry(v)
        e_usuario.pack()
        
        tk.Label(v, text="Clave:").pack()
        e_password = tk.Entry(v, show="*")
        e_password.pack()
        
        tk.Label(v, text="Rol:").pack()
        c_rol = ttk.Combobox(v, values=ROLES, state="readonly")
        c_rol.current(0)
        c_rol.pack()

        def guardar_usuario():
            try:
                usuario = e_usuario.get().lower().strip()
                password = e_password.get().strip()
                rol = c_rol.get()
                
                if not usuario or not password:
                    messagebox.showwarning("Error", "Usuario y contraseña requeridos")
                    return
                
                self.db.cursor.execute("INSERT OR REPLACE INTO usuarios VALUES (?,?,?)",
                                       (usuario, password, rol))
                self.db.conn.commit()
                v.destroy()
                messagebox.showinfo("Éxito", "Usuario Guardado")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar usuario: {str(e)}")

        tk.Button(v, text="GUARDAR", command=guardar_usuario).pack(pady=10)

    def reporte_contable(self):
        try:
            f = datetime.datetime.now().strftime("%Y-%m-%d")
            ing = self.db.cursor.execute("SELECT SUM(total) FROM ventas WHERE fecha = ?", (f,)).fetchone()[0] or 0
            gas = self.db.cursor.execute("SELECT SUM(monto) FROM gastos WHERE fecha = ?", (f,)).fetchone()[0] or 0

            conteo = {}
            res_tipos = self.db.cursor.execute("SELECT tipo, COUNT(*) FROM ventas WHERE fecha = ? GROUP BY tipo",
                                               (f,)).fetchall()
            for t, c in res_tipos:
                conteo[t] = c

            detalle_u = {}
            res_u = self.db.cursor.execute(
                "SELECT cobrado_por, SUM(total) FROM ventas WHERE fecha = ? GROUP BY cobrado_por", (f,)).fetchall()
            for u, m in res_u:
                detalle_u[u] = m

            neto = ing - gas
            if messagebox.askyesno("Cierre de Caja",
                                   f"Ingresos: ${ing:,.0f}\nGastos: ${gas:,.0f}\nUtilidad: ${neto:,.0f}\n\n¿Imprimir reporte físico?"):
                TicketManager.imprimir_reporte_cierre(
                    {'INGRESOS': ing, 'GASTOS': gas, 'NETO': neto, 'CONTEO': conteo, 'DETALLE': detalle_u}, self.tarifas)
        except Exception as e:
            messagebox.showerror("Error Cierre", f"Error: {str(e)}")

    # --- AUXILIARES ---
    def exportar_excel(self):
        try:
            mes = datetime.datetime.now().strftime("%Y-%m")
            df = pd.read_sql_query("SELECT * FROM ventas WHERE fecha LIKE ?", self.db.conn, params=(f"{mes}%",))
            ruta = filedialog.asksaveasfilename(defaultextension=".xlsx", initialfile=f"Reporte_{mes}.xlsx")
            if ruta:
                df.to_excel(ruta)
                if os.name == 'nt':
                    os.startfile(ruta)
                else:
                    os.system(f"open {ruta}")
        except Exception as e:
            messagebox.showerror("Error Excel", f"Error al exportar: {str(e)}")

    def ventana_vip(self):
        v = tk.Toplevel(self.main_window)
        v.title("Registro VIP")
        v.geometry("250x180")
        
        tk.Label(v, text="Placa:").pack()
        e_placa = tk.Entry(v)
        e_placa.pack()
        
        tk.Label(v, text="Nombre:").pack()
        e_nombre = tk.Entry(v)
        e_nombre.pack()

        def guardar_vip():
            try:
                placa = e_placa.get().upper().strip()
                nombre = e_nombre.get().upper().strip()
                
                if not placa or not nombre:
                    messagebox.showwarning("Error", "Placa y nombre requeridos")
                    return
                
                if not self._validar_placa(placa):
                    messagebox.showwarning("Error", "Placa inválida")
                    return
                
                self.db.cursor.execute("INSERT OR REPLACE INTO vips VALUES (?,?)", (placa, nombre))
                self.db.conn.commit()
                v.destroy()
                messagebox.showinfo("Éxito", "Cliente VIP Guardado")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar VIP: {str(e)}")

        tk.Button(v, text="GUARDAR", bg=COLORS['light_green'], fg=COLORS['white'], 
                  command=guardar_vip).pack(pady=10)

    def ventana_gasto(self):
        v = tk.Toplevel(self.main_window)
        v.title("Registrar Gasto")
        v.geometry("250x180")
        
        tk.Label(v, text="Concepto:").pack()
        e_descripcion = tk.Entry(v)
        e_descripcion.pack()
        
        tk.Label(v, text="Monto:").pack()
        e_monto = tk.Entry(v)
        e_monto.pack()

        def guardar_gasto():
            try:
                descripcion = e_descripcion.get().upper().strip()
                monto_str = e_monto.get().strip()
                
                if not descripcion or not monto_str:
                    messagebox.showwarning("Error", "Concepto y monto requeridos")
                    return
                
                monto = float(monto_str)
                if monto <= 0:
                    messagebox.showwarning("Error", "Monto debe ser positivo")
                    return
                
                self.db.cursor.execute("INSERT INTO gastos (desc, monto, fecha, registrado_por) VALUES (?,?,?,?)",
                                       (descripcion, monto, datetime.datetime.now().strftime("%Y-%m-%d"), 
                                        self.usuario_activo))
                self.db.conn.commit()
                v.destroy()
                messagebox.showinfo("Éxito", "Gasto Registrado")
            except ValueError:
                messagebox.showerror("Error", "Monto inválido, ingrese un número")
            except Exception as e:
                messagebox.showerror("Error", f"Error al guardar gasto: {str(e)}")

        tk.Button(v, text="GUARDAR", bg=COLORS['orange'], fg=COLORS['white'], 
                  command=guardar_gasto).pack(pady=10)

    def clic_cajon(self, cid):
        if self.cajon_actual:
            self.refrescar_boton(self.cajon_actual)
        
        self.cajon_actual = cid
        self.lbl_cajon.config(text=cid)
        self.botones[cid].config(bg=COLORS['blue'])
        
        res = self.db.cursor.execute("SELECT placa, tipo FROM mapa WHERE id=?", (cid,)).fetchone()
        if res and res[0]:
            self.ent_placa.delete(0, tk.END)
            self.ent_placa.insert(0, res[0])
            self.cb_tipo.set(res[1])

    def refrescar_boton(self, cid):
        r = self.db.cursor.execute("SELECT estado, placa FROM mapa WHERE id=?", (cid,)).fetchone()
        color = COLORS['red'] if r[0] == 'OCUPADO' else COLORS['light_green']
        texto = f"{cid}\n{r[1]}" if r[1] else f"{cid}\nLIBRE"
        self.botones[cid].config(bg=color, text=texto, fg=COLORS['white'])

    def actualizar_todo(self):
        for cid in self.botones:
            self.refrescar_boton(cid)

    def limpiar(self):
        self.ent_placa.delete(0, tk.END)
        self.cajon_actual = None
        self.lbl_cajon.config(text="--")
    
    def _validar_placa(self, placa):
        """Valida que la placa tenga al menos 3 caracteres"""
        return len(placa) >= 3 and placa.isalnum()
    
    def cerrar_app(self):
        """Cierra la aplicación correctamente"""
        if messagebox.askyesno("Salir", "¿Desea cerrar la aplicación?"):
            self.db.close()
            self.main_window.destroy()


if __name__ == "__main__":
    try:
        db = DataCenter()
        app = ParkingApp(db)
    except Exception as e:
        messagebox.showerror("Error Fatal", f"Error al iniciar aplicación: {str(e)}")
    finally:
        if 'db' in locals():
            db.close()