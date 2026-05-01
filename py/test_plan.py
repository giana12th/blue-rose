"""青バラ繁殖計画スクリプト群の検証。

実行方法:
    python py/test_plan.py
"""
from fractions import Fraction
from pathlib import Path
import color_lookup
from genotype import Genotype
from punnett import cross
from steps import SEEDS, STEPS


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = PROJECT_ROOT / "docs" / "ACNH_ACNL Flower Genes - Roses.csv"


def test_genotype_str_roundtrip() -> None:
    g = Genotype(2, 2, 2, 0)
    assert g.to_str() == "R2Y2W2S0"
    assert Genotype.from_str("R2Y2W2S0") == g


def test_punnett_sum_to_one() -> None:
    """すべての Genotype 組合せでパネットの確率合計が厳密に 1 になる。"""
    test_pairs = [
        (Genotype(1, 1, 1, 1), Genotype(1, 1, 1, 1)),
        (Genotype(0, 0, 1, 0), Genotype(0, 0, 1, 0)),
        (Genotype(2, 2, 2, 0), Genotype(2, 2, 2, 0)),
        (Genotype(0, 2, 0, 0), Genotype(2, 0, 0, 1)),
    ]
    for a, b in test_pairs:
        result = cross(a, b)
        total = sum(result.values())
        assert total == Fraction(1), f"{a}×{b} の確率合計が 1 でない: {total}"


def test_seeds_are_seed_in_csv() -> None:
    table = color_lookup.load_color_table(CSV_PATH)
    for name, gt in SEEDS.items():
        color, is_seed = table[gt]
        assert is_seed, f"{name} ({gt}) が CSV で seed ではない"


def test_blue_rose_exists() -> None:
    table = color_lookup.load_color_table(CSV_PATH)
    blue = Genotype(2, 2, 2, 0)
    color, _ = table[blue]
    assert color == "青", f"R2Y2W2S0 は青のはず、got {color}"


def test_step_targets_match_expected_prob() -> None:
    """各STEPの目標遺伝子の確率が、定義された expected_prob と一致する。"""
    registry: dict[str, Genotype] = dict(SEEDS)
    for step in STEPS:
        pa = registry[step.parent_a]
        pb = registry[step.parent_b]
        children = cross(pa, pb)
        for t in step.targets:
            actual = children.get(t.genotype, Fraction(0))
            assert actual == t.expected_prob, (
                f"STEP {step.no} {t.label}: 期待 {t.expected_prob}, 実際 {actual}"
            )
            registry[t.label] = t.genotype


def test_step_parents_resolve() -> None:
    """各STEPの親ラベルがそれ以前に登録済みであることを確認。"""
    registry: dict[str, Genotype] = dict(SEEDS)
    for step in STEPS:
        assert step.parent_a in registry, (
            f"STEP {step.no}: 親A '{step.parent_a}' が未登録"
        )
        assert step.parent_b in registry, (
            f"STEP {step.no}: 親B '{step.parent_b}' が未登録"
        )
        for t in step.targets:
            registry[t.label] = t.genotype


def main() -> None:
    tests = [
        test_genotype_str_roundtrip,
        test_punnett_sum_to_one,
        test_seeds_are_seed_in_csv,
        test_blue_rose_exists,
        test_step_targets_match_expected_prob,
        test_step_parents_resolve,
    ]
    for fn in tests:
        fn()
        print(f"OK: {fn.__name__}")
    print(f"\n全 {len(tests)} テスト通過")


if __name__ == "__main__":
    main()
