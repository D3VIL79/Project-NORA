from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtWebChannel import QWebChannel
from PyQt5.QtCore import QObject, pyqtSlot, QUrl
import sys
import os
from threading import Thread

# Global control variables
should_stop = False
is_muted = False

class Backend(QObject):
    @pyqtSlot()
    def startFaceAuth(self):
        print("JS requested face auth.")
        # Import main here to avoid circular import
        from main import main
        Thread(target=main).start()
    
    @pyqtSlot()
    def stopAssistant(self):
        global should_stop
        should_stop = True
        print("Stop requested from GUI")
        return True
    
    @pyqtSlot()
    def toggleMute(self):
        global is_muted
        is_muted = not is_muted
        status = "Muted" if is_muted else "Unmuted"
        print(f"Toggled mute: {status}")
        return status
    
    @pyqtSlot()
    def isMuted(self):
        global is_muted
        return is_muted

def run_gui():
    app = QApplication(sys.argv)
    win = QMainWindow()
    win.setWindowTitle("Voice Assistant")
    win.setFixedSize(500, 500)

    view = QWebEngineView()
    html_path = QUrl.fromLocalFile(os.path.abspath("static/index.html"))
    view.load(html_path)

    channel = QWebChannel()
    backend = Backend()
    channel.registerObject("backend", backend)
    view.page().setWebChannel(channel)

    win.setCentralWidget(view)
    win.show()
    sys.exit(app.exec_())

if __name__ == "__main__":
    import os
    run_gui()
