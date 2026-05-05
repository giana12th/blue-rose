## 目的
青バラ繁殖計画に従って青バラを繁殖させる  

Claudeは繁殖サポート役。交配の判断・遺伝子検証・記録を支援する。  

## プラットフォーム
あつまれどうぶつの森  

## 遺伝子表記  

全遺伝子を `遺伝子名+数値` で統一表記する。

```
形式：R{0-2}-Y{0-2}-W{0-2}-S{0-2}
例：青バラ = R2Y2W2S0
```

## 整備済みリソース

### 繁殖計画
`青バラ繁殖計画.md` — STEP 1〜9の交配ステップ（整備済み）  
`docs\青バラ交配ルート.txt` — 元ネタ  
`docs\ACNH_ACNL Flower Genes - Roses.csv` — 遺伝子と色の対応表  

### pythonスクリプト（`py\`）
| スクリプト | 役割 |
|------------|------|
| `color_lookup.py` | 遺伝子→色の変換 |
| `punnett.py` | 交配確率の計算 |
| `genotype.py` | 遺伝子型の操作 |
| `steps.py` | ステップ定義 |
| `build_plan.py` | 繁殖計画のビルド |
| `md_renderer.py` | Markdown出力 |
| `test_plan.py` | テスト |

### スクリプト単体使用

```sh
# 遺伝子→色を調べる
python py/color_lookup.py R2Y2W2S0
# → 青

# 2親の交配確率を調べる（遺伝子型  確率  色 の一覧を確率降順で表示）
python py/punnett.py R2Y1W2S0 R2Y1W2S0
```

### 進捗記録
`diary\diary.md` — 日々の繁殖記録  

## pythonを活用する  
決定論的な処理にはpythonスクリプトを作成する  
スクリプトはpyフォルダに格納する  
インライン実行はしない  

```sh
python py/script.py
```
