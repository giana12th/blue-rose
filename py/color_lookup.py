"""CSV からの遺伝子→色マッピング。

`docs/ACNH_ACNL Flower Genes - Roses.csv` を読み込み、
Genotype をキーに日本語色名を返す。
"""
import csv
from pathlib import Path
from genotype import Genotype


_EN_TO_JA: dict[str, str] = {
    "White": "白",
    "Yellow": "黄",
    "Red": "赤",
    "Pink": "桃",
    "Purple": "紫",
    "Orange": "橙",
    "Blue": "青",
    "Black": "黒",
}


def _normalize_color(en: str) -> tuple[str, bool]:
    """CSV の色文字列を (日本語色名, is_seed) に分解。

    例: 'White (seed)' → ('白', True)
    """
    raw = en.strip()
    is_seed = "(seed)" in raw
    base = raw.replace("(seed)", "").strip()
    if base not in _EN_TO_JA:
        raise ValueError(f"未知の色: {raw!r}")
    return _EN_TO_JA[base], is_seed


def load_color_table(csv_path: str | Path) -> dict[Genotype, tuple[str, bool]]:
    """CSV を読み込んで Genotype → (日本語色, is_seed) の辞書を返す。"""
    table: dict[Genotype, tuple[str, bool]] = {}
    with open(csv_path, encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            gt = Genotype.from_csv_numeric(row["Numeric"])
            table[gt] = _normalize_color(row["Color"])
    return table


def color_of(gt: Genotype, table: dict[Genotype, tuple[str, bool]]) -> str:
    """日本語色名のみ取得（seedフラグは捨てる）。"""
    return table[gt][0]


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 2:
        print("使い方: python py/color_lookup.py <遺伝子型>  例) R2Y2W2S0", file=sys.stderr)
        sys.exit(1)
    gt = Genotype.from_str(sys.argv[1])
    table = load_color_table("docs/ACNH_ACNL Flower Genes - Roses.csv")
    print(color_of(gt, table))
