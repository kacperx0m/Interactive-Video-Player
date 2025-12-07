from PySide6 import QtCore, QtGui, QtWidgets


class Drawingview(QtWidgets.QGraphicsView):
    def __init__(self):
        super().__init__()
        self.scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self.scene)
        self.setFixedSize(1282, 722)
        self.setSceneRect(0, 0, 1280, 720)
        self.setViewportMargins(0, 0, 0, 0)
        self.setRenderHint(QtGui.QPainter.Antialiasing, True)
        self.setRenderHint(QtGui.QPainter.SmoothPixmapTransform, True)
        self.setOptimizationFlag(
            QtWidgets.QGraphicsView.DontSavePainterState, True)
        self.setViewportUpdateMode(QtWidgets.QGraphicsView.FullViewportUpdate)

        self.current_mode = "pen"
        self.background_item = None
        self.drawing = False
        self.start_point = None
        self.last_point = None
        self.drawn_items = []
        self.preview_shape = None

    def set_current_mode(self, mode: str):
        self.current_mode = mode
        if mode == "select":
            self.setDragMode(QtWidgets.QGraphicsView.DragMode.RubberBandDrag)
        elif mode == "bin":
            if self.scene.selectedItems():
                for el in self.scene.selectedItems():
                    self.scene.removeItem(el)
            else:
                if self.drawn_items:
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

    def set_video_frame(self, qimage: QtGui.QImage):
        pixmap = QtGui.QPixmap.fromImage(qimage)
        if self.background_item:
            self.scene.removeItem(self.background_item)

        self.background_item = self.scene.addPixmap(pixmap)
        self.background_item.setZValue(-100)
        self.background_item.setAcceptedMouseButtons(QtCore.Qt.NoButton)

    def mousePressEvent(self, event):
        print("PRESS mode:", self.current_mode, "button:", event.button())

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
            text = EditableText()
            text.setPos(self.start_point)
            self.scene.addItem(text)
            self.drawn_items.append(text)
        elif self.current_mode == "resize" and self.scene.selectedItems():
            self.resize_start_scales = [item.scale()
                                        for item in self.scene.selectedItems()]
            self.resize_start_pos = event.position().toPoint()
        else:
            super().mousePressEvent(event)
            print("Selected:", self.scene.selectedItems())
            return

    # TODO: change adding, removing from scene to setting shape
    def mouseMoveEvent(self, event):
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

        if self.current_mode == "resize" and self.resize_start_pos:
            distance = event.position().x() - self.resize_start_pos.x()
            factor = 1 + distance / 200
            for item, scale in zip(self.scene.selectedItems(), self.resize_start_scales):
                item.setTransformOriginPoint(item.boundingRect().center())
                item.setScale(max(0.1, scale * factor))

        super().mouseMoveEvent(event)

    # TODO: change adding, removing from scene to setting shape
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
            self.drawn_items.append(self.current_drawing_group)

        if self.current_mode == "resize" and self.resize_start_pos:
            self.resize_start_pos = None
            self.resize_start_scales = None

        if self.preview_shape:
            self.drawing = False
            self.current_drawing_group.addToGroup(self.preview_shape)
            self.drawn_items.append(self.current_drawing_group)
            self.preview_shape = None
        self.start_point = None

        super().mouseReleaseEvent(event)
        # print("RELEASE mode:", self.current_mode,
        #       "selected:", self.scene.selectedItems())

    def reset_background_item(self):
        self.scene.removeItem(self.background_item)
        self.background_item = None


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
