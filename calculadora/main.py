import sys
print("1. Cargando librerías base...")
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QPushButton, QLabel, 
                             QStackedWidget, QLineEdit, QListWidget, QListWidgetItem,
                             QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

print("2. Cargando pyqtgraph (esto a veces falla silenciosamente)...")
import pyqtgraph as pg

print("3. Cargando motor Wolfram...")
try:
    from engine_math import generar_puntos_grafica, ejecutar_en_wolfram, derivar
    MOTOR_WOLFRAM_ACTIVO = True
    print("-> Motor enlazado correctamente.")
except ImportError:
    MOTOR_WOLFRAM_ACTIVO = False
    print("-> Advertencia: No se encontró engine_math.py.")

class MegaCalculadora(QMainWindow):
    def __init__(self):
        super().__init__()
        
        print("4. Construyendo la ventana...")
        self.setFixedSize(800, 480)
        
        # OJO: Comenté esta línea temporalmente para forzar a Linux a mostrar la ventana
        # self.setWindowFlags(Qt.FramelessWindowHint)
        
        self.setStyleSheet("background-color: #F3F4F6; font-family: 'Segoe UI', Arial, sans-serif;")
        
        widget_principal = QWidget()
        layout_principal = QVBoxLayout()
        layout_principal.setContentsMargins(0, 0, 0, 0)
        layout_principal.setSpacing(0)
        
        self.header = self.crear_header()
        layout_principal.addWidget(self.header)
        
        self.stacked_widget = QStackedWidget()
        
        self.pantalla_menu = self.crear_menu_principal()
        self.pantalla_calculo = self.crear_pantalla_calculo()
        self.pantalla_graficos = self.crear_pantalla_graficos()
        
        self.stacked_widget.addWidget(self.pantalla_menu)      
        self.stacked_widget.addWidget(self.pantalla_calculo)   
        self.stacked_widget.addWidget(self.pantalla_graficos)  
        
        layout_principal.addWidget(self.stacked_widget)
        widget_principal.setLayout(layout_principal)
        self.setCentralWidget(widget_principal)
        
        self.stacked_widget.currentChanged.connect(self.actualizar_header)
        self.stacked_widget.setCurrentIndex(0)
        print("5. Interfaz construida con éxito.")

    # --- (El resto de las funciones quedan igual) ---
    def crear_header(self):
        header = QFrame()
        header.setFixedHeight(40)
        header.setStyleSheet("background-color: #FFB733; color: white;") 
        layout = QHBoxLayout()
        layout.setContentsMargins(15, 0, 15, 0)
        
        self.btn_volver = QPushButton("◀ Volver")
        self.btn_volver.setFixedSize(80, 25)
        self.btn_volver.setStyleSheet("background-color: rgba(0,0,0,0.2); border-radius: 5px; font-weight: bold; color: white; border: none;")
        self.btn_volver.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        self.btn_volver.hide()
        
        self.titulo_header = QLabel("MegaOS")
        self.titulo_header.setStyleSheet("font-size: 16px; font-weight: bold; margin-left: 10px;")
        
        bateria = QLabel("100% 🔋")
        bateria.setStyleSheet("font-size: 14px; font-weight: bold;")
        
        layout.addWidget(self.btn_volver)
        layout.addWidget(self.titulo_header)
        layout.addStretch()
        layout.addWidget(bateria)
        header.setLayout(layout)
        return header

    def actualizar_header(self, index):
        if index == 0:
            self.btn_volver.hide()
            self.titulo_header.setText("MegaOS")
        else:
            self.btn_volver.show()
            if index == 1: self.titulo_header.setText("Cálculo Simbólico")
            elif index == 2: self.titulo_header.setText("Gráficador 2D")

    def crear_menu_principal(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        grilla = QGridLayout()
        grilla.setSpacing(30)
        
        estilo_tarjeta = """
            QPushButton { background-color: #FFFFFF; border-radius: 15px; border: 2px solid #E5E7EB; color: #374151; }
            QPushButton:hover { border: 2px solid #FFB733; background-color: #FEF3C7; }
            QPushButton:pressed { background-color: #FDE68A; }
        """
        apps = [
            ("Cálculo\n√x", lambda: self.abrir_app(1, self.input_expresion)),
            ("Gráficos\n📈", lambda: self.abrir_app(2, self.input_grafico)),
            ("Electrónica\n⚡", None), ("Química\n🧪", None),
            ("Probabilidad\n🎲", None), ("Ajustes\n⚙️", None)
        ]
        
        fila, col = 0, 0
        for nombre, funcion in apps:
            btn = QPushButton(nombre)
            btn.setFixedSize(200, 150)
            btn.setStyleSheet(estilo_tarjeta + "font-size: 24px; font-weight: bold;")
            if funcion: btn.clicked.connect(funcion)
            grilla.addWidget(btn, fila, col, alignment=Qt.AlignCenter)
            col += 1
            if col > 2: col, fila = 0, fila + 1
                
        layout.addLayout(grilla)
        widget.setLayout(layout)
        return widget

    def abrir_app(self, indice, input_a_focar):
        self.stacked_widget.setCurrentIndex(indice)
        input_a_focar.setFocus()

    def crear_pantalla_calculo(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.historial = QListWidget()
        self.historial.setStyleSheet("border: none; background-color: #FFFFFF; padding: 10px; font-size: 22px; color: black;")
        
        barra_inferior = QFrame()
        barra_inferior.setFixedHeight(70)
        barra_inferior.setStyleSheet("background-color: #F9FAFB; border-top: 1px solid #E5E7EB;")
        lay_inf = QHBoxLayout(barra_inferior)
        
        self.input_expresion = QLineEdit()
        self.input_expresion.setPlaceholderText("Ej: D[x^2, x]")
        self.input_expresion.setStyleSheet("border: 2px solid #D1D5DB; border-radius: 10px; padding: 5px; font-size: 22px; background: white; color: black;")
        self.input_expresion.returnPressed.connect(self.procesar_calculo)
        
        btn_exe = QPushButton("EXE")
        btn_exe.setFixedSize(80, 50)
        btn_exe.setStyleSheet("background-color: #374151; color: white; border-radius: 10px; font-weight: bold; font-size: 18px;")
        btn_exe.clicked.connect(self.procesar_calculo)
        
        lay_inf.addWidget(self.input_expresion)
        lay_inf.addWidget(btn_exe)
        layout.addWidget(self.historial)
        layout.addWidget(barra_inferior)
        widget.setLayout(layout)
        return widget

    def procesar_calculo(self):
        expresion = self.input_expresion.text().strip()
        if not expresion: return
        item_ent = QListWidgetItem(f"Entrada:  {expresion}")
        item_ent.setForeground(QColor("#6B7280"))
        self.historial.addItem(item_ent)
        if MOTOR_WOLFRAM_ACTIVO:
            resultado = ejecutar_en_wolfram(expresion)
        else:
            resultado = "Motor no activo."
        item_res = QListWidgetItem(f"=  {resultado}")
        item_res.setFont(QFont("Arial", 24, QFont.Bold))
        self.historial.addItem(item_res)
        self.input_expresion.clear()
        self.historial.scrollToBottom()

    def crear_pantalla_graficos(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('w')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        
        # --- NUEVO: Plano Cartesiano (Ejes X e Y en el centro) ---
        # 1. Forzamos la vista inicial para que el (0,0) esté en el medio
        self.plot_widget.setXRange(-10, 10)
        self.plot_widget.setYRange(-10, 10)
        
        # 2. Dibujamos líneas negras continuas para los ejes X e Y
        eje_x = pg.InfiniteLine(pos=0, angle=0, pen=pg.mkPen('k', width=2))
        eje_y = pg.InfiniteLine(pos=0, angle=90, pen=pg.mkPen('k', width=2))
        self.plot_widget.addItem(eje_x)
        self.plot_widget.addItem(eje_y)
        
        # 3. Preparamos el objeto "curva" vacío. Así no tenemos que borrar toda la pantalla
        self.curva = self.plot_widget.plot(pen=pg.mkPen(color='#3B82F6', width=3))
        # ---------------------------------------------------------
        
        barra_inferior = QFrame()
        barra_inferior.setFixedHeight(70)
        barra_inferior.setStyleSheet("background-color: #F9FAFB; border-top: 1px solid #E5E7EB;")
        lay_inf = QHBoxLayout(barra_inferior)
        
        label = QLabel("f(x) =")
        label.setStyleSheet("font-size: 22px; font-weight: bold; color: #374151;")
        
        self.input_grafico = QLineEdit()
        self.input_grafico.setPlaceholderText("Ej: Sin[x] o x^2")
        self.input_grafico.setStyleSheet("border: 2px solid #D1D5DB; border-radius: 10px; padding: 5px; font-size: 22px; background: white; color: black;")
        self.input_grafico.returnPressed.connect(self.procesar_grafico)
        
        btn_graficar = QPushButton("Graficar")
        btn_graficar.setFixedSize(100, 50)
        btn_graficar.setStyleSheet("background-color: #10B981; color: white; border-radius: 10px; font-weight: bold; font-size: 18px;")
        btn_graficar.clicked.connect(self.procesar_grafico)
        
        lay_inf.addWidget(label)
        lay_inf.addWidget(self.input_grafico)
        lay_inf.addWidget(btn_graficar)
        layout.addWidget(self.plot_widget)
        layout.addWidget(barra_inferior)
        widget.setLayout(layout)
        return widget

    def procesar_grafico(self):
        expresion = self.input_grafico.text().strip()
        if not expresion or not MOTOR_WOLFRAM_ACTIVO: return
        
        # Obtenemos las coordenadas calculadas por Wolfram
        x_vals, y_vals = generar_puntos_grafica(expresion, x_min=-10, x_max=10, puntos=200)
        
        if x_vals and y_vals:
            # En lugar de clear() y crear todo de nuevo, solo "inyectamos" los nuevos datos
            self.curva.setData(x_vals, y_vals)

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()

if __name__ == '__main__':
    print("6. Inicializando aplicación Qt...")
    app = QApplication(sys.argv)
    ventana = MegaCalculadora()
    print("7. Mostrando ventana...")
    ventana.show()
    print("8. Entrando al loop principal. (Si ves esto y no hay ventana, revisa tu barra de tareas o gestor de ventanas)")
    sys.exit(app.exec_())
