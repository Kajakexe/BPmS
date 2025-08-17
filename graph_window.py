from PyQt6.QtWidgets import QMainWindow, QPushButton, QVBoxLayout, QWidget
from PyQt6.QtCore import QSize, QDateTime, Qt
from PyQt6.QtCharts import QChart, QChartView, QLineSeries, QValueAxis, QDateTimeAxis
from PyQt6.QtGui import QPainter
from PyQt6.QtGui import QPalette, QColor
from PyQt6 import uic
import sqlite3

class StatWindow(QMainWindow):
    def __init__(self, main_window):
        super().__init__()
        self.setWindowTitle("Stats")
        print("StatWindow initialized")
        self.main_window = main_window
        self.showFullScreen()

        uic.loadUi('graph_window.ui', self)

        self.back_button.clicked.connect(self.go_back)

        self.data = self.read_database('database.db', main_window.active_user)

        self.chart = QChart()
        self.chart.setTitle("Weight and Repetition Over Time")

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("#EBDBB2"))  # Hex or QColor(R, G, B)
        self.setPalette(palette)

        self.setStyleSheet("""
            QPushButton {
                background-color: #282828;
                color: #EBDBB2;
                font-size: 30px;
            }
            QChart {
                background-color: #282828;
                color: #EBDBB2;
            }
            
        """)

        # Create series
        weight_series = QLineSeries()
        repetition_series = QLineSeries()

        # Add data to series
        for date, weight, repetition in self.data:
            # Convert date string to QDateTime
            dt = QDateTime.fromString(date, "yyyy-MM-dd")
            if not dt.isValid():
                continue  

            timestamp = dt.toMSecsSinceEpoch()
            weight_series.append(timestamp, weight)
            repetition_series.append(timestamp, repetition)

        # Add series to the chart
        self.chart.addSeries(weight_series)
        self.chart.addSeries(repetition_series)

        weight_series.setName("Weight")
        repetition_series.setName("Repetition")

        # Use QDateTimeAxis for x axis
        x_axis = QDateTimeAxis()
        x_axis.setFormat("yyyy-MM-dd")  
        x_axis.setTitleText("Date")
        #x_axis.setTickCount(10)  
        self.chart.addAxis(x_axis, Qt.AlignmentFlag.AlignBottom)

        #y_axis = QValueAxis()
        #y_axis.setTitleText("Value")
        #self.chart.addAxis(y_axis, Qt.AlignmentFlag.AlignLeft)

        y_axis_weight = QValueAxis()
        y_axis_weight.setTitleText("Weight")
        self.chart.addAxis(y_axis_weight, Qt.AlignmentFlag.AlignLeft)
        
        # Use another y-axis for repetition
        y_axis_repetition = QValueAxis()
        y_axis_repetition.setTitleText("Repetition")
        self.chart.addAxis(y_axis_repetition, Qt.AlignmentFlag.AlignRight)
        
        weight_series.attachAxis(y_axis_weight)
        repetition_series.attachAxis(y_axis_repetition)

        # Attach axes to series
        weight_series.attachAxis(x_axis)
        repetition_series.attachAxis(x_axis)
      


        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.RenderHint.Antialiasing)

        self.chart_holder.addWidget(self.chart_view)

    def read_database(self, database_path, user_name):
        conn = sqlite3.connect(database_path)
        cursor = conn.cursor()

        cursor.execute("SELECT id FROM users WHERE name = ?", (user_name,))
        user_id = cursor.fetchone()

        if user_id is None:
            conn.close()
            print("no user found")
            return []

        user_id = user_id[0]

        cursor.execute("""
        SELECT date, weight, repetition
        FROM training
        WHERE user_id = ?
        """, (user_id,))
    
        data = cursor.fetchall()
        conn.close()
        print(data)
        return data


    
    def go_back(self):
        self.close()
        self.main_window.show()
        