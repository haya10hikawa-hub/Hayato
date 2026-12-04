# AI Systems / Performance Engineering

## Intro

理解できなかったものが、理解できるようになる瞬間が好きです。自分が使いたいと思えるものを作り、それが誰かの体験や生活を支えるものになればと思っています。

## Focus

- AI Systems：LLM推論基盤、GPUカーネル、量子化
- Model Research：LoRA、RFT、モデル評価
- Software：AIシステム、情報と判断の設計
- Languages：C、Go
- Framework / DB：React、SQLite

## Projects

### Hardware-aware LLM Inference

Radeon VII上で量子化演算や同期処理を分析。GCN向け累算精度の個別変更でPrefillが30.3%改善しました（ローカル実測、第三者による再現は未確認）。

[研究詳細](../work/hardware-aware-llm-inference/index.html)

### LLM Training & Evaluation

LoRAによる判断モデルの学習、教材の品質、計算の外部化を比較。合成評価と実データで結果が異なる場合も記録しています。

[研究詳細](../work/atra/llm-training/index.html)

### Atra

複数のツールに分散した情報から、判断・行動に必要な仕事の文脈を形成するソフトウェアを開発・検証しています。

[プロジェクト詳細](../work/atra/index.html)

## Approach

推論の遅さをモデルの能力だけで説明せず、実測によって原因を切り分ける。情報の量ではなく、判断に必要な状態を再構築する負担を考える。合成データの結果と実務上の性能を同一視しない。設計の正しさだけでなく、実際に使う状況で問題を切り分けられることを重視する。
