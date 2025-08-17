from PyQt6.QtWidgets import QGridLayout, QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel, QLineEdit, QSizePolicy
from PyQt6.QtCore import QSize, Qt
from PyQt6.QtGui import QPalette, QColor
from PyQt6 import uic


from set_window import SetWindow

class TrainWindow(QMainWindow):
    def __init__(self, main_window):

        super().__init__()
        self.setWindowTitle("Training")
        print("TrainWindow initialized")
        self.main_window = main_window
        self.showFullScreen()

        uic.loadUi('training_window.ui', self)

        self.current_weight = 0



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

        #layout = QVBoxLayout
        # Back button
        #self.back_button = QPushButton("Back to Main Window")
        #self.back_button.setFixedSize(QSize(150, 150))  # Set the size of the button (square shape)
        self.back_button.clicked.connect(self.go_back)

        #layout.addWidget(self.back_button)

        #self.weightlabel = QLabel()
        #layout.addWidget(self.weightlabel)
        self.update_weight()

        #self.checklabel = QLabel("")
        #layout.addWidget(self.checklabel)

        # Create input
        #self.input_field = QLineEdit()
        #self.input_field.setFixedSize(QSize(300, 60))
        #layout.addWidget(self.input_field)

        # Confirm button
        #self.confirm_button = QPushButton("Confirm")
        #self.confirm_button.setFixedSize(QSize(70, 50))  # Set the size of the button (square shape)
        self.confirm_button.clicked.connect(self.confirm)
        #layout.addWidget(self.confirm_button)

        # Set button
        #self.set_window_button = QPushButton("start")
        #self.set_window_button.setFixedSize(QSize(70, 50))  # Set the size of the button (square shape)
        self.set_window_button.clicked.connect(self.is_weight_present)
        #layout.addWidget(self.set_window_button)

        self.keyboard = Keyboard(self.input_field)
        self.grid.addWidget(self.keyboard)

       # container = QWidget()
       # container.setLayout(layout)
       # self.setCentralWidget(container)

    def go_back(self):
        self.hide()
        self.main_window.show()

    def confirm(self):
        
        if self.input_field.text().isdigit():
            #global current_weight
            self.current_weight = int(self.input_field.text())
            self.checklabel.setText("Weight Changed")
            self.checklabel.setStyleSheet("color: green;")
            self.update_weight()
        else:
            print("should print error")
            self.checklabel.setText("Error")
            self.checklabel.setStyleSheet("color: red;")


    def open_set_window(self):
        self.set_window = SetWindow(self.main_window, self.current_weight)
        self.set_window.show()
        self.hide()

    def is_weight_present(self):
       #global current_weight
        if self.current_weight:
            self.open_set_window()
        else:
            self.checklabel.setText("add weight")
            self.checklabel.setStyleSheet("color: purple;")

    def update_weight(self):
        #global current_weight
        self.weight_label.setText("Weight: " + str(self.current_weight) + "kg")



class Keyboard(QWidget):
    def __init__(self, input_field):
        super().__init__()
        self.input_field = input_field
        self.init_ui()

    def init_ui(self):
        grid = QGridLayout()
        self.setLayout(grid)

        # Create buttons
        keys = [
            '0', '1', '2', '3', '4', '5', '6',
            '7', '8', '9', 'Clear'
        ]

        row, col = 0, 0
        for key in keys:
            button = QPushButton(key)
            button.setSizePolicy(QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Minimum)
            button.setMinimumSize(80,80)
            button.clicked.connect(self.on_button_click)
            grid.addWidget(button, row, col)
            col += 1
            if col > 4:  # Adjust number of columns for layout
                col = 0
                row += 1

    def on_button_click(self):
        sender = self.sender()
        text = sender.text()

        if text == 'Clear':
            self.input_field.clear()
            #self.open_userwindow()

        else:
            self.input_field.setText(self.input_field.text() + text)