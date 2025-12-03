from PySide6 import QtCore, QtGui, QtWidgets


class Drawingview(QtWidgets.QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self.scene)
        self.current_mode = "pen"
        self.background_item = None

        # self.scene.addRect(QtCore.QRectF(0, 0, 100, 100),
        #                    QtGui.QPen(QtCore.Qt.black))

        self.drawing = False
        self.start_point = None
        self.last_point = None
        self.drawing_items = []

        # self.setInteractive(True)

        print("drawing view created")

    def set_current_mode(self, mode):
        self.current_mode = mode
        if mode == "select":
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.RubberBandDrag)
        # TODO: fix
        elif mode == "bin":
            print(self.drawing_items)
            self.scene.removeItems(self.drawing_items.pop())

    def set_video_frame(self, qimage):
        pixmap = QtGui.QPixmap.fromImage(qimage)
        if self.background_item:
            self.scene.removeItem(self.background_item)

        self.background_item = self.scene.addPixmap(pixmap)
        self.background_item.setZValue(-100)

    def mousePressEvent(self, event):
        if self.current_mode == "pen":
            self.last_point = self.mapToScene(event.position().toPoint())
            self.drawing = True
            self.current_drawing_items = []

    def mouseMoveEvent(self, event):
        if self.drawing and self.current_mode == "pen":
            current_point = self.mapToScene(event.position().toPoint())
            line = QtWidgets.QGraphicsLineItem(
                self.last_point.x(), self.last_point.y(),
                current_point.x(), current_point.y())
            line.setPen(QtGui.QPen(QtCore.Qt.blue))
            self.scene.addItem(line)
            self.current_drawing_items.append(line)

            self.last_point = current_point

        elif self.current_mode == "line":
            # TODO: self.last_point?
            if self.start_point is None:
                self.start_point = self.mapToScene(event.position().toPoint())
            else:
                end_point = self.mapToScene(event.position().toPoint())
                line = QtWidgets.QGraphicsLineItem(self.start_point)

    def mouseReleaseEvent(self, event):
        if self.current_mode == "pen":
            self.drawing = False
            self.drawing_items.append(self.current_drawing_items)
        self.start_point = None
