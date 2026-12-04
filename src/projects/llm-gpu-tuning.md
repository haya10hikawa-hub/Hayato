# 行列演算専用コアのないGPUで、LLM推論をどこまで高速化できるか。

## 概要

AMD Radeon VII（Vega 20 / gfx906、16 GB HBM2）を対象に、量子化演算・GPUの同期・CPUサンプリングを分析し、llama.cpp系の推論エンジンを最適化した研究です。

## 実測結果

| 対象 | 変更前 | 変更後 |
| --- | ---: | ---: |
| Bonsai 2 27B / Prefill | 59.6 t/s | 284 t/s |
| Bonsai 2 27B / Decode | 8.74 t/s | 約59 t/s |
| GCN累算最適化 / Prefill | 132.90 t/s | 173.19 t/s |
| CPU Penalty処理 | 2.866 ms | 0.001 ms |

上の2行は環境変数・複数のパッチ・KV Cache形式・バッチ設定を含む総合改善（約4.77倍、約6.75倍）。下の2行は個別施策の測定記録です。CPU Penaltyの値は処理単体であり、推論全体の速度ではありません。いずれもリポジトリに記録されたローカル実測で、独立した第三者による再現は未確認です。

[研究リポジトリ](https://github.com/haya10hikawa-hub/llm-gpu-tuning) · [Bonsai 2 27Bの実験記録](https://github.com/haya10hikawa-hub/llm-gpu-tuning/tree/master/gfx906-radeon-vii/bonsai-2-27b)

## ハードウェアから演算を考え直す

**FP16よりFP32の方が速い場合がある。** GCNには行列演算専用コアがなく、当時のRADV/ACOではスカラFP16累算が効率よくパックされず、型変換のコストが残ると分析しました。Vulkanの量子化行列積でFP32累算を選択する7行のパッチを検証しました。

| 対象 | FP16累算 | FP32累算 |
| --- | ---: | ---: |
| Qwen3.8-27B / Prefill | 132.90 t/s | 173.19 t/s |
| IQ4_XS 演算時間 | 2,975.5 ms | 2,071.2 ms |
| IQ3_XXS 演算時間 | 156.1 ms | 106.9 ms |
| Q4_K 演算時間 | 779.6 ms | 784.6 ms |

Prefillは30.3%改善。整数演算経路を利用するQ4_Kはほぼ変化しませんでした。この差が、累算の選択が問題だったという仮説を支持しています。対象外のGPUや最新上流でも同じ効果が得られるかは未検証です。

[パッチ原本](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/patches/gcn-f16acc.patch) · [測定と原因分析](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/qwen3.8-27b/docs/findings.md)

## アルゴリズムの不要な仕事を減らす

語彙数248,320、ペナルティウィンドウ64の条件では、CPU側のSamplingが推論の待ち時間を増やしていました。全候補から対象トークンを探す代わりに、対象トークンへ直接アクセスする経路を設けました。

候補がIDで直接参照でき、一意である条件では、平均的な処理量は語彙数 V に比例する走査から、対象の異なるトークン数 K に比例する処理へ変わります。条件を満たさない候補配列には従来の経路を残します。

Penalty処理の記録は2.866 msから0.001 ms、測定時のlogitsはビット一致。候補IDの一意性などの契約を含む、現行上流での一般的な正しさは未検証です。

[パッチ原本](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/bonsai-2-27b/patches/0019-sampling-apply-penalties-to-the-penalized-tokens-onl.patch) · [CPU測定CSV](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/bonsai-2-27b/results/sampler_cpu.csv)

## 試行錯誤と反証

**測定環境を対象の欠陥と誤認した。** 初期にはVRAM断片化による異常を構造的な欠陥と判断し、不要なカーネル改修を行いました。状態の読み書きがDecodeに占める割合は36.6%と診断していましたが、クリーンな状態では3.3%でした。測定対象を変える前に、測定系そのものの妥当性を確認する方針に変えました。

**GPU起動を減らしても、速くならなかった。** Bonsaiの演算融合では417回のカーネル起動を削減しても、速度はほとんど変わりませんでした。一方、依存関係に由来する同期を削減した変更では改善が得られました。起動回数だけでなく、依存関係と待ち時間を追う必要があると学びました。

**高速化は正しさを保証しない。** Gated DeltaNetの出力側融合を大きなPrefillバッチに適用すると、サーバー再起動間で出力が分岐しました。融合の切り替え・同期・バッチ条件を調査し、融合を小さなDecode相当の処理に限定するなどの修正を記録しました。修正後の試験で一致を確認しましたが、すべての形状や環境での決定性を保証するものではありません。

[採用・棄却の記録](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/bonsai-2-27b/docs/optimizations.md) · [決定性の修正パッチ](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/gfx906-radeon-vii/bonsai-2-27b/patches/0036-vulkan-fix-nondeterministic-prefill-logits-changed-b.patch)

## 再現性と限界

GPU・モデルごとの測定条件、CSV、採用したパッチ、棄却記録、変更前の予測をリポジトリに保存しています。性能だけでなく数値の一致・適用条件・限界を分けて記録します。既存のパッチにはAIとの共同作業によるものも含まれます。

[測定規約](https://github.com/haya10hikawa-hub/llm-gpu-tuning/blob/master/AGENTS.md) · [全パッチ](https://github.com/haya10hikawa-hub/llm-gpu-tuning/tree/master/gfx906-radeon-vii/bonsai-2-27b/patches)

現時点の成果はローカル研究と公開リポジトリの記録です。上流OSSでの採用・レビュー済みの成果としては掲載していません。
