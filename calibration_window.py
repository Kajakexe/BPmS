from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QWidget, QMainWindow, QLabel, QProgressBar, QVBoxLayout
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QPalette, QColor

import serial
import sqlite3

class CalibrationWindow(QMainWindow):
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Calibration")
        self.main_window = main_window
        self.showFullScreen()

        # Layout
        layout = QHBoxLayout()

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#EBDBB2"))  # Hex or QColor(R, G, B)
        self.setPalette(palette)

        self.setStyleSheet("""
            QPushButton {
                background-color: #282828;
                color: #EBDBB2;
                border-radius: 5px;
                padding: 5px;
                font-size: 30px;
            }
            QLabel{
                color: black;
                font-size: 90px;

        """)

        # Back button
        self.back_button = self.create_square_button("Back")
        self.back_button.clicked.connect(self.go_back)
        self.back_button.setFixedSize(250, 250)
        layout.addWidget(self.back_button)

        #self.sensor_label = QLabel(self)
        #layout.addWidget(self.sensor_label)

        #self.timer = QTimer(self)
        #self.timer.timeout.connect(self.read_serial_data)
        #elf.timer.start(70)
    
        # Add start Button
        self.start_button = self.create_square_button("Start pos")
        self.start_button.clicked.connect(lambda: self.save_data(1, self.main_window.active_user, self.main_window.distance))
        self.start_button.setFixedSize(250, 250)
        layout.addWidget(self.start_button)

        # Add start Button
        self.end_button = self.create_square_button("End pos")
        self.end_button.clicked.connect(lambda: self.save_data(2, self.main_window.active_user, self.main_window.distance))
        self.end_button.setFixedSize(250, 250)
        layout.addWidget(self.end_button)


        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def save_data(self, pos ,user, distance):

        #read out user_id
        connection = sqlite3.connect('database.db')
        cursor = connection.cursor()

        cursor.execute("SELECT id FROM users WHERE name = ?", (user,))

        user = cursor.fetchone()

        #insert into training
        if pos == 1:

            cursor.execute(
            "UPDATE users SET startpos = ? WHERE id = ?",
            (distance, int(user[0])))

            connection.commit()
            connection.close()

            print("Data inserted successfully.")

        if pos == 2:

            cursor.execute(
            "UPDATE users SET endpos = ? WHERE id = ?",
            (distance, int(user[0])))

            connection.commit()
            connection.close()

            print("Data inserted successfully.")

    def create_square_button(self, text):
        button = QPushButton(text)
        button.setFixedSize(QSize(250, 250))  # Set the size of the button (square shape)
        return button

    def go_back(self):
        self.hide()
        self.main_window.show()
        

class ProgressBarWithLines(QWidget):
    def __init__(self, a, b, c):
        super().__init__()
        self.a = a
        self.b = b
        self.c = c

        self.initUI()

    def initUI(self):
        self.layout = QVBoxLayout()

        # Create a progress bar
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(self.calculate_progress())

        # Add the progress bar to the layout
        self.layout.addWidget(self.progress_bar)

        # Create labels for the lines
        self.label_10 = QLabel("10%", self)
        self.label_90 = QLabel("90%", self)
        self.label_10.setAlignment(Qt.AlignCenter)
        self.label_90.setAlignment(Qt.AlignCenter)

        # Add labels to the layout
        self.layout.addWidget(self.label_10)
        self.layout.addWidget(self.label_90)

        # Set the layout
        self.setLayout(self.layout)

        # Connect the valueChanged signal to a slot
        self.progress_bar.valueChanged.connect(self.check_thresholds)

    def calculate_progress(self):
        # Calculate the progress value within the range [a, b]
        if self.c < self.a:
            return 0
        elif self.c > self.b:
            return 100
        else:
            return int((self.c - self.a) / (self.b - self.a)) * 100

    def check_thresholds(self):
        # Check if the value crosses the 10% or 90% thresholds
        progress_value = self.progress_bar.value()
        if progress_value >= 10 and progress_value < 90:
            self.on_10_percent()
        elif progress_value >= 90:
            self.on_90_percent()

    def on_10_percent(self):
        print("10% threshold reached!")

    def on_90_percent(self):
        print("90% threshold reached!")

    def update_value(self, c):
        self.c = c
        self.progress_bar.setValue(self.calculate_progress())
