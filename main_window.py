from PyQt6.QtWidgets import QMainWindow, QPushButton, QHBoxLayout, QWidget, QLabel
from PyQt6.QtCore import QSize, QTimer
from PyQt6.QtGui import QPalette, QColor

from user_window import UserWindow
from graph_window import StatWindow
from training_window import TrainWindow
from calibration_window import CalibrationWindow

import serial
import sqlite3

class MainWindow(QMainWindow):
    def __init__(self, title):
        super().__init__()

        self.setWindowTitle(title)
        self.showFullScreen()

        self.active_user = None
        self.distance = 0.0

        self.start_database()

        layout = QHBoxLayout()

        self.visuals()


        # Open serial connection (adjust port)
        self.ser = serial.Serial('/dev/ttyACM0', 9600, timeout=1)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.read_serial_data)
        self.timer.start(50)

        button1 = self.create_square_button("Users")
        button1.clicked.connect(self.open_window1)
        button1.setStyleSheet('QPushButton {background-color: #B16286}')
        layout.addWidget(button1)

        button2 = self.create_square_button("Graph")
        button2.clicked.connect(self.open_window2)
        button2.setStyleSheet('QPushButton {background-color: #458588}')
        layout.addWidget(button2)

        button3 = self.create_square_button("Training")
        button3.clicked.connect(self.open_window3)
        button3.setStyleSheet('QPushButton {background-color: #CC251E}')
        layout.addWidget(button3)

        button4 = self.create_square_button("Calibration")
        button4.clicked.connect(self.open_window4)
        button4.setStyleSheet('QPushButton {background-color: #98971A}')
        layout.addWidget(button4)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def create_square_button(self, text):

        button = QPushButton(text)
        button.setMinimumSize(100,100)
        button.setMaximumSize(600,600)

        return button

    def open_window1(self):

        self.window1 = UserWindow(self)
        self.hide()
        self.window1.show()

    def open_window2(self):

        #only function when user active
        if self.active_user != None:
            self.window2 = StatWindow(self)
            self.hide()
            self.window2.show()
        
    def open_window3(self):

        #only function when user is active and endpos are in database
        if self.active_user != None and self.check_positions_not_null():
            self.window3 = TrainWindow(self)
            self.hide()
            self.window3.show()

    def open_window4(self):
        if self.active_user != None:
            self.window4 = CalibrationWindow(self)
            self.hide()
            self.window4.show()

    def start_database(self):


        conn = sqlite3.connect('database.db')

        cursor = conn.cursor()

        # create tables
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT, 
            name TEXT NOT NULL,                    
            startpos FLOAT,
            endpos FLOAT
        );
        """

        create_training_table = """
        CREATE TABLE IF NOT EXISTS Training (
            id INTEGER PRIMARY KEY AUTOINCREMENT,      
            weight REAL NOT NULL,                      
            repetition INTEGER NOT NULL,               
            user_id INTEGER NOT NULL,                  
            date DATE DEFAULT CURRENT_DATE,            
            FOREIGN KEY (user_id) REFERENCES users(id) 
        );
        """

        cursor.execute(create_users_table)
        cursor.execute(create_training_table)

        # commit changes and close connection
        conn.commit()
        conn.close()

        print("Database and tables created successfully.")

    def read_serial_data(self):
        if self.ser.in_waiting > 0:  # Check if there's data
            line = self.ser.readline().decode('utf-8').strip()
            if line:

                self.distance = float(line)

    def check_positions_not_null(self) -> bool:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
    
        query = """
        SELECT startpos, endpos
        FROM users
        WHERE name = ?
        """
        cursor.execute(query, (self.active_user,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result is None:
            print("no user active")
            return False
        
        startpos, endpos = result
        
        return startpos is not None and endpos is not None #return false when on position is NULL

    def visuals(self):


        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#EBDBB2"))  # Hex or QColor(R, G, B)
        self.setPalette(palette)

        self.setStyleSheet("""
            QPushButton {
                background-color: #282828;
                color: black;
                border-radius: 5px;
                padding: 5px;
                font-size: 30px;
            }
            QLabel{
                color: black;
                font-size: 30px;
            }
        """)