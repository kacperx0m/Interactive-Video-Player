from PySide6 import QtCore, QtWidgets, QtGui, QtMultimedia
import sys
import cv2 as cv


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


class Mainframe(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        main_layout = QtWidgets.QVBoxLayout(self)
        self.stacked_widget = QtWidgets.QStackedWidget()
        # self.setLayout(QtWidgets.QVBoxLayout())
        main_layout.addWidget(self.stacked_widget)

        # TODO: uncomment
        # Page 0: welcome and choose
        # self.welcome_page = self.create_welcome_page()
        # self.stacked_widget.addWidget(self.welcome_page)

        # Page 1: video and controls
        self.video_page = self.create_video_page()
        self.stacked_widget.addWidget(self.video_page)

        self.video_thread = Thread()
        self.video_thread.update_frame.connect(self.set_image)

        # options = QtWidgets.QDockWidget("Options", self)
        # options.setAllowedAreas(QtCore.Qt.RightDockWidgetArea)

    def create_video_page(self):
        widget = QtWidgets.QWidget()
        main_layout = QtWidgets.QHBoxLayout(widget)
        video_layout = QtWidgets.QVBoxLayout()

        # Create a label for the video / camera
        self.video_label = QtWidgets.QLabel()
        self.video_label.setFixedSize(640, 500)

        controls_layout = QtWidgets.QHBoxLayout()
        self.play_button = QtWidgets.QPushButton()
        icon = QtGui.QIcon.fromTheme(
            QtGui.QIcon.ThemeIcon.MediaPlaybackStart)
        self.play_button.setIcon(icon)
        self.play_button.clicked.connect(self.video_play)

        self.pause_button = QtWidgets.QPushButton()
        icon = QtGui.QIcon.fromTheme(
            QtGui.QIcon.ThemeIcon.MediaPlaybackPause)
        self.pause_button.setIcon(icon)
        self.pause_button.clicked.connect(self.video_pause)

        controls_layout.addWidget(self.play_button)
        controls_layout.addWidget(self.pause_button)

        video_layout.addWidget(self.video_label)
        video_layout.addLayout(controls_layout)

        # grid_groupbox = QtWidgets.QGroupBox("Options")
        options_widget = self.create_drawing_options()

        main_layout.addLayout(video_layout)
        main_layout.addLayout(options_widget)

        # self.main_layout = QtWidgets.QHBoxLayout(self)
        # self.main_layout.addLayout(self.video_layout)
        # self.main_layout.addLayout(self.layout)

        return widget

    def create_drawing_options(self):
        controls_grid = QtWidgets.QGridLayout(self)
        icons_dir, extension = "icons/", ".png"
        buttons = [
            "pen", "line", "square", "circle",
            "cursor", "move", "resize", "bin"
        ]
        for i in range(2):  # columns
            for j in range(4):  # rows
                index = i*4 + j
                if index >= len(buttons):
                    break

                button = QtWidgets.QPushButton()
                button.setIcon(
                    QtGui.QIcon(
                        icons_dir+buttons[index]+extension
                    )
                )
                controls_grid.addWidget(button, j, i)

                button.clicked.connect(
                    lambda _, button=buttons[index]: self.handle_drawing_button(
                        button)
                )
        return controls_grid

    def handle_drawing_button(self, button_name):
        print(f"{button_name} clicked")
        self.current_mode = button_name
        self.starting_point = None
        self.ending_point = None
        self.drawing = False

        # pixmap = self.video_label.pixmap()

        # if pixmap.isNull():
        #     print("isnull")
        #     pixmap = QtGui.QPixmap(self.video_label.size())
        #     pixmap.fill(QtCore.Qt.GlobalColor.white)
        # self.painter = QtGui.QPainter(pixmap)
        # self.painter.setPen(QtCore.Qt.GlobalColor.blue)
        # self.painter.drawLine(10, 10, 400, 400)
        # self.painter.end()

        # self.video_label.setPixmap(pixmap)
        # self.video_label.update()

    def ensure_pixmap(self):
        pixmap = self.video_label.pixmap()
        if pixmap.isNull():
            print("isnull")
            pixmap = QtGui.QPixmap(self.video_label.size())
            pixmap.fill(QtCore.Qt.GlobalColor.white)
            self.video_label.setPixmap(pixmap)
        return pixmap

    def mousePressEvent(self, event):
        self.ensure_pixmap()
        self.starting_point = event.position().toPoint()
        self.drawing = True

    # TODO: adjust position to start of the frame
    def mouseMoveEvent(self, event):
        if self.drawing:
            pixmap = self.video_label.pixmap()
            painter = QtGui.QPainter(pixmap)
            painter.setPen(QtCore.Qt.GlobalColor.blue)
            painter.drawPoint(event.position().toPoint())
            painter.end()
            self.video_label.setPixmap(pixmap)
            # self.video_label.update()

    def mouseReleaseEvent(self, event):
        self.drawing = False

    def create_welcome_page(self):
        widget = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(widget)
        self.video_button = QtWidgets.QPushButton("Load video")
        self.camera_button = QtWidgets.QPushButton("Load image from camera")
        self.welcome_text = QtWidgets.QLabel(
            "Choose a mode", alignment=QtCore.Qt.AlignCenter)

        layout.addWidget(self.welcome_text)
        layout.addWidget(self.video_button)
        layout.addWidget(self.camera_button)

        self.video_button.clicked.connect(self.video_clicked)
        self.camera_button.clicked.connect(self.camera_clicked)

        return widget

    @QtCore.Slot()
    def video_clicked(self):
        self.stacked_widget.setCurrentIndex(1)
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(self)
        # TODO: accept only certain extensions
        if filename:
            self.video_thread.set_source(filename)

    @QtCore.Slot()
    def video_play(self):
        # TODO: remove line below
        self.video_thread.set_source('testvid.mp4')
        if not self.video_thread.isRunning():
            self.video_thread.start()
        else:
            self.video_thread.pause(False)

    @QtCore.Slot()
    def video_pause(self):
        print("Pausing stream ...")
        self.video_thread.pause(True)

    @QtCore.Slot()
    def camera_clicked(self):
        print("Starting stream from a camera")
        self.video_thread.set_source(-1)
        # self.video_thread.start()

    @QtCore.Slot(QtGui.QImage)
    def set_image(self, image):
        self.video_label.setPixmap(QtGui.QPixmap.fromImage(image))

    @QtCore.Slot('QMediaPlayer::PlaybackState')
    def update_buttons(self, state):
        self.play_action.setEnabled(
            state != QtMultimedia.QMediaPlayer.PlayingState)
        self.pause_action.setEnabled(
            state == QtMultimedia.QMediaPlayer.PlayingState)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])

    widget = Mainframe()
    widget.resize(800, 600)
    widget.show()

    sys.exit(app.exec())
