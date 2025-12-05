from PySide6 import QtCore, QtGui, QtWidgets


class Drawingview(QtWidgets.QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self.scene)
        self.setFixedSize(1282, 722)
        # TODO: fix margins
        self.setSceneRect(0, 0, 1280, 720)
        self.setViewportMargins(0, 0, 0, 0)
        self.current_mode = "pen"
        self.background_item = None

        self.drawing = False
        self.start_point = None
        self.last_point = None
        self.drawing_items_groups = []
        self.preview_shape = None
        self.selected_item = None

        print("drawing view created")

    def set_current_mode(self, mode):
        self.current_mode = mode
        if mode == "select":
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.RubberBandDrag)
        elif mode == "move":
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.NoDrag)
        elif mode == "bin":
            # TODO: handle empty list
            group = self.drawing_items_groups.pop()
            for item in list(group.childItems()):
                print(item.flags())
                self.scene.removeItem(item)
            self.scene.destroyItemGroup(group)
        else:
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.NoDrag)

    def set_video_frame(self, qimage):
        pixmap = QtGui.QPixmap.fromImage(qimage)
        if self.background_item:
            self.scene.removeItem(self.background_item)

        self.background_item = self.scene.addPixmap(pixmap)
        self.background_item.setZValue(-100)

    def mousePressEvent(self, event):
        if self.current_mode in ["pen", "line", "square", "circle"]:
            self.start_point = self.mapToScene(event.position().toPoint())
            self.drawing = True
            self.current_drawing_group = self.scene.createItemGroup([])
        else:
            super().mousePressEvent(event)
            print("Selected:", self.scene.selectedItems())

    def mouseMoveEvent(self, event):
        if self.drawing and self.current_mode == "pen":
            current_point = self.mapToScene(event.position().toPoint())
            line = QtWidgets.QGraphicsLineItem(
                self.start_point.x(), self.start_point.y(),
                current_point.x(), current_point.y())
            line.setPen(QtGui.QPen(QtCore.Qt.blue))
            line.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
            line.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            self.scene.addItem(line)
            self.current_drawing_group.addToGroup(line)

            self.start_point = current_point

        if self.preview_shape:
            self.scene.removeItem(self.preview_shape)

        if self.current_mode in ["line", "square", "circle"]:
            self.shape_handler(event, self.current_mode)

        if self.current_mode not in ["pen", "line", "square", "circle"]:
            super().mouseMoveEvent(event)

    def shape_handler(self, event, shape: str):
        if self.start_point is None:
            self.start_point = self.mapToScene(event.position().toPoint())
        else:
            end_point = self.mapToScene(event.position().toPoint())
            if shape == "line":
                self.preview_shape = QtWidgets.QGraphicsLineItem(
                    self.start_point.x(), self.start_point.y(),
                    end_point.x(), end_point.y())

            elif shape in ["square", "circle"]:
                x = min(self.start_point.x(), end_point.x())
                y = min(self.start_point.y(), end_point.y())
                width = abs(self.start_point.x() - end_point.x())
                height = abs(self.start_point.y() - end_point.y())

                if shape == "square":
                    self.preview_shape = QtWidgets.QGraphicsRectItem(
                        x, y, width, height
                    )
                elif shape == "circle":
                    self.preview_shape = QtWidgets.QGraphicsEllipseItem(
                        x, y, width, height
                    )

            self.preview_shape.setPen(QtGui.QPen(QtCore.Qt.blue))
            self.preview_shape.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
            self.preview_shape.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
            self.scene.addItem(self.preview_shape)

    def mouseReleaseEvent(self, event):
        if self.current_mode == "pen":
            self.drawing = False
            self.drawing_items_groups.append(self.current_drawing_group)

        if self.preview_shape:
            self.drawing = False
            self.current_drawing_group.addToGroup(self.preview_shape)
            self.drawing_items_groups.append(self.current_drawing_group)
            self.preview_shape = None
        self.start_point = None

        if self.current_mode not in ["pen", "line", "square", "circle"]:
            super().mouseReleaseEvent(event)
            print("Selected:", self.scene.selectedItems())
