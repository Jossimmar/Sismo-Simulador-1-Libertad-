import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from scipy.integrate import solve_ivp, cumulative_trapezoid
import matplotlib.pyplot as plt
import matplotlib.animation as animation
import matplotlib.patches as patches

#======================================================================
# CLASE PRINCIPAL DE LA APLICACIÓN CON GUI
#======================================================================
class SimulacionApp:
    def __init__(self, master):
        """Constructor de la clase. Configura la ventana principal."""
        self.master = master
        master.title("Panel de Control de Simulación Sísmica UGL")
        master.geometry("450x350") # Tamaño de la ventana de control

        # --- Crear los widgets (etiquetas, campos de entrada, botón) ---
        self._crear_widgets()

    def _crear_widgets(self):
        """Crea y posiciona todos los elementos de la interfaz."""
        # Usamos un Frame para organizar mejor los elementos
        frame = ttk.Frame(self.master, padding="10")
        frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

        # --- Parámetros de la Estructura ---
        ttk.Label(frame, text="Parámetros de la Estructura", font=("Helvetica", 12, "bold")).grid(column=0, row=0, columnspan=2, pady=5)
        
        ttk.Label(frame, text="Masa (m, kg):").grid(column=0, row=1, sticky=tk.W)
        self.m_entry = ttk.Entry(frame, width=15)
        self.m_entry.grid(column=1, row=1)
        self.m_entry.insert(0, "1000.0") # Valor por defecto

        ttk.Label(frame, text="Rigidez (k, N/m):").grid(column=0, row=2, sticky=tk.W)
        self.k_entry = ttk.Entry(frame, width=15)
        self.k_entry.grid(column=1, row=2)
        self.k_entry.insert(0, "40000.0") # Valor por defecto

        ttk.Label(frame, text="Amortiguamiento (c, Ns/m):").grid(column=0, row=3, sticky=tk.W)
        self.c_entry = ttk.Entry(frame, width=15)
        self.c_entry.grid(column=1, row=3)
        self.c_entry.insert(0, "400.0") # Valor por defecto

        # --- Parámetros del Sismo ---
        ttk.Label(frame, text="Parámetros del Sismo", font=("Helvetica", 12, "bold")).grid(column=0, row=4, columnspan=2, pady=10)
        
        ttk.Label(frame, text="Amplitud Aceleración (m/s²):").grid(column=0, row=5, sticky=tk.W)
        self.amp_entry = ttk.Entry(frame, width=15)
        self.amp_entry.grid(column=1, row=5)
        self.amp_entry.insert(0, "2.5") # Valor por defecto

        ttk.Label(frame, text="Frecuencia Pico (Hz):").grid(column=0, row=6, sticky=tk.W)
        self.freq_entry = ttk.Entry(frame, width=15)
        self.freq_entry.grid(column=1, row=6)
        self.freq_entry.insert(0, "1.0") # Valor por defecto (se ajustará si se deja en blanco)
        
        ttk.Label(frame, text="(dejar en blanco para resonancia)").grid(column=2, row=6, sticky=tk.W, padx=5)


        # --- Botón de Ejecución ---
        self.run_button = ttk.Button(frame, text="Ejecutar Simulación", command=self.ejecutar_simulacion)
        self.run_button.grid(column=0, row=7, columnspan=3, pady=20)

    def ejecutar_simulacion(self):
        """
        Esta función se llama cuando se presiona el botón.
        Lee los valores de la GUI y corre toda la simulación.
        """
        # --- 1. Leer y validar los parámetros desde la GUI ---
        try:
            m = float(self.m_entry.get())
            k = float(self.k_entry.get())
            c = float(self.c_entry.get())
            sismo_amplitude = float(self.amp_entry.get())
            
            # Lógica especial para la frecuencia: si está vacío, usar la frecuencia natural
            freq_str = self.freq_entry.get()
            if not freq_str:
                omega_n = np.sqrt(k / m)
                sismo_peak_frequency = omega_n / (2 * np.pi)
                print(f"Campo de frecuencia vacío. Usando frecuencia natural para resonancia: {sismo_peak_frequency:.2f} Hz")
            else:
                sismo_peak_frequency = float(freq_str)

        except ValueError:
            messagebox.showerror("Error de Entrada", "Por favor, ingrese valores numéricos válidos en todos los campos.")
            return # Detiene la ejecución si hay un error

        # --- 2. El resto del código de simulación (ligeramente adaptado) ---
        
        # Cerrar cualquier ventana de matplotlib anterior
        plt.close('all')
        
        # Parámetros fijos
        H = 5.0
        sismo_peak_time = 1.5
        total_sim_time = 12.0
        dt = 0.02
        
        # Función de Aceleración del Terreno (Onda de Ricker)
        def a_g(t, amp, f_peak, t_peak):
            arg = (np.pi * f_peak * (t - t_peak))**2
            return amp * (1 - 2 * arg) * np.exp(-arg)

        # Preparación de tiempos y valores de sismo
        t_span = (0, total_sim_time)
        t_eval = np.arange(0, total_sim_time + dt, dt)
        a_g_values = a_g(t_eval, sismo_amplitude, sismo_peak_frequency, sismo_peak_time)
        v_g_values = cumulative_trapezoid(a_g_values, t_eval, initial=0)
        x_g_values = cumulative_trapezoid(v_g_values, t_eval, initial=0)

        # Función del sistema de Ecuaciones Diferenciales
        def system_ode_ugl(t, y, m, c, k, t_values, a_g_values):
            x_rel, v_rel = y
            current_a_g = np.interp(t, t_values, a_g_values)
            dxdt_rel = v_rel
            dvdt_rel = (-c * v_rel - k * x_rel - m * current_a_g) / m
            return [dxdt_rel, dvdt_rel]

        # Resolver las Ecuaciones Diferenciales
        initial_conditions_ugl = [0.0, 0.0]
        sol_ugl = solve_ivp(
            system_ode_ugl, t_span, initial_conditions_ugl,
            args=(m, c, k, t_eval, a_g_values), dense_output=True, t_eval=t_eval
        )
        t_sim = sol_ugl.t
        x_rel_sim = sol_ugl.y[0, :]
        x_abs_sim = x_g_values + x_rel_sim

        # --- 3. Configuración de la Animación (idéntica a antes, pero dentro de esta función) ---
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 9), gridspec_kw={'height_ratios': [1, 1]})
        fig.suptitle('Simulación UGL ante Sismo Simple', fontsize=16)

        ax1.set_xlabel("Posición Horizontal (m)"); ax1.set_ylabel("Altura (m)")
        ax1.set_title("Animación de la Varilla con Peso"); ax1.set_aspect('equal', adjustable='box'); ax1.grid(True)
        max_abs_val = max(np.max(np.abs(x_abs_sim)), np.max(np.abs(x_g_values)))
        ax1.set_xlim(-max_abs_val - 1.5, max_abs_val + 1.5); ax1.set_ylim(-1, H + 1.5)
        ax1.plot(0, -0.5, 'v', color='black', markersize=10, label='Referencia Fija (Origen)'); ax1.legend(loc='upper right')

        line_ground, = ax1.plot([], [], 'k-', lw=4, zorder=1)
        base_anchor, = ax1.plot([], [], 'o', color='gray', markersize=10, zorder=3)
        line_rod, = ax1.plot([], [], 'b-', lw=3, zorder=2)
        circle_mass = patches.Circle((0, H), radius=0.5, fc='r', zorder=5)
        ax1.add_patch(circle_mass)
        path_trace, = ax1.plot([], [], 'm-', lw=1.5, alpha=0.7, zorder=4)

        ax2.set_xlabel("Tiempo (s)"); ax2.set_ylabel("Magnitud"); ax2.set_title("Respuestas en el Tiempo"); ax2.grid(True)
        line_disp_rel, = ax2.plot([], [], 'r-', lw=2, label='Desplazamiento Rel. Masa (x_rel)')
        line_disp_g, = ax2.plot([], [], 'b--', lw=1.5, label='Desplazamiento Terreno (x_g)')
        line_accel_g, = ax2.plot([], [], 'k:', lw=1.5, label='Aceleración Terreno (a_g / 10)')
        ax2.legend()
        max_plot_y = max(np.max(np.abs(x_rel_sim)), np.max(np.abs(x_g_values)), np.max(np.abs(a_g_values/10))) * 1.2
        ax2.set_ylim(-max_plot_y, max_plot_y); ax2.set_xlim(0, total_sim_time)

        # Funciones anidadas para la animación
        def init_ugl():
            line_ground.set_data([], []); base_anchor.set_data([], []); line_rod.set_data([], [])
            circle_mass.center = (0, H); path_trace.set_data([], [])
            line_disp_rel.set_data([], []); line_disp_g.set_data([], []); line_accel_g.set_data([], [])
            return line_ground, base_anchor, line_rod, circle_mass, path_trace, line_disp_rel, line_disp_g, line_accel_g

        def update_ugl(frame):
            current_x_g, current_x_abs = x_g_values[frame], x_abs_sim[frame]
            line_ground.set_data([current_x_g - 50, current_x_g + 50], [0, 0])
            base_anchor.set_data([current_x_g], [0])
            line_rod.set_data([current_x_g, current_x_abs], [0, H])
            circle_mass.center = (current_x_abs, H)
            path_trace.set_data(x_abs_sim[:frame+1], np.full(frame+1, H))
            line_disp_rel.set_data(t_sim[:frame+1], x_rel_sim[:frame+1])
            line_disp_g.set_data(t_sim[:frame+1], x_g_values[:frame+1])
            line_accel_g.set_data(t_sim[:frame+1], a_g_values[:frame+1] / 10)
            return line_ground, base_anchor, line_rod, circle_mass, path_trace, line_disp_rel, line_disp_g, line_accel_g

        # Crear y mostrar la animación
        self.ani = animation.FuncAnimation(
            fig, update_ugl, frames=len(t_sim),
            init_func=init_ugl, blit=True, interval=dt*1000
        )
        plt.tight_layout(rect=[0, 0, 1, 0.96])
        plt.show()

#======================================================================
# PUNTO DE ENTRADA PRINCIPAL DEL PROGRAMA
#======================================================================
if __name__ == "__main__":
    # 1. Crear la ventana raíz de tkinter
    root = tk.Tk()
    
    # 2. Crear una instancia de nuestra clase de aplicación
    app = SimulacionApp(root)
    
    # 3. Iniciar el bucle de eventos de la GUI. La ventana esperará interacciones.
    root.mainloop()