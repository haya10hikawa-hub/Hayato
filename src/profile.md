# AI Systems / Performance Engineering

## Intro

LLMを動かす仕組みに興味があります。今はGPU上での推論の高速化と、言語モデルの学習・評価を中心に取り組んでいます。

仕組みが分からなかったものを、自分で理解できるようになる瞬間が好きです。自分が使いたいと思えるものを作っています。

## Focus

- LLM inference / GPU kernels
- Model training / Evaluation
- C / Go
- React / SQLite

## Projects

### Hardware-aware LLM Inference

Radeon VIIでLLMの推論を高速化しています。FP32累算への変更でPrefillが30.3%高速になりました（自環境での実測）。

[研究詳細](../work/hardware-aware-llm-inference/index.html)

### LLM Training & Evaluation

LoRAによる学習とモデルの評価を行っています。モデルに計算させる場合と、外部の計算器を使う場合の精度や処理時間も比較しています。

[研究詳細](../work/atra/llm-training/index.html)

### Atra

SlackやGitHubなどに分散した情報から、次に何をすべきかを把握しやすくするソフトウェアを開発しています。

[プロジェクト詳細](../work/atra/index.html)

## Approach

速くなったかだけでなく、なぜ速くなったのかを調べます。予想と違った結果も記録し、次の実験に生かします。
