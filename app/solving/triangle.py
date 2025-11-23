import math
from typing import Optional, List

from app.extensions import fmt, fmt_segments, fmt_list
from app.extracting.extracted_info import ExtractedInfo
from app.solving.features import Features
from app.solving.figure import Figure
from app.solving.keys import Keys


class Triangle(Figure):
    def __init__(self, extracted_info: ExtractedInfo):
        super().__init__(extracted_info)

        self.is_possible: Optional[bool] = None

        self.side_A: Optional[float] = None
        self.side_B: Optional[float] = None
        self.side_C: Optional[float] = None

        self.angle_A: Optional[float] = None
        self.angle_B: Optional[float] = None
        self.angle_C: Optional[float] = None

        self.perimeter: Optional[float] = None
        self.area: Optional[float] = None

        self.equilateral: Optional[bool] = None
        self.isosceles: Optional[bool] = None
        self.scalene: Optional[bool] = None

        self.right: Optional[bool] = None
        self.acute: Optional[bool] = None
        self.obtuse: Optional[bool] = None

        self.median_A: Optional[float] = None
        self.median_B: Optional[float] = None
        self.median_C: Optional[float] = None

        self.bisector_A: Optional[float] = None
        self.bisector_B: Optional[float] = None
        self.bisector_C: Optional[float] = None

        self.height_A: Optional[float] = None
        self.height_B: Optional[float] = None
        self.height_C: Optional[float] = None

        self._temp_sides: List[float] = list()
        self._temp_angles: List[float] = list()

        self._answer: Optional[float | str] = None

        self._load_information()
        self._calculate()
        self._answer = self._calculate_answer()

    def get_answer(self) -> Optional[float | str]:
        return self._answer

    def _load_information(self) -> None:
        sides = []
        sides.extend(self.extracted_info.get_values(Keys.SIDE))
        sides.extend(self.extracted_info.get_values(Keys.LEG))
        sides.extend(self.extracted_info.get_values(Keys.HYPOTENUSE))
        sides.extend(self.extracted_info.get_values(Keys.BASE))

        lateral = self.extracted_info.get_values(Keys.LATERAL)
        if lateral:
            sides.extend([lateral[0], lateral[0]])

        self._temp_sides = sides
        if len(self._temp_sides) > 3:
            self._temp_sides.sort()
            self._temp_sides = self._temp_sides[:3]
        else:
            self._temp_sides.sort()

        if len(self._temp_sides) == 3:
            self.side_A, self.side_B, self.side_C = self._temp_sides

        self._temp_angles.extend(self.extracted_info.get_values(Keys.ANGLE))
        self._temp_angles.sort()

        if len(self._temp_angles) > 3:
            self._temp_angles = self._temp_angles[:3]

        if len(self._temp_angles) == 3:
            self.angle_A, self.angle_B, self.angle_C = self._temp_angles

        perimeter = self.extracted_info.get_values(Keys.PERIMETER)
        if perimeter:
            self.perimeter = perimeter[0]

        area = self.extracted_info.get_values(Keys.AREA)
        if area:
            self.area = area[0]

        features = self.extracted_info.features

        if Features.EQUILATERAL in features:
            self.equilateral = True
            self.isosceles = True
            self.acute = True

            if not self._temp_angles:
                self._temp_angles = [60.0, 60.0, 60.0]
                self.angle_A = self.angle_B = self.angle_C = 60.0

            if self._temp_sides:
                val = self._temp_sides[0]
                self._temp_sides = [val, val, val]
                self.side_A = self.side_B = self.side_C = val

        if (
            Features.ISOSCELES in features
            or self.extracted_info.get_values(Keys.BASE)
            or self.extracted_info.get_values(Keys.LATERAL)
        ):
            self.isosceles = True

        if (
            Features.RIGHT in features
            or self.extracted_info.get_values(Keys.HYPOTENUSE)
            or self.extracted_info.get_values(Keys.LEG)
        ):
            self.right = True

            has_right_angle = any(math.isclose(a, 90.0) for a in self._temp_angles)
            if not has_right_angle and len(self._temp_angles) < 3:
                self._temp_angles.append(90.0)
                self._temp_angles.sort()
                if len(self._temp_angles) == 3:
                    self.angle_A, self.angle_B, self.angle_C = self._temp_angles

        has_right_angle = any(math.isclose(a, 90.0) for a in self._temp_angles)
        if has_right_angle:
            self.right = True

        if Features.ACUTE in features:
            self.acute = True
        if Features.OBTUSE in features:
            self.obtuse = True

    def _is_possible(self) -> None:
        sides = [
            side for side in (self.side_A, self.side_B, self.side_C) if side is not None
        ]
        angles = [
            angle
            for angle in (self.angle_A, self.angle_B, self.angle_C)
            if angle is not None
        ]

        if any(angle <= 0.0 or angle >= 180 for angle in angles):
            self.is_possible = False
            return

        if len(sides) == 3:
            if self.side_A + self.side_B <= self.side_C:
                self.is_possible = False
                return

        if len(angles) == 3:
            if not math.isclose(sum(angles), 180.0):
                self.is_possible = False
                return

        if self.right:
            if self.angle_C is not None and not math.isclose(self.angle_C, 90.0):
                self.is_possible = False
                return

            if len(sides) == 3:
                if not math.isclose(self.side_C**2, self.side_A**2 + self.side_B**2):
                    self.is_possible = False
                    return

        self.is_possible = True

    def _calculate(self) -> None:
        max_iterations = 3
        for _ in range(max_iterations):
            self._calculate_sides()
            self._calculate_angles()
            self._calculate_perimeter()
            self._calculate_area()

        self._calculate_metrics()
        self._calculate_type()
        self._is_possible()

    def _calculate_perimeter(self) -> None:
        if self.side_A and self.side_B and self.side_C:
            self.perimeter = self.side_A + self.side_B + self.side_C

    def _calculate_area(self) -> None:
        if self.area:
            return

        if self.right and self.side_A and self.side_B:
            self.area = 0.5 * self.side_A * self.side_B
            return

        if self.isosceles and self.side_C and self.side_A:
            try:
                if self.side_A > self.side_C / 2:
                    height = math.sqrt(self.side_A**2 - (self.side_C / 2) ** 2)
                    self.area = 0.5 * self.side_C * height
                    return
            except ValueError:
                pass

        if self.side_A and self.side_B and self.side_C:
            p = (self.side_A + self.side_B + self.side_C) / 2
            try:
                squared_area = (
                    p * (p - self.side_A) * (p - self.side_B) * (p - self.side_C)
                )
                if squared_area > 0:
                    self.area = math.sqrt(squared_area)
            except ValueError:
                pass

    def _calculate_sides(self) -> None:
        if self.perimeter and len(self._temp_sides) == 2:
            missing_side = self.perimeter - sum(self._temp_sides)
            if missing_side > 0:
                self._temp_sides.append(missing_side)

        elif self.right:
            if len(self._temp_sides) == 2:
                legs = self.extracted_info.get_values(Keys.LEG)
                hypotenuse = self.extracted_info.get_values(Keys.HYPOTENUSE)
                a, b = sorted(self._temp_sides)

                if len(legs) == 2 or (
                    not hypotenuse and self.extracted_info.target == Keys.HYPOTENUSE
                ):
                    c = math.sqrt(a**2 + b**2)
                    self._temp_sides.append(c)
                elif (len(hypotenuse) == 1) or (self.extracted_info.target == Keys.LEG):
                    c_side = b
                    leg = a
                    other_leg = math.sqrt(max(0, c_side**2 - leg**2))
                    self._temp_sides.append(other_leg)
                else:
                    c = math.sqrt(a**2 + b**2)
                    self._temp_sides.append(c)

            elif self.isosceles and len(self._temp_sides) == 1:
                side = self._temp_sides[0]
                if self.extracted_info.get_values(
                    Keys.BASE
                ) or self.extracted_info.get_values(Keys.HYPOTENUSE):
                    leg = side / math.sqrt(2)
                    self._temp_sides = [leg, leg, side]
                else:
                    hypotenuse = side * math.sqrt(2)
                    self._temp_sides = [side, side, hypotenuse]

        if len(self._temp_sides) == 2 and len(self._temp_angles) >= 1:
            side_A, side_B = self._temp_sides
            angle = self._temp_angles[0]
            side_C = math.sqrt(
                side_A**2
                + side_B**2
                - 2 * side_A * side_B * math.cos(math.radians(angle))
            )
            self._temp_sides.append(side_C)

        if len(self._temp_sides) >= 3:
            self._temp_sides.sort()
            self.side_A, self.side_B, self.side_C = self._temp_sides[:3]

    def _calculate_angles(self) -> None:
        if len(self._temp_angles) == 2:
            missing_angle = 180.0 - sum(self._temp_angles)
            if missing_angle > 0:
                self._temp_angles.append(missing_angle)

        if self.side_A and self.side_B and self.side_C and len(self._temp_angles) < 3:
            try:
                a, b, c = self.side_A, self.side_B, self.side_C
                cos_A = (b**2 + c**2 - a**2) / (2 * b * c)
                angle_A = math.degrees(math.acos(max(-1, min(1, cos_A))))

                cos_B = (a**2 + c**2 - b**2) / (2 * a * c)
                angle_B = math.degrees(math.acos(max(-1, min(1, cos_B))))

                angle_C = 180.0 - angle_A - angle_B
                self._temp_angles = [angle_A, angle_B, angle_C]
            except ValueError:
                pass

        if len(self._temp_angles) >= 3:
            self._temp_angles.sort()
            self.angle_A, self.angle_B, self.angle_C = self._temp_angles[:3]

    def _calculate_metrics(self) -> None:
        if not (self.side_A and self.side_B and self.side_C):
            return
        a, b, c = self.side_A, self.side_B, self.side_C
        p = (a + b + c) / 2

        if self.area:
            self.height_A = (2 * self.area) / a
            self.height_B = (2 * self.area) / b
            self.height_C = (2 * self.area) / c

        self.median_A = 0.5 * math.sqrt(max(0, 2 * b**2 + 2 * c**2 - a**2))
        self.median_B = 0.5 * math.sqrt(max(0, 2 * a**2 + 2 * c**2 - b**2))
        self.median_C = 0.5 * math.sqrt(max(0, 2 * a**2 + 2 * b**2 - c**2))

        try:
            self.bisector_A = (2 * math.sqrt(b * c * p * (p - a))) / (b + c)
            self.bisector_B = (2 * math.sqrt(a * c * p * (p - b))) / (a + c)
            self.bisector_C = (2 * math.sqrt(a * b * p * (p - c))) / (a + b)
        except (ValueError, ZeroDivisionError):
            pass

    def _calculate_type(self) -> None:
        if self.angle_C:
            if math.isclose(self.angle_C, 90.0):
                self.right = True
            elif self.angle_C > 90.1:
                self.obtuse = True
            elif self.angle_C < 89.9:
                self.acute = True

        if self.side_A and self.side_B and self.side_C:
            if math.isclose(self.side_A, self.side_C):
                self.equilateral = True
                self.isosceles = True
                self.scalene = False
            elif math.isclose(self.side_A, self.side_B) or math.isclose(
                self.side_B, self.side_C
            ):
                self.isosceles = True
                self.scalene = False
            else:
                self.scalene = True

        if self.angle_A and self.angle_B and self.angle_C:
            if math.isclose(self.angle_A, 60.0) and math.isclose(self.angle_C, 60.0):
                self.equilateral = True
                self.isosceles = True
                self.scalene = False
            elif math.isclose(self.angle_A, self.angle_B) or math.isclose(
                self.angle_B, self.angle_C
            ):
                self.isosceles = True
                self.scalene = False
            elif self.scalene is None:
                self.scalene = True

    def _calculate_answer(self) -> Optional[float | str]:
        target = self.extracted_info.target
        if not target:
            return None

        if target == "існування":
            return "Так" if self.is_possible else "Ні"

        if target == Keys.TYPE or target == "тип":
            types = []
            if self.equilateral:
                types.append("рівносторонній")
            elif self.isosceles:
                types.append("рівнобедрений")
            elif self.scalene:
                types.append("різносторонній")

            if self.right:
                types.append("прямокутний")
            elif self.obtuse:
                types.append("тупокутний")
            elif self.acute:
                types.append("гострокутний")
            return ", ".join(types)

        if target == Keys.AREA and self.area is not None:
            return fmt(self.area)

        if target == Keys.PERIMETER and self.perimeter is not None:
            return fmt(self.perimeter)

        if target == Keys.SIDE:
            return fmt_list([self.side_A, self.side_B, self.side_C])

        if target == Keys.HYPOTENUSE:
            return f"{self.side_C:.2f}" if self.right and self.side_C else None

        if target == Keys.LEG:
            return (
                fmt_list([self.side_A, self.side_B])
                if self.right and self.side_A
                else None
            )

        if target == Keys.ANGLE:
            return fmt_list([self.angle_A, self.angle_B, self.angle_C])

        sides = [self.side_A, self.side_B, self.side_C]
        if target == Keys.HEIGHT:
            return fmt_segments([self.height_A, self.height_B, self.height_C], sides)

        if target == Keys.MEDIAN:
            return fmt_segments([self.median_A, self.median_B, self.median_C], sides)

        if target == Keys.BISECTOR:
            return fmt_segments(
                [self.bisector_A, self.bisector_B, self.bisector_C], sides
            )

        return None

    def __str__(self):
        types = []
        if self.equilateral:
            types.append("Рівносторонній")
        elif self.isosceles:
            types.append("Рівнобедрений")
        elif self.scalene:
            types.append("Різносторонній")

        if self.right:
            types.append("Прямокутний")
        elif self.obtuse:
            types.append("Тупокутний")
        elif self.acute:
            types.append("Гострокутний")

        type_str = ", ".join(types) if types else "Невизначений"
        possible_str = (
            "Невизначено"
            if self.is_possible is None
            else ("Так" if self.is_possible else "Ні")
        )

        return (
            f"Чи існує?: {possible_str}\n"
            f"Тип: {type_str}\n"
            f"Сторони: A={fmt(self.side_A)}, B={fmt(self.side_B)}, C={fmt(self.side_C)}\n"
            f"Кути: A={fmt(self.angle_A)}, B={fmt(self.angle_B)}, C={fmt(self.angle_C)}\n"
            f"Периметр={fmt(self.perimeter)}, Площа={fmt(self.area)}\n"
            f"Висота: h_a={fmt(self.height_A)}, h_b={fmt(self.height_B)}, h_c={fmt(self.height_C)}\n"
            f"Медіани: m_a={fmt(self.median_A)}, m_b={fmt(self.median_B)}, m_c={fmt(self.median_C)}\n"
            f"Бісектриси: l_a={fmt(self.bisector_A)}, l_b={fmt(self.bisector_B)}, l_c={fmt(self.bisector_C)}\n"
        )
