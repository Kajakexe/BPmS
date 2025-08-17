from PyQt6.QtWidgets import QGridLayout, QPushButton, QWidget, QVBoxLayout, QLabel, QLineEdit, QSizePolicy
from PyQt6.QtGui import QPalette, QColor
import sqlite3

class AddUserWindow(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Add User")
        self.main_window = main_window
        self.showFullScreen()
        self.init_ui()

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#EBDBB2"))
        self.setPalette(palette)

        self.setStyleSheet("""
            QPushButton {
                background-color: #282828;
                color: #EBDBB2;
                border-radius: 3px;
                padding: 5px;
                font-size: 15px;
            }
            QLabel{
                color: black;
                font-size: 30px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #080808;
            }
        """)

    def init_ui(self):
        layout = QVBoxLayout()
        
        # Create a label
        label = QLabel("Add new User:")
        layout.addWidget(label)

        # Create an input field
        self.input_field = QLineEdit()
        self.input_field.setMinimumSize(100,60)
        layout.addWidget(self.input_field)

        # Create a virtual keyboard
        self.keyboard = Keyboard(self.input_field)
        layout.addWidget(self.keyboard)

        # Create a submit button
        submit_button = QPushButton("Add")
        submit_button.clicked.connect(self.submit_user)
        layout.addWidget(submit_button)

        # Create a cancel button
        cancel_button = QPushButton("Back")
        cancel_button.clicked.connect(self.go_back)
        layout.addWidget(cancel_button)

        self.setLayout(layout)
        self.setWindowTitle("Virtual Keyboard Example")
        self.setGeometry(100, 100, 500, 400)

    def submit_user(self):
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        user_data = (str(self.input_field.text()),)

        cursor.execute('''
            INSERT INTO users (name) 
            VALUES (?)
        ''', user_data)

        #show users
        cursor.execute("SELECT * FROM users;")
        rows = cursor.fetchall()
        print("Current users in the database:")
        for row in rows:
            print(row)
        
        conn.commit()
        print("User added successfully!")

        conn.close()
        self.input_field.clear()

    def go_back(self):
        self.hide()
        self.main_window.show()



class Keyboard(QWidget):
    def __init__(self, input_field):
        super().__init__()
        self.input_field = input_field
        self.showFullScreen()
        self.init_ui()

    def init_ui(self):
        grid = QGridLayout()
        self.setLayout(grid)

        # Create buttons
        keys = [
            'A', 'B', 'C', 'D', 'E', 'F', 'G',
            'H', 'I', 'J', 'K', 'L', 'M', 'N',
            'O', 'P', 'Q', 'R', 'S', 'T', 'U',
            'V', 'W', 'X', 'Y', 'Z', 'Clear'
        ]

        row, col = 0, 0
        for key in keys:
            button = QPushButton(key)
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
            button.setMinimumSize(80,80)
            button.clicked.connect(self.on_button_click)
            grid.addWidget(button, row, col)
            col += 1
            if col > 6:  # number of columns
                col = 0
                row += 1

    def on_button_click(self):
        sender = self.sender()
        text = sender.text()

        if text == 'Clear':
            self.input_field.clear()
        else:
            self.input_field.setText(self.input_field.text() + text)