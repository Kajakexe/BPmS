import sys
from PyQt6.QtWidgets import QApplication
from main_window import MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow("Main Window")  # Create the main window
    window.show()

    sys.exit(app.exec())
    

