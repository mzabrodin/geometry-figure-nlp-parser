import math
import tkinter as tk
from typing import Tuple

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from app.extensions import fmt
from app.solving.keys import Keys


class TriangleVisualizer:
    def __init__(self, triangle, task_text):
        self.triangle = triangle
        self.task_text = task_text

    def _calculate_coordinates(self):
        if not (self.triangle.side_A and self.triangle.side_B and self.triangle.side_C):
            return None
        if not (
            self.triangle.angle_A and self.triangle.angle_B and self.triangle.angle_C
        ):
            return None

        c = self.triangle.side_C
        b = self.triangle.side_B
        angle_A_radians = math.radians(self.triangle.angle_A)

        Ax, Ay = 0.0, 0.0
        Bx, By = float(c), 0.0
        Cx = b * math.cos(angle_A_radians)
        Cy = b * math.sin(angle_A_radians)

        return (Ax, Ay), (Bx, By), (Cx, Cy)

    def _get_info_text(self, is_valid) -> str:
        target = self.triangle.extracted_info.target
        answer_value = self.triangle.get_answer()

        if not target:
            result_text = f"Результат: {answer_value}"
        else:
            result_text = f"{target.capitalize()}: {answer_value}"

        if not is_valid:
            warning = "\n\nНедостатньо даних для візуалізації трикутника"
            return result_text + warning

        return result_text

    @classmethod
    def _midpoint(cls, point_a, point_b) -> Tuple[float, float]:
        return (point_a[0] + point_b[0]) / 2, (point_a[1] + point_b[1]) / 2

    def _get_medians(self, point_a, point_b, point_c) -> Tuple[Tuple, Tuple, Tuple]:
        midpoint_a = self._midpoint(point_b, point_c)
        midpoint_b = self._midpoint(point_a, point_c)
        midpoint_c = self._midpoint(point_a, point_b)

        return (point_a, midpoint_a), (point_b, midpoint_b), (point_c, midpoint_c)

    @classmethod
    def _height_point(cls, point_a, point_b, point_c) -> Tuple[float, float]:
        x0, y0 = point_a
        x1, y1 = point_b
        x2, y2 = point_c

        dx = x2 - x1
        dy = y2 - y1
        d = dx * dx + dy * dy
        if d == 0:
            return point_b

        a = (dx * (x0 - x1) + dy * (y0 - y1)) / d
        x = x1 + a * dx
        y = y1 + a * dy

        return x, y

    def _get_heights(self, point_a, point_b, point_c) -> Tuple[Tuple, Tuple, Tuple]:
        height_point_a = self._height_point(point_a, point_b, point_c)
        height_point_b = self._height_point(point_b, point_a, point_c)
        height_point_c = self._height_point(point_c, point_a, point_b)

        return (
            (point_a, height_point_a),
            (point_b, height_point_b),
            (point_c, height_point_c),
        )

    @classmethod
    def _bisector_point(
        cls, point_a, point_b, side_a_len, side_b_len
    ) -> Tuple[float, float]:
        k = side_a_len / side_b_len
        x = (point_a[0] + k * point_b[0]) / (1 + k)
        y = (point_a[1] + k * point_b[1]) / (1 + k)

        return x, y

    def _get_bisectors(self, a, b, c) -> Tuple[Tuple, Tuple, Tuple]:
        a_len = self.triangle.side_A
        b_len = self.triangle.side_B
        c_len = self.triangle.side_C

        bisector_point_a = self._bisector_point(b, c, c_len, b_len)
        bisector_point_b = self._bisector_point(a, c, c_len, a_len)
        bisector_point_c = self._bisector_point(a, b, b_len, a_len)

        return (a, bisector_point_a), (b, bisector_point_b), (c, bisector_point_c)

    def draw(self) -> None:
        coordinates = self._calculate_coordinates()
        is_valid = coordinates is not None

        root = tk.Tk()
        root.title("Triangle Visualizer")
        root.geometry("700x750")

        main_frame = tk.Frame(root, bg="white")
        main_frame.pack(fill="both", expand=True)

        task_frame = tk.Frame(
            main_frame, bg="white", bd=1, relief="solid", padx=10, pady=10
        )
        task_frame.pack(fill="x", padx=10, pady=5)

        arial = ("Arial", 10)
        arial_bold = ("Arial", 10, "bold")

        tk.Label(task_frame, text="Умова задачі:", font=arial_bold, bg="white").pack(
            anchor="w"
        )
        tk.Label(
            task_frame,
            text=self.task_text,
            font=arial,
            bg="white",
            wraplength=650,
            justify="left",
        ).pack(anchor="w")

        info_frame = tk.Frame(
            main_frame, bg="white", bd=1, relief="solid", padx=10, pady=10
        )
        info_frame.pack(fill="x", padx=10, pady=10)

        info_text_str = self._get_info_text(is_valid)
        tk.Label(
            info_frame,
            text=info_text_str,
            font=arial_bold,
            bg="white",
            justify="center",
        ).pack()

        fig = Figure(figsize=(5, 5), dpi=100)
        ax = fig.add_subplot(111)
        ax.set_aspect("equal")

        if is_valid:
            A, B, C = coordinates

            x_values = [A[0], B[0], C[0], A[0]]
            y_values = [A[1], B[1], C[1], A[1]]

            ax.plot(x_values, y_values, color="black", linewidth=2, zorder=2)
            ax.fill(x_values, y_values, color="gray", alpha=0.1, zorder=1)
            ax.scatter(
                [A[0], B[0], C[0]], [A[1], B[1], C[1]], color="black", s=40, zorder=5
            )

            target = self.triangle.extracted_info.target
            lines_to_draw = []
            line_color = None

            if target == Keys.MEDIAN:
                lines_to_draw = self._get_medians(A, B, C)
                line_color = "red"
            elif target == Keys.HEIGHT:
                lines_to_draw = self._get_heights(A, B, C)
                line_color = "purple"
            elif target == Keys.BISECTOR:
                lines_to_draw = self._get_bisectors(A, B, C)
                line_color = "yellow"

            for p1, p2 in lines_to_draw:
                ax.plot(
                    [p1[0], p2[0]],
                    [p1[1], p2[1]],
                    color=line_color,
                    linestyle="--",
                    linewidth=1.5,
                    zorder=3,
                )

            offset = max(self.triangle.side_C, self.triangle.side_B) * 0.06

            ax.text(A[0] - offset, A[1] - offset, "A", color="black", fontweight="bold")
            ax.text(B[0] + offset, B[1] - offset, "B", color="black", fontweight="bold")
            ax.text(C[0], C[1] + offset, "C", color="black", fontweight="bold")

            ax.text(
                (A[0] + B[0]) / 2,
                (A[1] + B[1]) / 2 - offset,
                f"c={fmt(self.triangle.side_C)}",
                color="black",
                ha="center",
                fontsize=9,
            )
            ax.text(
                (B[0] + C[0]) / 2 + offset,
                (B[1] + C[1]) / 2,
                f"a={fmt(self.triangle.side_A)}",
                color="black",
                ha="left",
                fontsize=9,
            )
            ax.text(
                (A[0] + C[0]) / 2 - offset,
                (A[1] + C[1]) / 2,
                f"b={fmt(self.triangle.side_B)}",
                color="black",
                ha="right",
                fontsize=9,
            )

            ax.text(
                A[0] + offset / 2,
                A[1] + offset / 2,
                f"{fmt(self.triangle.angle_A, 0)}°",
                fontsize=8,
            )
            ax.text(
                B[0] - offset * 1.5,
                B[1] + offset / 2,
                f"{fmt(self.triangle.angle_B, 0)}°",
                fontsize=8,
            )
            ax.text(
                C[0],
                C[1] - offset,
                f"{fmt(self.triangle.angle_C, 0)}°",
                fontsize=8,
                ha="center",
            )

            all_points_x = [p[0] for p in coordinates]
            all_points_y = [p[1] for p in coordinates]

            for p1, p2 in lines_to_draw:
                all_points_x.extend([p1[0], p2[0]])
                all_points_y.extend([p1[1], p2[1]])

            min_x, max_x = min(all_points_x), max(all_points_x)
            min_y, max_y = min(all_points_y), max(all_points_y)

            margin_x = (max_x - min_x) * 0.15 if max_x != min_x else 1.0
            margin_y = (max_y - min_y) * 0.15 if max_y != min_y else 1.0

            margin = max(margin_x, margin_y, 1.0)

            ax.set_xlim(min_x - margin, max_x + margin)
            ax.set_ylim(min_y - margin, max_y + margin)

        ax.grid(True, linestyle="--", alpha=0.5)
        ax.set_axis_off()

        canvas_frame = tk.Frame(main_frame, bg="white", bd=2, relief="sunken")
        canvas_frame.pack(fill="both", expand=True, padx=10, pady=5)

        canvas_widget = FigureCanvasTkAgg(fig, master=canvas_frame)
        canvas_widget.draw()
        canvas_widget.get_tk_widget().pack(fill="both", expand=True)

        root.mainloop()
