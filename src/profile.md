# AI Systems / Performance Engineering

## Focus

- LLM inference / GPU kernels
- Model training / Evaluation
- C / Go
- React / SQLite

<!-- profile-body -->

HAYATO
======

樋川颯人（Hayato Hikawa / HikawaHayato）です。LLM推論の高速化、GPUカーネルの最適化、言語モデルの学習・評価、Atraの開発に取り組んでいます。

LLMを動かす仕組みに興味があります。

仕組みが分からなかったものを、自分で理解できるようになる瞬間が好きです。自分が使いたいと思えるものを作っています。

## Projects

- [Hardware-aware LLM Inference](../work/hardware-aware-llm-inference/index.html)

  Radeon VIIでLLMの推論を高速化しています。FP32累算への変更でPrefillが30.3%高速になりました（自環境での実測）。

- [LLM Training & Evaluation](../work/atra/llm-training/index.html)

  LoRAによる学習とモデルの評価を行っています。モデルに計算させる場合と、外部の計算器を使う場合の精度や処理時間も比較しています。

- [Atra](../work/atra/index.html)

  SlackやGitHubなどに分散した情報から、次に何をすべきかを把握しやすくするソフトウェアを開発しています。

## Approach

速くなったかだけでなく、なぜ速くなったのかを調べます。予想と違った結果も記録し、次の実験に生かします。
