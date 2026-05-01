"""バラの遺伝子表記モジュール。

CLAUDE.md準拠の `R{0-2}Y{0-2}W{0-2}S{0-2}` 形式を扱う。
例: 青バラ = R2Y2W2S0
"""
from dataclasses import dataclass
import re


@dataclass(frozen=True, order=True)
class Genotype:
    """バラの遺伝子型を表す不変データクラス。

    各遺伝子座は 0/1/2 の三値で、それぞれ「対象アレルの本数」を意味する:
    - R: 赤系遺伝子
    - Y: 黄系遺伝子
    - W: 紫・青を出すアレル（recessive側、CSV/CLAUDE.md準拠の数え方）
    - S: 明るさ遺伝子
    """

    R: int
    Y: int
    W: int
    S: int

    def __post_init__(self) -> None:
        for name in ("R", "Y", "W", "S"):
            v = getattr(self, name)
            if v not in (0, 1, 2):
                raise ValueError(f"{name} は 0,1,2 のいずれか、got {v}")

    def to_str(self) -> str:
        """CLAUDE表記文字列を返す。例: 'R0Y0W2S0'"""
        return f"R{self.R}Y{self.Y}W{self.W}S{self.S}"

    def __str__(self) -> str:
        return self.to_str()

    @classmethod
    def from_str(cls, s: str) -> "Genotype":
        """CLAUDE表記の文字列をパース。例: 'R0Y0W2S0' → Genotype(0,0,2,0)"""
        m = re.fullmatch(r"R([0-2])Y([0-2])W([0-2])S([0-2])", s.strip())
        if not m:
            raise ValueError(f"CLAUDE表記ではない: {s!r}")
        return cls(int(m[1]), int(m[2]), int(m[3]), int(m[4]))

    @classmethod
    def from_csv_numeric(cls, s: str) -> "Genotype":
        """CSVのNumericカラム表記をパース。例: '0-0-2-0' → Genotype(0,0,2,0)

        CSVの順序は R-Y-W-S（CLAUDE.mdと同じ）。
        """
        parts = s.strip().split("-")
        if len(parts) != 4:
            raise ValueError(f"CSV Numeric表記ではない: {s!r}")
        r, y, w, sv = (int(p) for p in parts)
        return cls(r, y, w, sv)
