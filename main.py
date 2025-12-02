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
        video_layout = QtWidgets.QVBoxLayout(widget)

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

        # self.main_layout = QtWidgets.QHBoxLayout(self)
        # self.main_layout.addLayout(self.video_layout)
        # self.main_layout.addLayout(self.layout)

        return widget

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
        # self.video_thread.start()

    @QtCore.Slot()
    def video_play(self):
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
