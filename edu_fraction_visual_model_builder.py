"""Fraction Visual Model Builder - draw fractions as bars, pies and number lines."""
from dataclasses import dataclass
from fractions import Fraction
import math


@dataclass(frozen=True)
class VisualFraction:
    numerator: int
    denominator: int

    def __post_init__(self):
        if self.denominator <= 0:
            raise ValueError("denominator must be positive")
        if self.numerator < 0:
            raise ValueError("this visual model handles non-negative fractions")

    @property
    def value(self):
        return Fraction(self.numerator, self.denominator)

    @property
    def simplified(self):
        f = self.value
        return VisualFraction(f.numerator, f.denominator)

    @property
    def mixed(self):
        whole, rem = divmod(self.numerator, self.denominator)
        return whole, rem, self.denominator

    def is_proper(self):
        return self.numerator < self.denominator

    def bar_model(self, width=40):
        """ASCII bar split into denominator parts, numerator shaded."""
        if self.denominator > width:
            raise ValueError("denominator too large for bar width")
        whole, rem, den = self.mixed
        rows = []
        for unit in range(max(1, whole + (1 if rem else 0))):
            cells = []
            for part in range(den):
                filled = unit < whole or (unit == whole and part < rem)
                cells.append("###" if filled else "   ")
            rows.append("|" + "|".join(cells) + "|")
        return "\n".join(rows)

    def pie_model(self):
        """Describe pie slices as angles, useful for drawing elsewhere."""
        slice_degrees = 360 / self.denominator
        return {
            "slices_total": self.denominator,
            "slices_shaded": self.numerator % self.denominator,
            "whole_pies": self.numerator // self.denominator,
            "degrees_per_slice": round(slice_degrees, 2),
            "shaded_degrees": round(slice_degrees * (self.numerator % self.denominator), 2),
        }

    def number_line(self, width=41):
        """Place the fraction on a 0..ceil number line."""
        top = max(1, math.ceil(self.value))
        pos = round(float(self.value) / top * (width - 1))
        line = ["-"] * width
        line[pos] = "*"
        ticks = "".join(str(i) if i * (width - 1) // top == i * (width - 1) // top else " "
                        for i in range(top + 1))
        labels = [" "] * width
        for i in range(top + 1):
            labels[round(i / top * (width - 1))] = str(i)
        return "".join(line) + "\n" + "".join(labels)

    def equivalents(self, count=4):
        return [VisualFraction(self.numerator * k, self.denominator * k)
                for k in range(1, count + 1)]

    def compare(self, other):
        """Return -1, 0 or 1 using cross-multiplication (no floats)."""
        left = self.numerator * other.denominator
        right = other.numerator * self.denominator
        return (left > right) - (left < right)

    def add(self, other):
        lcm = math.lcm(self.denominator, other.denominator)
        num = (self.numerator * lcm // self.denominator
               + other.numerator * lcm // other.denominator)
        return VisualFraction(num, lcm)

    def describe(self):
        whole, rem, den = self.mixed
        kind = "proper" if self.is_proper() else "improper"
        return (f"{self.numerator}/{self.denominator} ({kind}) = {float(self.value):.3f}, "
                f"simplified {self.simplified.numerator}/{self.simplified.denominator}, "
                f"mixed {whole} {rem}/{den}")


def common_denominator_model(a, b):
    """Re-express two fractions over their LCM so bars line up."""
    lcm = math.lcm(a.denominator, b.denominator)
    return (VisualFraction(a.numerator * lcm // a.denominator, lcm),
            VisualFraction(b.numerator * lcm // b.denominator, lcm))


def demo():
    three_quarters = VisualFraction(3, 4)
    print(three_quarters.describe())
    print(three_quarters.bar_model())
    print("Pie:", three_quarters.pie_model())
    print("Number line:")
    print(three_quarters.number_line())
    print("Equivalents:", [f"{f.numerator}/{f.denominator}"
                           for f in three_quarters.equivalents()])
    a, b = VisualFraction(2, 3), VisualFraction(3, 5)
    print(f"\nCompare {a.numerator}/{a.denominator} vs {b.numerator}/{b.denominator}:",
          "first is larger" if a.compare(b) > 0 else "second is larger or equal")
    x, y = common_denominator_model(a, b)
    print(f"Common denominator: {x.numerator}/{x.denominator} and {y.numerator}/{y.denominator}")
    total = a.add(b)
    print(f"Sum: {total.numerator}/{total.denominator} -> {total.describe()}")
    print(total.bar_model())
    improper = VisualFraction(7, 4)
    print("\n" + improper.describe())
    print(improper.bar_model())
    print(improper.number_line())


if __name__ == "__main__":
    demo()
