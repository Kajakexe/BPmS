from PyQt6.QtWidgets import QHBoxLayout, QPushButton, QWidget, QMainWindow
from PyQt6.QtCore import QSize
from PyQt6.QtGui import QPalette, QColor

from adduser_window import AddUserWindow

import sqlite3

class UserWindow(QMainWindow):
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Users")
        self.main_window = main_window
        self.showFullScreen()

        # Layout
        layout = QHBoxLayout()

        self.visuals()

        # Back button
        self.back_button = self.create_square_button("go back")
        self.back_button.clicked.connect(self.go_back)
        self.back_button.setFixedSize(250, 250)
        layout.addWidget(self.back_button)
        

        # Add Add-User Button
        self.add_button = self.create_square_button("add user")
        self.add_button.clicked.connect(self.open_add_user_window)
        self.add_button.setFixedSize(250, 250)
        layout.addWidget(self.add_button)

        #create delete user button

        if self.main_window.active_user:
            self.delete_button = self.create_square_button("delete user")
            self.delete_button.clicked.connect(self.delete_active_user)
            layout.addWidget(self.delete_button)

        # Create User Buttons
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute("SELECT name FROM users;")

        rows = cursor.fetchall()

        for row in rows:
            name = row[0]

            userbutton = self.create_square_button(name)
            userbutton.setFixedSize(250, 250)
            
            if name == self.main_window.active_user:
                userbutton.setStyleSheet("""
                    QPushButton {
                    border: 7px solid green;
                    border-radius: 10px;
                    }
                """)
            else:
                userbutton.setStyleSheet("""
                    QPushButton {
                    border: 7px solid red;
                    border-radius: 10px;
                    }
                """)

            # Optionally, connect the button to a method that handles the click event
            userbutton.clicked.connect(lambda checked, n=name: self.on_userbutton_clicked(n))

            layout.addWidget(userbutton)
        
        conn.commit()
        conn.close()

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)

    def create_square_button(self, text):
        button = QPushButton(text)
        button.setFixedSize(QSize(250, 250))  # Set the size of the button (square shape)
        return button

    def go_back(self):
        self.hide()
        self.main_window.show()
        
    def on_userbutton_clicked(self , name):
        print("user button pressed")
        self.main_window.active_user = name
        self.go_back()

    def open_add_user_window(self):
        self.add_user_window = AddUserWindow(self.main_window)
        self.add_user_window.show()
        self.hide()
    
    def delete_active_user(self):
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        cursor.execute('''
            DELETE FROM users WHERE name = ?
        ''', (self.main_window.active_user,))

        conn.commit()
        conn.close()

        self.main_window.active_user = None

        self.go_back()

    def visuals(self):
        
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
                font-size: 30px;

        """)