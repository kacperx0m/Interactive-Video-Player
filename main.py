from PySide6 import QtCore, QtWidgets, QtGui, QtMultimedia
import sys
from drawingview import Drawingview
from videothread import Thread


class Mainframe(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()

        main_layout = QtWidgets.QVBoxLayout(self)
        self.stacked_widget = QtWidgets.QStackedWidget()
        main_layout.addWidget(self.stacked_widget)

        # Page 0: welcome and choose
        self.welcome_page = self.create_welcome_page()
        self.stacked_widget.addWidget(self.welcome_page)

        # Page 1: video and controls
        self.video_page = self.create_video_page()
        self.stacked_widget.addWidget(self.video_page)

        self.video_thread = Thread()
        self.video_thread.update_frame.connect(self.set_image)

    def create_video_page(self):
        widget = QtWidgets.QWidget()
        main_layout = QtWidgets.QHBoxLayout(widget)
        video_layout = QtWidgets.QVBoxLayout()
        options_layout = QtWidgets.QVBoxLayout()

        self.drawingview = Drawingview()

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

        video_layout.addWidget(self.drawingview)
        video_layout.addLayout(controls_layout)

        # grid_groupbox = QtWidgets.QGroupBox("Options")
        icons_dir, extension = "icons/", ".png"
        buttons = [
            "pen", "line", "square", "circle", "text",
            "select", "move", "resize", "bin"
        ]
        dimensions = (2, 5)
        drawing_options_layout = self.create_controls_grid(
            icons_dir, extension, buttons, dimensions)

        buttons = {
            "change color-space": ["RGB", "HSV", "GRAY"],
            "change video resolution": ["1920x1080", "1280x720", "854x480"],
            "add filter": ["boost saturation", "color selection",
                           "edge detector", "sharpen", "erosion",
                           "dilation", "threshold"]
        }
        dimensions = (1, 3)
        video_options_layout = self.create_controls_grid(
            None, None, buttons, dimensions
        )
        self.video_controls["change color-space"]["RGB"].setChecked(True)
        self.video_controls["change video resolution"]["1920x1080"].setChecked(
            True)

        options_layout.addLayout(drawing_options_layout)
        options_layout.addLayout(video_options_layout)

        options_layout.addStretch()
        go_back_button = QtWidgets.QPushButton("Go back")
        go_back_button.clicked.connect(self.go_back)
        options_layout.addWidget(
            go_back_button, alignment=QtCore.Qt.AlignRight)

        main_layout.addLayout(video_layout)
        main_layout.addLayout(options_layout)

        return widget

    def create_controls_grid(
            self,
            icons_dir: str,
            extension: str,
            buttons: list | dict,
            dimensions: tuple
    ):
        controls_grid = QtWidgets.QGridLayout(self)
        controls_grid.setRowStretch(10, 10)
        self.video_controls = {"change color-space": {},
                               "change video resolution": {},
                               "add filter": {}}

        for i in range(dimensions[0]):  # columns
            line_count = 0
            for j in range(dimensions[1]):  # rows
                index = i*dimensions[1] + j
                if index >= len(buttons):
                    break

                if icons_dir:
                    button = QtWidgets.QPushButton()
                    print(f"added {buttons[index]}")
                    button.setIcon(
                        QtGui.QIcon(
                            icons_dir+buttons[index]+extension
                        )
                    )
                    button.clicked.connect(
                        lambda _, button=buttons[index]: self.handle_drawing_button(
                            button)
                    )
                    controls_grid.addWidget(button, j, i+1)
                else:
                    elements_per_column = 3
                    buttons_list = list(buttons)
                    current_name = buttons_list[index]
                    button_label = QtWidgets.QLabel()
                    controls_grid.addWidget(
                        button_label, line_count, i)
                    line_count += 1
                    for idx, value in enumerate(buttons[current_name]):
                        button = QtWidgets.QCheckBox(value)
                        button.clicked.connect(
                            lambda value, text=value: self.handle_video_button(
                                value, text)
                        )
                        self.video_controls[current_name][value] = button
                        column = idx % elements_per_column
                        add_line = idx // elements_per_column
                        controls_grid.addWidget(
                            button, line_count+add_line, i+column)
                    line_count += 1 + add_line

        return controls_grid

    def handle_drawing_button(self, button_name: str):
        print(f"{button_name} clicked")
        self.drawingview.set_current_mode(button_name)

    def handle_video_button(self, checked: bool, text: str):
        if text in ["RGB", "HSV", "GRAY"]:
            self.video_thread.set_color_space(text)
            self.video_thread.apply_changes_to_frame()
            for name, checkbox in self.video_controls["change color-space"].items():
                if name != text:
                    checkbox.setChecked(False)
                elif not checked:
                    checkbox.setChecked(True)
        elif checked and text in ["1920x1080", "1280x720", "854x480"]:
            self.video_thread.set_resolution(text.split("x"))
            self.video_thread.apply_changes_to_frame()
            for name, checkbox in self.video_controls["change video resolution"].items():
                if name != text:
                    checkbox.setChecked(False)
                elif not checked:
                    checkbox.setChecked(True)
        else:
            if text in ["threshold", "erosion", "dilation", "edge detector"]:
                self.video_thread.set_color_space("GRAY")
                self.video_controls["change color-space"]["GRAY"].setChecked(
                    True)
                for name, cb in self.video_controls["change color-space"].items():
                    if name != "GRAY":
                        cb.setChecked(False)
            self.video_thread.toggle_filter(text, checked)
            self.video_thread.apply_changes_to_frame()

    def create_welcome_page(self):
        widget = QtWidgets.QWidget()
        layout = QtWidgets.QVBoxLayout(widget)
        self.video_button = QtWidgets.QPushButton("Load video")
        self.video_button.setSizePolicy(
            QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.camera_button = QtWidgets.QPushButton("Load image from camera")
        self.camera_button.setSizePolicy(
            QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Fixed)
        self.welcome_text = QtWidgets.QLabel(
            "Choose a mode", margin=30)
        font = self.welcome_text.font()
        font.setPointSize(18)
        self.welcome_text.setFont(font)

        layout.addStretch()
        layout.addWidget(self.welcome_text, alignment=QtCore.Qt.AlignHCenter)
        layout.addWidget(self.video_button, alignment=QtCore.Qt.AlignHCenter)
        layout.addWidget(self.camera_button, alignment=QtCore.Qt.AlignHCenter)
        layout.addStretch()

        self.video_button.clicked.connect(self.video_clicked)
        self.camera_button.clicked.connect(self.camera_clicked)

        return widget

    @QtCore.Slot()
    def video_clicked(self):
        filters = "Video files (*.mp4 *.avi *.mkv *.mov)"
        self.stacked_widget.setCurrentIndex(1)
        filename, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "choose video file", "", filters)
        if filename:
            if self.video_thread.isRunning():
                self.video_thread.stop()
                self.video_thread.wait()
            self.video_thread.set_source(filename)
            self.video_thread.preload()
        else:
            return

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

    @QtCore.Slot(QtGui.QImage)
    def set_image(self, image):
        self.drawingview.set_video_frame(image)

    @QtCore.Slot('QMediaPlayer::PlaybackState')
    def update_buttons(self, state):
        self.play_action.setEnabled(
            state != QtMultimedia.QMediaPlayer.PlayingState)
        self.pause_action.setEnabled(
            state == QtMultimedia.QMediaPlayer.PlayingState)

    @QtCore.Slot()
    def go_back(self):
        if self.video_thread.isRunning():
            self.video_thread.pause(True)
            self.video_thread.stop()
            self.video_thread.wait()
        self.drawingview.reset_background_item()
        self.stacked_widget.setCurrentIndex(0)


if __name__ == "__main__":
    app = QtWidgets.QApplication([])

    widget = Mainframe()
    widget.resize(1700, 800)
    # TODO: allow for resizing
    widget.setFixedSize(widget.size())
    widget.show()

    sys.exit(app.exec())
