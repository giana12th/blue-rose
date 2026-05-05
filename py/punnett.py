"""パネット方格による交配確率計算。

メンデルの分離法則に従い、各遺伝子座独立にアレル分配を計算する。
Fraction を使うことで丸め誤差ゼロ（sum == 1 が厳密成立）。
"""
from fractions import Fraction
from genotype import Genotype


_ALLELES_BY_DOSE: dict[int, tuple[int, int]] = {
    0: (0, 0),  # 両方 off アレル
    1: (0, 1),  # 1本 on, 1本 off
    2: (1, 1),  # 両方 on アレル
}


def cross_single(a: int, b: int) -> dict[int, Fraction]:
    """単一遺伝子座のパネット方格。

    親A, B の遺伝子量(0/1/2) を受け取り、子の遺伝子量とその確率を返す。
    各親が2本のアレルからランダムに1本を渡す → 2×2=4通りを集計。
    """
    alleles_a = _ALLELES_BY_DOSE[a]
    alleles_b = _ALLELES_BY_DOSE[b]
    counts: dict[int, int] = {0: 0, 1: 0, 2: 0}
    for x in alleles_a:
        for y in alleles_b:
            counts[x + y] += 1
    return {k: Fraction(v, 4) for k, v in counts.items() if v > 0}


def cross(a: Genotype, b: Genotype) -> dict[Genotype, Fraction]:
    """4遺伝子の独立分離法則による全子パターン。

    最大 3^4 = 81 エントリだが、確率0のものは除外。
    返り値の確率合計は厳密に 1 になる。
    """
    r_dist = cross_single(a.R, b.R)
    y_dist = cross_single(a.Y, b.Y)
    w_dist = cross_single(a.W, b.W)
    s_dist = cross_single(a.S, b.S)

    result: dict[Genotype, Fraction] = {}
    for r, pr in r_dist.items():
        for yv, py in y_dist.items():
            for wv, pw in w_dist.items():
                for sv, ps in s_dist.items():
                    g = Genotype(r, yv, wv, sv)
                    result[g] = pr * py * pw * ps
    return result


if __name__ == "__main__":
    import sys
    from color_lookup import load_color_table, color_of
    if len(sys.argv) != 3:
        print("使い方: python py/punnett.py <親A> <親B>  例) R2Y1W2S0 R2Y1W2S0", file=sys.stderr)
        sys.exit(1)
    a = Genotype.from_str(sys.argv[1])
    b = Genotype.from_str(sys.argv[2])
    table = load_color_table("docs/ACNH_ACNL Flower Genes - Roses.csv")
    results = cross(a, b)
    for gt, prob in sorted(results.items(), key=lambda x: -x[1]):
        color = color_of(gt, table)
        print(f"{gt}  {prob}  {color}")
