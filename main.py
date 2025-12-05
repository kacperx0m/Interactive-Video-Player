from PySide6 import QtCore, QtWidgets, QtGui, QtMultimedia
import sys
from drawingview import Drawingview
from videothread import Thread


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
        options_layout = QtWidgets.QVBoxLayout()

        self.drawingview = Drawingview()

        # Create a label for the video / camera
        # self.video_label = QtWidgets.QLabel()
        # self.video_label.setFixedSize(640, 500)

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

        # self.drawingview.set_video_frame(self.video_label)
        video_layout.addWidget(self.drawingview)
        video_layout.addLayout(controls_layout)

        # grid_groupbox = QtWidgets.QGroupBox("Options")
        icons_dir, extension = "icons/", ".png"
        buttons = [
            "pen", "line", "square", "circle",
            "cursor", "move", "resize", "bin"
        ]
        dimensions = (2, 4)
        drawing_options_layout = self.create_controls_grid(
            icons_dir, extension, buttons, dimensions)

        buttons = {
            "change color-space": ["RGB", "HSV", "GRAY"],
            "change video resolution": ["1920x1080", "1280x720", "854x480"],
            "add filter": ["", "boost saturation", "color selection",
                           "edge detector", "sharpen", "erosion",
                           "dilation", "threshold"]
        }
        dimensions = (1, 3)
        video_options_layout = self.create_controls_grid(
            None, None, buttons, dimensions
        )

        options_layout.addLayout(drawing_options_layout)
        options_layout.addLayout(video_options_layout)

        main_layout.addLayout(video_layout)
        main_layout.addLayout(options_layout)

        return widget

    def create_controls_grid(self, icons_dir, extension, buttons, dimensions):
        controls_grid = QtWidgets.QGridLayout(self)

        for i in range(dimensions[0]):  # columns
            for j in range(dimensions[1]):  # rows
                index = i*dimensions[1] + j
                if index >= len(buttons):
                    break

                if icons_dir:
                    button = QtWidgets.QPushButton()
                    button.setIcon(
                        QtGui.QIcon(
                            icons_dir+buttons[index]+extension
                        )
                    )
                    button.clicked.connect(
                        lambda _, button=buttons[index]: self.handle_drawing_button(
                            button)
                    )

                # TODO: check to checkbox from combobox
                else:
                    button = QtWidgets.QComboBox()
                    buttons_list = list(buttons)
                    button.addItems(buttons.get(buttons_list[index]))
                    button_label = QtWidgets.QLabel(buttons_list[index])
                    button.currentTextChanged.connect(
                        lambda text, button=buttons_list[index]: self.handle_video_button(
                            text, button)
                    )
                    controls_grid.addWidget(button_label, j, i)

                controls_grid.addWidget(button, j, i+1)

        return controls_grid

    def handle_drawing_button(self, button_name):
        print(f"{button_name} clicked")
        self.drawingview.set_current_mode(button_name)

    def handle_video_button(self, text, button_name):
        print(f"{text} {button_name}")
        if button_name == "change color-space":
            self.video_thread.set_color_space(text)
        if text == "boost saturation":
            self.video_thread.set_color_space("HSV")
            self.video_thread.saturation_booster(1.5)
        if button_name == "change video resolution":
            self.video_thread.set_resolution(text.split("x"))
        if text == "color selection":
            self.video_thread.set_color_selection()
        if text == "edge detector":
            self.video_thread.set_edge_detection()
        if text == "sharpen":
            self.video_thread.set_sharpen()
        if text == "erosion":
            self.video_thread.add_filter(text)
        if text == "dilation":
            self.video_thread.add_filter(text)
        if text == "threshold":
            self.video_thread.add_filter(text)
        if text == "":
            self.video_thread.add_filter(text)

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
        # self.video_label.setPixmap(QtGui.QPixmap.fromImage(image))
        self.drawingview.set_video_frame(image)

    @QtCore.Slot('QMediaPlayer::PlaybackState')
    def update_buttons(self, state):
        self.play_action.setEnabled(
            state != QtMultimedia.QMediaPlayer.PlayingState)
        self.pause_action.setEnabled(
            state == QtMultimedia.QMediaPlayer.PlayingState)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])

    widget = Mainframe()
    widget.resize(1280, 720)
    widget.show()

    sys.exit(app.exec())
