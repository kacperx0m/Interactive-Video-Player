from PySide6 import QtCore, QtGui, QtWidgets
import cv2 as cv
import sys
from numpy import ones, uint8


class Thread(QtCore.QThread):
    update_frame = QtCore.Signal(QtGui.QImage)

    def __init__(self, parent=None):
        QtCore.QThread.__init__(self, parent)
        self.source = None
        self.running = False
        self.paused = False
        self.color_space = "RGB"
        self.saturation_boost = 1
        self.filter = []
        self.resolution = ("1920", "1080")
        self.last_frame = None

    def run(self):
        self.capture = cv.VideoCapture(self.source)
        if not self.capture.isOpened():
            print("Cannot open camera")
            return

        fps = self.capture.get(cv.CAP_PROP_FPS)
        if not fps or fps <= 0:
            fps = 30
        fps_in_ms = int(1000/fps)

        self.running = True
        self.paused = False

        while self.running:  # self.capture.isOpened():
            if self.paused:
                self.msleep(30)
                continue

            ret, frame = self.capture.read()

            frame = cv.resize(
                frame, (int(self.resolution[0]), int(self.resolution[1]))
            )

            self.last_frame = frame.copy()

            if not ret:
                print("Can't receive frame")
                continue

            if self.color_space == "RGB":
                color_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
                color_format = QtGui.QImage.Format.Format_RGB888

            elif self.color_space == "HSV":
                # conversion is reasonable only when applying filters
                if self.saturation_boost != 1:
                    color_frame = cv.cvtColor(frame, cv.COLOR_BGR2HSV)
                    h, s, v = cv.split(color_frame)
                    s = cv.multiply(s, self.saturation_boost)
                    s = cv.min(s, 255)
                    frame = cv.merge([h, s, v])
                    color_frame = cv.cvtColor(frame, cv.COLOR_HSV2RGB)
                else:
                    color_frame = cv.cvtColor(frame, cv.COLOR_BGR2RGB)

                color_format = QtGui.QImage.Format.Format_RGB888

            elif self.color_space == "GRAY":
                color_frame = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
                color_format = QtGui.QImage.Format.Format_Grayscale8

                if "threshold" in self.filter:
                    color_frame = cv.adaptiveThreshold(
                        color_frame, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C, cv.THRESH_BINARY, 11, 2)

                if "erosion" in self.filter:
                    kernel = ones((3, 3), uint8)
                    color_frame = cv.erode(color_frame, kernel, iterations=1)

                if "dilation" in self.filter:
                    kernel = ones((3, 3), uint8)
                    color_frame = cv.dilate(color_frame, kernel, iterations=1)

            h, w = color_frame.shape[:2]
            bytes_per_line = (3 if len(color_frame.shape) == 3 else 1) * w
            img = QtGui.QImage(color_frame.data, w, h, bytes_per_line,
                               color_format)

            # TODO: think where to move it
            scaled_img = img.scaled(
                1280, 720,
                QtCore.Qt.AspectRatioMode.IgnoreAspectRatio)

            self.update_frame.emit(scaled_img)
            self.msleep(fps_in_ms)

        self.capture.release()
        sys.exit(-1)

    def set_color_space(self, color_space):
        self.color_space = color_space

    def set_source(self, source: int | str):
        self.source = source

    def saturation_booster(self, value):
        self.saturation_boost = value

    def set_resolution(self, value):
        self.resolution = value

    def set_color_selection(self):
        pass

    def set_edge_detection(self):
        kernel = [[-1, -1, -1],
                  [-1, 9, -1],
                  [-1, -1, -1]]

    def set_sharpen(self):
        pass

    def add_filter(self, text):
        if text:
            self.filter.append(text)
        else:
            self.filter == []

    @QtCore.Slot()
    def pause(self, value):
        self.paused = value
