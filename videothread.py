from PySide6 import QtCore, QtGui, QtWidgets
import cv2 as cv
import sys


class Thread(QtCore.QThread):
    update_frame = QtCore.Signal(QtGui.QImage)

    def __init__(self, parent=None):
        QtCore.QThread.__init__(self, parent)
        self.source = None
        self.running = False
        self.paused = False

    def run(self):
        self.capture = cv.VideoCapture(self.source)
        if not self.capture.isOpened():
            print("Cannot open camera")
            return

        self.running = True
        self.paused = False

        while self.running:  # self.capture.isOpened():
            if self.paused:
                self.msleep(30)
                continue

            ret, frame = self.capture.read()

            if not ret:
                print("Can't receive frame")
                continue

            rgb_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)

            h, w, ch = rgb_frame.shape
            img = QtGui.QImage(rgb_frame.data, w, h, ch * w,
                               QtGui.QImage.Format.Format_RGB888)
            scaled_img = img.scaled(
                640, 500, QtCore.Qt.AspectRatioMode.KeepAspectRatio)

            self.update_frame.emit(scaled_img)

        self.capture.release()
        sys.exit(-1)

    def set_source(self, source: int | str):
        self.source = source

    @QtCore.Slot()
    def pause(self, value):
        self.paused = value
