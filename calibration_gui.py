import sys
import time

import serial
from PyQt6.QtWidgets import (
    QApplication,
    QGridLayout,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

PORT = "COM9"
BAUDRATE = 115200

EDGE_MARGIN = 30

X_MIN_POS = -10
Y_MIN_POS = -35
Z_MIN_POS = -0.5

X_MAX_POS = 280
Y_MAX_POS = 210
Z_MAX_POS = 300

X_MIN_PROBE_POS = EDGE_MARGIN
X_MAX_PROBE_POS = X_MAX_POS - EDGE_MARGIN

Y_MIN_PROBE_POS = EDGE_MARGIN
Y_MAX_PROBE_POS = Y_MAX_POS - EDGE_MARGIN


def send_command(command):
    printer.write(f"{command}\n".encode())

    while True:
        line = printer.readline().decode(errors="ignore").strip()

        if line and line != "ok" and line != "echo:busy: processing":
            print(line)

        if line == "ok":
            return


def probe(x, y):
    send_command("G28 O")
    send_command(f"G0 X{x} Y{y} F5000")
    send_command("G30")
    send_command(f"G0 X{x} Y{y} F5000")


def home():
    send_command("G28")
    send_command("G0 Z7")


positions = {
    # Top row
    "Top Left": (X_MAX_PROBE_POS, Y_MIN_PROBE_POS),
    "Top Middle": (X_MAX_POS / 2, Y_MIN_PROBE_POS),
    "Top Right": (X_MIN_PROBE_POS, Y_MIN_PROBE_POS),
    # Middle row
    "Left Center": (X_MAX_PROBE_POS, Y_MAX_POS / 2),
    "Center": (X_MAX_POS / 2, Y_MAX_POS / 2),
    "Right Center": (X_MIN_PROBE_POS, Y_MAX_POS / 2),
    # Bottom row
    "Bottom Left": (X_MAX_PROBE_POS, Y_MAX_PROBE_POS),
    "Bottom Middle": (X_MAX_POS / 2, Y_MAX_PROBE_POS),
    "Bottom Right": (X_MIN_PROBE_POS, Y_MAX_PROBE_POS),
}


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Bed Probe")

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        home_button = QPushButton("Home (G28)")
        home_button.clicked.connect(home)
        layout.addWidget(home_button)

        preheat_button = QPushButton("Preheat (210C/70C)")
        preheat_button.clicked.connect(
            lambda: (send_command("M104 S210"), send_command("M140 S70"))
        )
        layout.addWidget(preheat_button)

        home_probe_button = QPushButton("Home and probe center")
        home_probe_button.clicked.connect(
            lambda: (home(), probe(X_MAX_POS / 2, Y_MAX_POS / 2))
        )
        layout.addWidget(home_probe_button)

        disable_steppers_button = QPushButton("Disable steppers (M18)")
        disable_steppers_button.clicked.connect(lambda: send_command("M18"))
        layout.addWidget(disable_steppers_button)

        grid = QGridLayout()
        grid.setSpacing(5)
        layout.addLayout(grid)

        buttons = {
            # Top row
            "Top Left": (0, 0),
            "Top Middle": (0, 1),
            "Top Right": (0, 2),
            # Middle row
            "Left Center": (1, 0),
            "Center": (1, 1),
            "Right Center": (1, 2),
            # Bottom row
            "Bottom Left": (2, 0),
            "Bottom Middle": (2, 1),
            "Bottom Right": (2, 2),
        }

        for name, (row, column) in buttons.items():
            x, y = positions[name]

            button = QPushButton(name)
            button.setMinimumSize(100, 60)
            button.clicked.connect(lambda checked=False, x=x, y=y: probe(x, y))

            grid.addWidget(button, row, column)

        self.setCentralWidget(central)


app = QApplication(sys.argv)

try:
    printer = serial.Serial(PORT, BAUDRATE, timeout=2)
    time.sleep(1)
except serial.SerialException as e:
    QMessageBox.critical(None, "Serial Error", str(e))
    sys.exit(1)

window = MainWindow()
window.show()

sys.exit(app.exec())
