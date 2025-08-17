from PyQt6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget, QLabel
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QKeyEvent
from PyQt6.QtGui import QPalette, QColor
from PyQt6 import uic
import sqlite3


class SetWindow(QMainWindow):
    def __init__(self, main_window, current_weight):
        super().__init__()
        self.setWindowTitle("Stats")
        print("SetWindow initialized")
        self.main_window = main_window
        self.current_weight = current_weight
        
        self.showFullScreen()
        
        self.setStyleSheet("""
            QPushButton {
                background-color: #282828;
                color: #EBDBB2;
                border-radius: 5px;
                padding: 5px;
                }
            QLabel{
                color: black;
                }
            QProgressBar {
                border: 2px solid grey;
                border-radius: 5px;
                text-align: center;
                font-size: 20px;
                }
            QProgressBar::chunk {
                background-color: orange;
                width: 20px;
                }

        """)

        uic.loadUi('set_window.ui', self)

        self.start, self.end = self.get_pos(self.main_window.active_user)

        #temp vars for positions
        self.was_position_A : bool = False

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#EBDBB2"))  # Hex or QColor(R, G, B)
        self.setPalette(palette)
        
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_progress)
        self.timer.start(50)

        
        self.back_button.clicked.connect(self.go_back)

        self.effective_weight = float(self.current_weight) * 0.70711 # cos(45)
        self.effective_weight_label.setText(str(self.effective_weight) + "kg")

        self.count = 0
        self.update_count()
        
        # for smoothing
        self.ema_value = self.main_window.distance * 1000  # Initial starting value
        self.alpha = 0.2  # Smoothing factor (higher = faster response, lower = smoother)

        self.save.clicked.connect(lambda: self.save_data(self.effective_weight, self.count, self.main_window.active_user))

        self.progressBar.setMinimum(int(self.start*1000))
        self.progressBar.setMaximum(int(self.end*1000))
        self.progressBar.setValue(int(self.main_window.distance*1000))

    def keyPressEvent(self, event: QKeyEvent):

        if event.key() == Qt.Key.Key_A:

            self.a = not self.a

            if self.b is True:

                self.count += 1
                self.update_count()

                self.b = False

        elif event.key() == Qt.Key.Key_B:

            self.b = True
            
    def arrived_position_A(self):
        
        self.was_position_A = True  

    def arrived_position_B(self):
        
        if not self.was_position_A:
            return
        
        else:
            self.count += 1
            self.update_count()    
            self.was_position_A = False    

    def update_count(self):
        self.set_count_label.setText(str(self.count)) 

    def go_back(self):
        self.main_window.show()
        self.hide()
    
    def save_data(self, weight, repetition, user):

        #read out user_id
        connection = sqlite3.connect('database.db')
        cursor = connection.cursor()

        cursor.execute("SELECT id FROM users WHERE name = ?", (user,))

        user_id = cursor.fetchone()

        #insert into training

        cursor.execute('''
        INSERT INTO Training (weight, repetition, user_id)
        VALUES (?, ?, ?)
        ''', (weight, repetition, int(user_id[0])))

        connection.commit()
        connection.close()

        print("Data inserted successfully.")

        self.go_back()

    def get_pos(self, user):

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        
        query = """
        SELECT startpos, endpos
        FROM users
        WHERE name = ?
        """
        cursor.execute(query, (user,))
        result = cursor.fetchone()
        
        conn.close()
        
        if result is None:
            print("cannot get position -> NO USER")

        startpos, endpos = result

        startpos = startpos + startpos * 0.1
        endpos = endpos - endpos * 0.1

        return (float(startpos),
                float(endpos))
                
#    def update_progress(self):
#            
#        self.progressBar.setValue(int(self.main_window.distance*1000))
    def update_progress(self):
        
        
        # Get raw sensor value
        raw_value = self.main_window.distance * 1000  # scale as before
        
        if raw_value < self.start*1000:
                self.progressBar.setValue(int(self.start*1000))
                self.arrived_position_A()
                        
        elif raw_value > self.end*1000:
                self.progressBar.setValue(int(self.end*1000))
                self.arrived_position_B()
                        
        else:
                # Exponential Moving Average calculation
                self.ema_value = self.alpha * raw_value + (1 - self.alpha) * self.ema_value

                # Update progress bar with smoothed value
                self.progressBar.setValue(int(self.ema_value))