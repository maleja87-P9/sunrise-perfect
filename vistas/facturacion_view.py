from __future__ import annotations
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QGroupBox, QFormLayout,
    QLineEdit, QPushButton, QHBoxLayout, QTableWidget,
    QHeaderView, QTableWidgetItem, QMessageBox, QLabel
)

class FacturacionView(QWidget):
    def __init__(self, facturacion_controller, paciente_controller, parent=None):
        super().__init__(parent)
        self.facturacion_controller = facturacion_controller
        self.paciente_controller = paciente_controller
        self._construir_ui()

    def _construir_ui(self):
        layout = QVBoxLayout(self)

        # --- Formulario de Factura ---
        grupo = QGroupBox("Generar Factura")
        form_layout = QFormLayout(grupo)

        self.input_documento = QLineEdit()
        self.label_paciente = QLabel("Sin paciente cargado")
        self.input_monto = QLineEdit()
        self.input_concepto = QLineEdit()
        self.input_concepto.setPlaceholder_text("Ej: Consulta general, Limpieza...")

        form_layout.addRow("Documento paciente:", self.input_documento)
        form_layout.addRow("Paciente:", self.label_paciente)
        form_layout.addRow("Concepto:", self.input_concepto)
        form_layout.addRow("Monto ($):", self.input_monto)
        layout.addWidget(grupo)

        # --- Botones con self. para acceso del Robot ---
        botones_layout = QHBoxLayout()
        self.boton_generar = QPushButton("Generar factura")
        self.boton_limpiar = QPushButton("Limpiar")

        self.boton_generar.clicked.connect(self.generar_factura)
        self.boton_limpiar.clicked.connect(self.limpiar)

        botones_layout.addWidget(self.boton_generar)
        botones_layout.addWidget(self.boton_limpiar)
        layout.addLayout(botones_layout)

        # --- Tabla de Facturas ---
        self.tabla = QTableWidget(0, 4)
        self.tabla.setHorizontalHeaderLabels(["Fecha", "Paciente", "Concepto", "Monto"])
        self.tabla.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.tabla)

    def _actualizar_paciente_label(self):
        documento = self.input_documento.text().strip()
        paciente = self.paciente_controller.buscar_por_documento(documento)
        if paciente:
            self.label_paciente.setText(paciente.get("nombre", "Error"))
        else:
            self.label_paciente.setText("Paciente no encontrado")
        return paciente

    def generar_factura(self):
        paciente = self._actualizar_paciente_label()
        if not paciente:
            QMessageBox.warning(self, "Facturación", "El paciente no existe.")
            return

        monto_texto = self.input_monto.text().strip()
        if not monto_texto.isdigit():
            QMessageBox.warning(self, "Facturación", "El monto debe ser un número válido.")
            return

        # Lógica del controlador
        exito, mensaje = self.facturacion_controller.registrar_factura(
            documento=self.input_documento.text(),
            paciente_nombre=paciente.get("nombre"),
            monto=monto_texto,
            concepto=self.input_concepto.text()
        )

        if exito:
            QMessageBox.information(self, "Facturación", mensaje)
            self.cargar_facturas_paciente()
            self.limpiar_campos_entrada()
        else:
            QMessageBox.warning(self, "Facturación", mensaje)

    def cargar_facturas_paciente(self):
        documento = self.input_documento.text().strip()
        facturas = self.facturacion_controller.listar_por_paciente(documento)

        self.tabla.setRowCount(len(facturas))
        for fila, factura in enumerate(facturas):
            self.tabla.setItem(fila, 0, QTableWidgetItem(factura.get("fecha", "")))
            self.tabla.setItem(fila, 1, QTableWidgetItem(factura.get("paciente", "")))
            self.tabla.setItem(fila, 2, QTableWidgetItem(factura.get("concepto", "")))
            self.tabla.setItem(fila, 3, QTableWidgetItem(f"$ {factura.get('monto', '0')}"))

    def limpiar_campos_entrada(self):
        self.input_monto.clear()
        self.input_concepto.clear()

    def limpiar(self):
        self.input_documento.clear()
        self.label_paciente.setText("Sin paciente cargado")
        self.limpiar_campos_entrada()
        self.tabla.setRowCount(0)
