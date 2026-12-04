# 言語モデルの学習・評価と推論コストの検証。

## 概要

Atra-llmLab は、Atra の Formation と Personal 判断に用いる言語モデルの学習、評価、推論方式を研究します。

**評価対象:** 判断品質と推論コスト。研究結果と製品への採用判断は分離します。

## LoRA による学習と評価

LiquidAI/d1-3Bに対するLoRA学習では、誤結合の原因を学習分布と入力の手がかりに分解し、リンクの有無だけで判断しないようにデータを再設計しました。複数のAdapterの確率平均も検証しています。

封印した合成評価 test6 の Full Replay では、Jev-preview の exact 0.826 に対し、2モデル ensemble は0.924でした。false merge は5件から0件に減少しました。

> **制約:** 重複形成と REQUIRED の誤検出は残っています。ensemble は推論を2回必要とします。

[2026-10-18 実験記録](https://github.com/haya10hikawa-hub/Atra-llmLab/blob/effe4cbb4d4a37dad59fdf92215ede810096abbf/runs/d1-3b/trap0.md)

Gemma-4-12B-itではLoRA（r16、alpha 32）を学習し、量子化モデルとzero-shotの比較、Full Replayを実施しました。合成dev3では改善した一方、実データ157件のpair AUCではQ8 + LoRAが0.904、zero-shotが0.935で、学習による優位性を確認できませんでした。評価分布によって結果が変わること自体を重要な知見として扱っています。

[2026-10-26 Gemma研究記録](https://github.com/haya10hikawa-hub/Atra-llmLab/blob/10dcf5f1784c16a09589f6651671fbcebedbe192/runs/gemma-4-12b/g12L2.md)

## 外部計算と適応的推論

2026年12月のGemma 4 12B研究では、数値問題で途中計算を与えると正解率が大きく上がることを観測しました。モデル内で全てを計算させるのではなく、出典を照合した数値を外部計算器に渡し、必要な場合だけ推論する方式を比較しました。

| 方針（合成120問×3形式） | 正解率 | 平均時間 |
| --- | ---: | ---: |
| 1トークン回答のみ | 57.5% | 1.7秒 |
| 計算の外部化のみ | 78.9% | 21秒 |
| 計算できない時だけ推論 | 82.2% | 83秒 |
| 全問を計算結果つきで推論 | 83.1% | 167秒 |

**測定条件:** L40S、18件並列処理。保存した実行結果を使用して方針を事後比較しました。

> **注記:** 独立した本番ルーターの評価ではありません。

[2026-12-02 適応的推論](https://github.com/haya10hikawa-hub/Atra-llmLab/blob/92a9f03ddcfc4b9ab186db7f458199baadb79e38/runs/gemma4-12b/adaptive.md) · [原因分析](https://github.com/haya10hikawa-hub/Atra-llmLab/blob/92a9f03ddcfc4b9ab186db7f458199baadb79e38/runs/gemma4-12b/compute-diagnosis.md)

## RFT の学習データ選別

出典つきの式を生成するため、Gemma自身の正答から教材を選ぶRFTを検証しました。答えが正しくても途中計算が誤っている場合があるため、計算値まで照合して教材を選別しました。学習前62%、答えのみで選別67%、計算値まで照合71%の正解率を記録しました（合成120問×3形式）。

[2026-12-02 RFT実験](https://github.com/haya10hikawa-hub/Atra-llmLab/blob/92a9f03ddcfc4b9ab186db7f458199baadb79e38/runs/gemma4-12b/rft-method-c.md)

## 再現性と適用範囲

上記は各研究ブランチのローカル検証記録です。合成データの成果は実務性能や汎用的な優位性を保証しません。LoRAの重みは研究記録上、非公開または来歴確認中です。研究と製品の責務を分離し、検証を通過しない成果を自動的に製品へ反映しません。

[GitHub — Atra-llmLab](https://github.com/haya10hikawa-hub/Atra-llmLab) · [Hugging Face プロフィール](https://huggingface.co/Atra-LLMlab)
