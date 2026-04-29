import pytest
from PySide6 import QtCore, QtWidgets

# Importaciones de Vistas
from vistas.login_view import LoginView
from vistas.pacientes_view import PacientesView
from vistas.citas_view import CitasView
from vistas.historial_view import HistorialView
from vistas.facturacion_view import FacturacionView

# Importaciones de Controladores
from controladores.auth_controller import AuthController
from controladores.paciente_controller import PacienteController
from controladores.cita_controller import CitaController
from controladores.historial_controller import HistorialController
from controladores.factura_controller import FacturaController
from controladores.usuario_controller import UsuarioController # Asegúrate de que este archivo exista

class TestRobotSistemaIntegral:

    @pytest.fixture
    def preparar_controladores(self):
        """Inicializa todos los controladores necesarios una sola vez."""
        auth = AuthController()
        return {
            "autenticacion": auth,
            "pacientes": PacienteController(),
            "citas": CitaController(),
            "historias": HistorialController(),
            "facturacion": FacturaController(),
            "usuarios": UsuarioController(),
            "notificaciones": auth
        }

    def cerrar_dialogos_alerta(self, qtbot):
        """Cierra mensajes de confirmación con un retraso para que se vea en el video."""
        def hacer_clic_en_ok():
            for widget in QtWidgets.QApplication.topLevelWidgets():
                if isinstance(widget, QtWidgets.QMessageBox):
                    qtbot.keyClick(widget, QtCore.Qt.Key_Enter)
                    print("[ROBOT] Diálogo cerrado automáticamente.")
        QtCore.QTimer.singleShot(1500, hacer_clic_en_ok)

    def test_flujo_completo_sistema(self, preparar_controladores, qtbot):
        controlador = preparar_controladores
        retraso_escritura = 50  # Verás cómo escribe cada letra

        # --- FASE 1: LOGIN ---
        print("\n[ROBOT] Fase 1: Iniciando sesión...")
        ventana_login = LoginView(controlador["autenticacion"])
        qtbot.addWidget(ventana_login)
        ventana_login.show()
        qtbot.wait(1000)

        qtbot.keyClicks(ventana_login.input_usuario, "admin", delay=retraso_escritura)
        qtbot.keyClicks(ventana_login.input_password, "123456", delay=retraso_escritura)

        self.cerrar_dialogos_alerta(qtbot)
        qtbot.mouseClick(ventana_login.boton_ingresar, QtCore.Qt.LeftButton)
        qtbot.wait(2000)
        ventana_login.hide()

        # --- FASE 2: PACIENTES ---
        print("[ROBOT] Fase 2: Registrando paciente...")
        ventana_pacientes = PacientesView(controlador["pacientes"])
        qtbot.addWidget(ventana_pacientes)
        ventana_pacientes.show()
        qtbot.wait(1000)

        qtbot.keyClicks(ventana_pacientes.input_documento, "102030", delay=retraso_escritura)
        qtbot.keyClicks(ventana_pacientes.input_nombre, "Maria Alejandra Robot", delay=retraso_escritura)
        qtbot.keyClicks(ventana_pacientes.input_telefono, "3214567890", delay=retraso_escritura)

        self.cerrar_dialogos_alerta(qtbot)
        qtbot.mouseClick(ventana_pacientes.boton_registrar, QtCore.Qt.LeftButton)
        qtbot.wait(2000)
        ventana_pacientes.hide()

        # --- FASE 3: CITAS ---
        print("[ROBOT] Fase 3: Agendando cita...")
        ventana_citas = CitasView(
            controlador["citas"],
            controlador["pacientes"],
            controlador["notificaciones"],
            controlador["usuarios"]
        )
        qtbot.addWidget(ventana_citas)
        ventana_citas.show()
        qtbot.wait(1000)

        qtbot.keyClicks(ventana_citas.input_documento_paciente, "102030", delay=retraso_escritura)
        qtbot.keyClicks(ventana_citas.input_motivo, "Revision Sprint 4", delay=retraso_escritura)

        self.cerrar_dialogos_alerta(qtbot)
        # Usando el botón corregido en la vista anterior
        qtbot.mouseClick(ventana_citas.boton_agendar, QtCore.Qt.LeftButton)
        qtbot.wait(2000)
        ventana_citas.hide()

        # --- FASE 4: HISTORIAL ---
        print("[ROBOT] Fase 4: Registrando historial clínico...")
        ventana_historial = HistorialView(
            controlador["historias"],
            controlador["pacientes"],
            controlador["autenticacion"]
        )
        qtbot.addWidget(ventana_historial)
        ventana_historial.show()
        qtbot.wait(1000)

        qtbot.keyClicks(ventana_historial.input_documento, "102030", delay=retraso_escritura)
        qtbot.keyClicks(ventana_historial.input_diagnostico, "Prueba robotizada exitosa", delay=retraso_escritura)
        qtbot.keyClicks(ventana_historial.input_tratamiento, "Seguir con Sprint 4", delay=retraso_escritura)

        self.cerrar_dialogos_alerta(qtbot)
        qtbot.mouseClick(ventana_historial.boton_registrar, QtCore.Qt.LeftButton)
        qtbot.wait(2000)
        ventana_historial.hide()

        # --- FASE 5: FACTURACIÓN ---
        print("[ROBOT] Fase 5: Generando factura...")
        ventana_facturacion = FacturacionView(controlador["facturacion"], controlador["pacientes"])
        qtbot.addWidget(ventana_facturacion)
        ventana_facturacion.show()
        qtbot.wait(1000)

        qtbot.keyClicks(ventana_facturacion.input_documento, "102030", delay=retraso_escritura)
        qtbot.keyClicks(ventana_facturacion.input_monto, "150000", delay=retraso_escritura)
        qtbot.keyClicks(ventana_facturacion.input_concepto, "Consulta Técnica", delay=retraso_escritura)

        self.cerrar_dialogos_alerta(qtbot)
        qtbot.mouseClick(ventana_facturacion.boton_generar, QtCore.Qt.LeftButton)

        qtbot.wait(3000)
        print("[ROBOT] ¡ENTREGA COMPLETA!")
