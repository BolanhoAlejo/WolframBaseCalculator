import sys
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QGridLayout, QPushButton, QLabel, 
                             QStackedWidget, QLineEdit, QListWidget, QListWidgetItem,
                             QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QColor
import pyqtgraph as pg

try:
    from engine_math import (generar_puntos_grafica, ejecutar_en_wolfram, 
                             obtener_raices, obtener_extremos, 
                             evaluar_en_puntos, calcular_area_definida)
    MOTOR_WOLFRAM_ACTIVO = True
except ImportError:
    MOTOR_WOLFRAM_ACTIVO = False

class MegaCalculadora(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setFixedSize(800, 480)
        self.setWindowFlags(Qt.FramelessWindowHint)
        self.setStyleSheet("background-color: #0D0D0D; color: #D4D4D4; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;")
        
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
        self.pantalla_consola = self.crear_pantalla_consola()
        
        self.stacked_widget.addWidget(self.pantalla_menu)      
        self.stacked_widget.addWidget(self.pantalla_calculo)   
        self.stacked_widget.addWidget(self.pantalla_graficos)  
        self.stacked_widget.addWidget(self.pantalla_consola)   
        
        layout_principal.addWidget(self.stacked_widget)
        widget_principal.setLayout(layout_principal)
        self.setCentralWidget(widget_principal)
        
        self.stacked_widget.currentChanged.connect(self.actualizar_header)
        self.stacked_widget.setCurrentIndex(0)

    def crear_header(self):
        header = QFrame()
        header.setFixedHeight(35)
        header.setStyleSheet("background-color: #1A1A1A; color: #B0B0B0; border-bottom: 1px solid #262626;") 
        layout = QHBoxLayout()
        layout.setContentsMargins(15, 0, 15, 0)
        
        self.btn_volver = QPushButton("◀")
        self.btn_volver.setFixedSize(40, 25)
        self.btn_volver.setStyleSheet("background-color: #262626; border-radius: 4px; font-weight: bold; color: #D4D4D4; border: none;")
        self.btn_volver.clicked.connect(lambda: self.stacked_widget.setCurrentIndex(0))
        self.btn_volver.hide()
        
        self.titulo_header = QLabel("MegaOS")
        self.titulo_header.setStyleSheet("font-size: 14px; font-weight: 500; margin-left: 10px; letter-spacing: 1px;")
        
        bateria = QLabel("100% 🔋")
        bateria.setStyleSheet("font-size: 12px; font-weight: 500;")
        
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
            elif index == 3: self.titulo_header.setText("Consola Wolfram")

    def crear_menu_principal(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(40, 40, 40, 40)
        grilla = QGridLayout()
        grilla.setSpacing(25)
        
        estilo_tarjeta = """
            QPushButton { background-color: #1A1A1A; border-radius: 10px; border: 1px solid #262626; color: #D4D4D4; }
            QPushButton:hover { border: 1px solid #404040; background-color: #202020; }
            QPushButton:pressed { background-color: #262626; }
        """
        apps = [
            ("Cálculo\nƒ(x)", lambda: self.abrir_app(1, self.input_expresion)),
            ("Gráficos\n📈", lambda: self.abrir_app(2, self.input_grafico)),
            ("Consola\n>_", lambda: self.abrir_app(3, self.input_consola)),
            ("Electrónica\nΩ", None), ("Química\n⌬", None),
            ("Ajustes\n⚙", None)
        ]
        
        fila, col = 0, 0
        for nombre, funcion in apps:
            btn = QPushButton(nombre)
            btn.setFixedSize(200, 130)
            btn.setStyleSheet(estilo_tarjeta + "font-size: 18px; font-weight: 300; font-family: 'Cambria', 'Times New Roman', serif;")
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

    def insertar_en_calculo(self, texto, offset_retroceso=0):
        pos = self.input_expresion.cursorPosition()
        texto_actual = self.input_expresion.text()
        nuevo_texto = texto_actual[:pos] + texto + texto_actual[pos:]
        self.input_expresion.setText(nuevo_texto)
        self.input_expresion.setCursorPosition(pos + len(texto) - offset_retroceso)
        self.input_expresion.setFocus()

    def crear_pantalla_calculo(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.historial = QListWidget()
        self.historial.setStyleSheet("border: none; background-color: #0D0D0D; padding: 15px; font-size: 20px; color: #D4D4D4; font-family: 'Cambria Math', 'Times New Roman', serif;")
        
        panel_inferior = QFrame()
        panel_inferior.setStyleSheet("background-color: #141414; border-top: 1px solid #262626;")
        lay_panel = QVBoxLayout(panel_inferior)
        lay_panel.setContentsMargins(10, 10, 10, 10)
        lay_panel.setSpacing(10)
        
        lay_input = QHBoxLayout()
        self.input_expresion = QLineEdit()
        self.input_expresion.setStyleSheet("border: 1px solid #333333; border-radius: 6px; padding: 5px 10px; font-size: 22px; background: #1A1A1A; color: #FFFFFF; font-family: 'Cambria Math', 'Times New Roman', serif;")
        self.input_expresion.returnPressed.connect(self.procesar_calculo)
        
        btn_exe = QPushButton("EXE")
        btn_exe.setFixedSize(70, 40)
        btn_exe.setStyleSheet("background-color: #2D2D2D; color: #FFFFFF; border-radius: 6px; font-weight: bold; font-size: 14px; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;")
        btn_exe.clicked.connect(self.procesar_calculo)
        
        lay_input.addWidget(self.input_expresion)
        lay_input.addWidget(btn_exe)
        
        lay_teclado = QGridLayout()
        lay_teclado.setSpacing(5)
        estilo_tecla = "QPushButton { background-color: #202020; color: #D4D4D4; border-radius: 4px; border: 1px solid #2A2A2A; font-size: 16px; font-family: 'Cambria Math', 'Times New Roman', serif; height: 35px; } QPushButton:pressed { background-color: #333333; }"
        
        teclas = [
            ("d/dx", "D[, x]", 4), ("∫", "Integrate[, x]", 4), ("lim", "Limit[, x -> 0]", 8), ("Σ", "Sum[, {i, 1, n}]", 11), ("Solve", "Solve[ == 0, x]", 8),
            ("sin", "Sin[]", 1), ("cos", "Cos[]", 1), ("tan", "Tan[]", 1), ("√", "Sqrt[]", 1), ("π", "Pi", 0),
            ("x", "x", 0), ("y", "y", 0), ("^", "^", 0), ("( )", "()", 1), ("Expand", "Expand[]", 1)
        ]
        
        f, c = 0, 0
        for etiqueta, texto_insertar, offset in teclas:
            btn = QPushButton(etiqueta)
            btn.setStyleSheet(estilo_tecla)
            btn.clicked.connect(lambda _, t=texto_insertar, o=offset: self.insertar_en_calculo(t, o))
            lay_teclado.addWidget(btn, f, c)
            c += 1
            if c > 4:
                c, f = 0, f + 1
        
        lay_panel.addLayout(lay_input)
        lay_panel.addLayout(lay_teclado)
        
        layout.addWidget(self.historial)
        layout.addWidget(panel_inferior)
        widget.setLayout(layout)
        return widget

    def procesar_calculo(self):
        expresion = self.input_expresion.text().strip()
        if not expresion: return
        item_ent = QListWidgetItem(f"{expresion}")
        item_ent.setForeground(QColor("#737373"))
        item_ent.setTextAlignment(Qt.AlignRight)
        self.historial.addItem(item_ent)
        if MOTOR_WOLFRAM_ACTIVO:
            resultado = ejecutar_en_wolfram(expresion)
        else:
            resultado = "Motor no activo."
        item_res = QListWidgetItem(f"= {resultado}\n")
        item_res.setForeground(QColor("#FFFFFF"))
        self.historial.addItem(item_res)
        self.input_expresion.clear()
        self.historial.scrollToBottom()

    def crear_pantalla_graficos(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#0D0D0D')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.15)
        self.plot_widget.setXRange(-10, 10)
        self.plot_widget.setYRange(-10, 10)
        
        eje_x = pg.InfiniteLine(pos=0, angle=0, pen=pg.mkPen('#333333', width=1.5))
        eje_y = pg.InfiniteLine(pos=0, angle=90, pen=pg.mkPen('#333333', width=1.5))
        self.plot_widget.addItem(eje_x)
        self.plot_widget.addItem(eje_y)
        
        self.curva = self.plot_widget.plot(pen=pg.mkPen(color='#D4D4D4', width=2))
        
        self.scatter_raices = pg.ScatterPlotItem(size=12, pen=pg.mkPen(None), brush=pg.mkBrush(255, 0, 0, 200))
        self.scatter_extremos = pg.ScatterPlotItem(size=12, pen=pg.mkPen(None), brush=pg.mkBrush(0, 150, 255, 200))
        self.plot_widget.addItem(self.scatter_raices)
        self.plot_widget.addItem(self.scatter_extremos)
        
        self.timer_grafico = QTimer()
        self.timer_grafico.setSingleShot(True)
        self.timer_grafico.timeout.connect(self.actualizar_grafico_dinamico)
        self.plot_widget.sigRangeChanged.connect(self.rango_cambiado)
        
        barra_herramientas = QFrame()
        barra_herramientas.setStyleSheet("background-color: #141414; border-top: 1px solid #262626;")
        lay_herr = QHBoxLayout(barra_herramientas)
        lay_herr.setContentsMargins(10, 5, 10, 5)
        
        estilo_btn_herr = "QPushButton { background-color: #202020; color: #D4D4D4; border-radius: 4px; border: 1px solid #2A2A2A; padding: 5px; font-size: 13px; } QPushButton:pressed { background-color: #333333; }"
        
        btn_raices = QPushButton("Raíces")
        btn_extremos = QPushButton("Extremos")
        btn_area = QPushButton("Área en Vista")
        btn_raices.setStyleSheet(estilo_btn_herr)
        btn_extremos.setStyleSheet(estilo_btn_herr)
        btn_area.setStyleSheet(estilo_btn_herr)
        
        btn_raices.clicked.connect(self.herramienta_raices)
        btn_extremos.clicked.connect(self.herramienta_extremos)
        btn_area.clicked.connect(self.herramienta_area)
        
        self.lbl_info = QLabel("")
        self.lbl_info.setStyleSheet("color: #10B981; font-size: 14px; font-weight: bold;")
        
        lay_herr.addWidget(btn_raices)
        lay_herr.addWidget(btn_extremos)
        lay_herr.addWidget(btn_area)
        lay_herr.addStretch()
        lay_herr.addWidget(self.lbl_info)
        
        barra_inferior = QFrame()
        barra_inferior.setFixedHeight(55)
        barra_inferior.setStyleSheet("background-color: #141414;")
        lay_inf = QHBoxLayout(barra_inferior)
        
        label = QLabel("ƒ(x) =")
        label.setStyleSheet("font-size: 18px; color: #A3A3A3; font-family: 'Cambria Math', 'Times New Roman', serif; font-style: italic;")
        
        self.input_grafico = QLineEdit()
        self.input_grafico.setStyleSheet("border: 1px solid #333333; border-radius: 6px; padding: 5px; font-size: 18px; background: #1A1A1A; color: #FFFFFF; font-family: 'Cambria Math', 'Times New Roman', serif;")
        self.input_grafico.returnPressed.connect(self.procesar_grafico)
        
        btn_graficar = QPushButton("Graficar")
        btn_graficar.setFixedSize(80, 35)
        btn_graficar.setStyleSheet("background-color: #2D2D2D; color: #FFFFFF; border-radius: 6px; font-size: 14px; font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;")
        btn_graficar.clicked.connect(self.procesar_grafico)
        
        lay_inf.addWidget(label)
        lay_inf.addWidget(self.input_grafico)
        lay_inf.addWidget(btn_graficar)
        
        layout.addWidget(self.plot_widget)
        layout.addWidget(barra_herramientas)
        layout.addWidget(barra_inferior)
        widget.setLayout(layout)
        return widget

    def rango_cambiado(self):
        self.timer_grafico.start(150)
        self.scatter_raices.setData([], [])
        self.scatter_extremos.setData([], [])
        self.lbl_info.setText("")

    def actualizar_grafico_dinamico(self):
        expresion = self.input_grafico.text().strip()
        if not expresion or not MOTOR_WOLFRAM_ACTIVO: return
        rango_x = self.plot_widget.viewRange()[0]
        x_min, x_max = rango_x[0], rango_x[1]
        span = x_max - x_min
        x_vals, y_vals = generar_puntos_grafica(expresion, x_min - span*0.5, x_max + span*0.5, 300)
        if x_vals and y_vals:
            self.curva.setData(x_vals, y_vals)

    def procesar_grafico(self):
        self.actualizar_grafico_dinamico()

    def herramienta_raices(self):
        expresion = self.input_grafico.text().strip()
        if not expresion or not MOTOR_WOLFRAM_ACTIVO: return
        rango_x = self.plot_widget.viewRange()[0]
        x_min, x_max = rango_x[0], rango_x[1]
        self.lbl_info.setText("Calculando...")
        QApplication.processEvents()
        
        raices_x = obtener_raices(expresion, x_min, x_max)
        if raices_x:
            raices_y = [0] * len(raices_x)
            self.scatter_raices.setData(raices_x, raices_y)
            self.lbl_info.setText(f"{len(raices_x)} raíz/raíces")
        else:
            self.scatter_raices.setData([], [])
            self.lbl_info.setText("Sin raíces en vista")

    def herramienta_extremos(self):
        expresion = self.input_grafico.text().strip()
        if not expresion or not MOTOR_WOLFRAM_ACTIVO: return
        rango_x = self.plot_widget.viewRange()[0]
        x_min, x_max = rango_x[0], rango_x[1]
        self.lbl_info.setText("Calculando...")
        QApplication.processEvents()
        
        extremos_x = obtener_extremos(expresion, x_min, x_max)
        if extremos_x:
            extremos_y = evaluar_en_puntos(expresion, extremos_x)
            if len(extremos_x) == len(extremos_y):
                self.scatter_extremos.setData(extremos_x, extremos_y)
                self.lbl_info.setText(f"{len(extremos_x)} extremo(s)")
            else:
                self.lbl_info.setText("Error al evaluar")
        else:
            self.scatter_extremos.setData([], [])
            self.lbl_info.setText("Sin extremos en vista")

    def herramienta_area(self):
        expresion = self.input_grafico.text().strip()
        if not expresion or not MOTOR_WOLFRAM_ACTIVO: return
        rango_x = self.plot_widget.viewRange()[0]
        x_min, x_max = rango_x[0], rango_x[1]
        self.lbl_info.setText("Calculando...")
        QApplication.processEvents()
        
        area = calcular_area_definida(expresion, x_min, x_max)
        self.lbl_info.setText(f"Área ≈ {area}")

    def crear_pantalla_consola(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        self.historial_consola = QListWidget()
        self.historial_consola.setStyleSheet("border: none; background-color: #050505; padding: 10px; font-size: 16px; color: #A3A3A3; font-family: 'Consolas', 'Courier New', monospace;")
        
        barra_inferior = QFrame()
        barra_inferior.setFixedHeight(55)
        barra_inferior.setStyleSheet("background-color: #141414; border-top: 1px solid #262626;")
        lay_inf = QHBoxLayout(barra_inferior)
        
        label = QLabel(">_")
        label.setStyleSheet("font-size: 18px; color: #737373; font-family: 'Consolas', 'Courier New', monospace;")
        
        self.input_consola = QLineEdit()
        self.input_consola.setStyleSheet("border: 1px solid #333333; border-radius: 4px; padding: 5px; font-size: 16px; background: #0A0A0A; color: #FFFFFF; font-family: 'Consolas', 'Courier New', monospace;")
        self.input_consola.returnPressed.connect(self.procesar_consola)
        
        btn_exe = QPushButton("RUN")
        btn_exe.setFixedSize(70, 35)
        btn_exe.setStyleSheet("background-color: #2D2D2D; color: #FFFFFF; border-radius: 4px; font-size: 14px;")
        btn_exe.clicked.connect(self.procesar_consola)
        
        lay_inf.addWidget(label)
        lay_inf.addWidget(self.input_consola)
        lay_inf.addWidget(btn_exe)
        layout.addWidget(self.historial_consola)
        layout.addWidget(barra_inferior)
        widget.setLayout(layout)
        return widget

    def procesar_consola(self):
        expresion = self.input_consola.text().strip()
        if not expresion: return
        item_ent = QListWidgetItem(f"In[]:= {expresion}")
        item_ent.setForeground(QColor("#595959"))
        self.historial_consola.addItem(item_ent)
        if MOTOR_WOLFRAM_ACTIVO:
            resultado = ejecutar_en_wolfram(expresion)
        else:
            resultado = "Motor no activo."
        item_res = QListWidgetItem(f"Out[]= {resultado}\n")
        item_res.setForeground(QColor("#D4D4D4"))
        self.historial_consola.addItem(item_res)
        self.input_consola.clear()
        self.historial_consola.scrollToBottom()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    ventana = MegaCalculadora()
    ventana.show()
    sys.exit(app.exec_())
