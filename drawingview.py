from PySide6 import QtCore, QtGui, QtWidgets


class Drawingview(QtWidgets.QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self.scene)
        self.setFixedSize(1282, 722)
        self.setSceneRect(0, 0, 1280, 720)
        self.setViewportMargins(0, 0, 0, 0)
        self.current_mode = "pen"
        self.background_item = None

        self.drawing = False
        self.start_point = None
        self.last_point = None
        self.drawn_items = []
        self.preview_shape = None
        self.selected_item = None

    def set_current_mode(self, mode):
        self.current_mode = mode
        if mode == "select":
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.RubberBandDrag)
        # elif mode == "move":
        #     self.setDragMode(QtWidgets.QGraphicsView.DragMode.NoDrag)
        elif mode == "bin":
            # TODO: handle empty list
            group = self.drawn_items.pop()
            if not isinstance(type(group), QtWidgets.QGraphicsItem):
                self.scene.removeItem(group)
                return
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
        self.background_item.setAcceptedMouseButtons(QtCore.Qt.NoButton)

    def mousePressEvent(self, event):
        print("PRESS mode:", self.current_mode, "button:", event.button())
        # if self.current_mode in ["select", "move"]:
        #     super().mousePressEvent(event)
        #     print("Selected:", self.scene.selectedItems())
        #     return
        if self.current_mode in ["pen", "line", "square", "circle"]:
            self.start_point = self.mapToScene(event.position().toPoint())
            self.drawing = True
            self.current_drawing_group = self.scene.createItemGroup([])
            self.current_drawing_group.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True
            )
            self.current_drawing_group.setFlag(
                QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True
            )
        elif self.current_mode == "text":
            self.start_point = self.mapToScene(event.position().toPoint())
            # self.current_drawing_group = self.scene.createItemGroup([])
            text = EditableText()
            text.setPos(self.start_point)
            self.scene.addItem(text)
            # self.current_drawing_group.addToGroup(text)
            self.drawn_items.append(text)
        else:
            super().mousePressEvent(event)
            print("Selected:", self.scene.selectedItems())
            return

    def mouseMoveEvent(self, event):
        # if self.current_mode in ["select", "move"]:
        #     super().mouseMoveEvent(event)
        if self.drawing and self.current_mode == "pen":
            current_point = self.mapToScene(event.position().toPoint())
            line = QtWidgets.QGraphicsLineItem(
                self.start_point.x(), self.start_point.y(),
                current_point.x(), current_point.y())
            line.setPen(QtGui.QPen(QtCore.Qt.blue))
            self.scene.addItem(line)
            self.current_drawing_group.addToGroup(line)
            self.start_point = current_point

        if self.preview_shape:
            self.scene.removeItem(self.preview_shape)

        if self.drawing and self.current_mode in ["line", "square", "circle"]:
            self.shape_handler(event, self.current_mode)

        # if self.current_mode not in ["pen", "line", "square", "circle"]:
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
        # if self.current_mode in ["select", "move:"]:
        #     super().mouseReleaseEvent(event)
        #     print("selected release", self.scene.selectedItems())
        if self.current_mode == "pen":
            self.drawing = False
            self.drawn_items.append(self.current_drawing_group)

        if self.preview_shape:
            self.drawing = False
            self.current_drawing_group.addToGroup(self.preview_shape)
            self.drawn_items.append(self.current_drawing_group)
            self.preview_shape = None
        self.start_point = None

        # if self.current_mode not in ["pen", "line", "square", "circle"]:
        super().mouseReleaseEvent(event)
        # print("Selected:", self.scene.selectedItems())
        print("RELEASE mode:", self.current_mode,
              "selected:", self.scene.selectedItems())


class EditableText(QtWidgets.QGraphicsTextItem):
    def __init__(self):
        super().__init__()
        self.setDefaultTextColor(QtCore.Qt.blue)
        self.setFlag(
            QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsSelectable, True)
        self.setFlag(
            QtWidgets.QGraphicsItem.GraphicsItemFlag.ItemIsMovable, True)
        self.enable_edit()

    def enable_edit(self):
        self.setTextInteractionFlags(QtCore.Qt.TextEditorInteraction)
        self.setFocus()

    def focusOutEvent(self, event):
        self.setTextInteractionFlags(QtCore.Qt.NoTextInteraction)
        self.clearFocus()
        super().focusOutEvent(event)

    def mouseDoubleClickEvent(self, event):
        self.enable_edit()
        super().mouseDoubleClickEvent(event)
