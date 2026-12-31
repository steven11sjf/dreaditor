from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QPainter, QPainterPath, QPen, QPolygonF
from PySide6.QtWidgets import QGraphicsItem, QStyleOptionGraphicsItem, QWidget

from dreaditor.config import CurrentConfiguration
from dreaditor.utils import vector2f

PEN = QPen(QColor(0, 0, 0, 255), 5.0)
BRUSH = QBrush(QColor(64, 64, 64, 128))
DEFAULT_COLOR = QColor(76, 87, 91, 255)


class MapGeometry(QGraphicsItem):
    path: QPainterPath
    rect: QRectF
    color: QColor

    def __init__(
        self,
        verts: list[list[float]],
        indices: list[list[int]],
        color: QColor | None,
        z: float,
        parent: QGraphicsItem | None = ...,
    ):
        super().__init__(parent)

        if len(indices) % 3 != 0:
            raise ValueError("Index Buffer should be divisible by 3! len=%s", len(indices))

        self.setZValue(z)

        minimum = QPointF(math.inf, math.inf)
        maximum = QPointF(-math.inf, -math.inf)
        vbuf = []

        self.color = color if color else DEFAULT_COLOR

        # convert all verts to QPointF, get the min/max for the bounding rect
        for v in verts:
            vbuf.append(vector2f(v))

            if v[0] < minimum.x():
                minimum.setX(v[0])
            if v[0] > maximum.x():
                maximum.setX(v[0])
            if v[1] < minimum.y():
                minimum.setY(v[1])
            if v[1] > maximum.y():
                maximum.setY(v[1])

        # combine all triangles into a single path, since a draw call per triangle is very slow with OpenGL
        path = QPainterPath()
        path.setFillRule(Qt.FillRule.WindingFill)
        for i in range(0, len(indices), 3):
            p1, p2, p3 = (vbuf[idx] for idx in indices[i : i + 3])

            # use the same orientation for every triangle so that overlapping ones don't cancel out
            if (p2.x() - p1.x()) * (p3.y() - p1.y()) < (p2.y() - p1.y()) * (p3.x() - p1.x()):
                p2, p3 = p3, p2

            path.addPolygon(QPolygonF([p1, p2, p3]))
            path.closeSubpath()

        self.path = path
        self.vertex_buffer = vbuf

        minimum = minimum - QPointF(0.1, 0.1)
        maximum = maximum + QPointF(0.1, 0.1)
        self.rect = QRectF(minimum, maximum)

    def paint(
        self, painter: QPainter | None, option: QStyleOptionGraphicsItem | None, widget: QWidget | None = ...
    ) -> None:
        if not CurrentConfiguration["paintGeometry"]:
            return

        painter.fillPath(self.path, QBrush(self.color))

    def boundingRect(self) -> QRectF:
        return self.rect
