from PySide6 import QtCore, QtGui, QtWidgets
import cv2 as cv
from numpy import ones, uint8, array


class Thread(QtCore.QThread):
    update_frame = QtCore.Signal(QtGui.QImage)

    def __init__(self, parent=None):
        QtCore.QThread.__init__(self, parent)
        self.source = None
        self.running = False
        self.paused = False
        self.color_space = "RGB"
        self.saturation_boost = 1.5
        self.filter = []
        self.resolution = ("1920", "1080")
        self.last_frame = None
        self.capture = None

    def preload(self):
        self.capture = cv.VideoCapture(self.source)
        if not self.capture.isOpened():
            print("Cannot open camera")
            return
        ret, self.last_frame = self.capture.read()
        processed_img = self.process_frame(self.last_frame)
        self.update_frame.emit(processed_img)

    def run(self):
        if not self.capture:
            raise Exception("Video not loaded")

        fps = self.capture.get(cv.CAP_PROP_FPS)
        if not fps or fps <= 0:
            fps = 30
        fps_in_ms = int(1000/fps)

        self.running = True
        self.paused = False

        while self.running:
            if self.paused:
                self.msleep(30)
                continue

            ret, frame = self.capture.read()

            if not ret:
                frame_count = self.capture.get(cv.CAP_PROP_FRAME_COUNT)
                pos = self.capture.get(cv.CAP_PROP_POS_FRAMES)

                if frame_count > 0 and pos >= frame_count - 1:
                    print("End of the video")
                    break

                raise Exception(
                    "Can't receive frame. There is no file or it might be corrupted")

            self.last_frame = frame.copy()

            processed_img = self.process_frame(frame)
            self.update_frame.emit(processed_img)
            self.msleep(fps_in_ms)

        self.capture.release()
        return

    def apply_changes_to_frame(self):
        if self.last_frame is None:
            print("Last frame is None")
            return

        frame = self.last_frame.copy()
        processed_img = self.process_frame(frame)
        self.update_frame.emit(processed_img)

    def process_frame(self, frame):
        frame = cv.resize(
            frame, (int(self.resolution[0]), int(self.resolution[1]))
        )
        bgr = frame
        rgb = cv.cvtColor(bgr, cv.COLOR_BGR2RGB)
        gray = cv.cvtColor(bgr, cv.COLOR_BGR2GRAY)
        hsv = cv.cvtColor(bgr, cv.COLOR_BGR2HSV)

        if "boost saturation" in self.filter:
            h, s, v = cv.split(hsv)
            s = cv.multiply(s, self.saturation_boost)
            s = cv.min(s, 255)
            hsv = cv.merge([h, s, v])
            rgb = cv.cvtColor(hsv, cv.COLOR_HSV2RGB)

        if "color selection" in self.filter:
            lower_red1 = (0, 100, 100)
            upper_red1 = (10, 255, 255)
            lower_red2 = (170, 100, 100)
            upper_red2 = (180, 255, 255)
            mask1 = cv.inRange(hsv, lower_red1, upper_red1)
            mask2 = cv.inRange(hsv, lower_red2, upper_red2)
            mask = cv.bitwise_or(mask1, mask2)
            gray_rgb = cv.cvtColor(gray, cv.COLOR_GRAY2RGB)
            rgb_only = cv.bitwise_and(rgb, rgb, mask=mask)
            inverse_mask = cv.bitwise_not(mask)
            gray_part = cv.bitwise_and(
                gray_rgb, gray_rgb, mask=inverse_mask)
            rgb = cv.add(rgb_only, gray_part)

        if "threshold" in self.filter:
            gray = cv.adaptiveThreshold(
                gray, 255, cv.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv.THRESH_BINARY, 11, 2)
        if "erosion" in self.filter:
            kernel = ones((3, 3), uint8)
            gray = cv.erode(gray, kernel, iterations=1)
        if "dilation" in self.filter:
            kernel = ones((3, 3), uint8)
            gray = cv.dilate(gray, kernel, iterations=1)
        if "edge detector" in self.filter:
            gray = cv.Canny(gray, 100, 200)
        if "sharpen" in self.filter:
            kernel = array([[-1, -1, -1], [-1, 9, -1], [-1, -1, -1]])
            rgb = cv.filter2D(rgb, -1, kernel)
            gray = cv.filter2D(gray, -1, kernel)

        if self.color_space == "RGB":
            color_frame = rgb
            color_format = QtGui.QImage.Format.Format_RGB888

        elif self.color_space == "HSV":
            # pyqt does not support hsv directly
            color_frame = rgb  # cv.cvtColor(rgb, cv.COLOR_HSV2RGB)  # hsv
            color_format = QtGui.QImage.Format.Format_RGB888

        elif self.color_space == "GRAY":
            color_frame = gray
            color_format = QtGui.QImage.Format.Format_Grayscale8

        h, w = color_frame.shape[:2]
        bytes_per_line = (3 if len(color_frame.shape) == 3 else 1) * w
        img = QtGui.QImage(color_frame.data, w, h,
                           bytes_per_line, color_format)
        scaled_img = img.scaled(1280, 720, QtCore.Qt.IgnoreAspectRatio)
        return scaled_img

    def set_color_space(self, color_space: str):
        self.color_space = color_space

    def set_source(self, source: int | str):
        self.source = source

    def set_resolution(self, value: str):
        self.resolution = value

    def toggle_filter(self, text: str, checked: bool):
        if checked:
            self.filter.append(text)
        else:
            if text in self.filter:
                self.filter.remove(text)
            else:
                return
        print(f"{self.filter}")
        self.apply_changes_to_frame()

    def get_color_space(self):
        return self.color_space

    def stop(self):
        self.running = False
        self.paused = False

    @QtCore.Slot()
    def pause(self, value):
        self.paused = value
