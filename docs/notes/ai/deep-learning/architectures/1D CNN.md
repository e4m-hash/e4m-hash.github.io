---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# 1D CNN

1차원 합성곱 신경망(one-dimensional convolutional neural network, 1D CNN)은 DNA처럼 이웃한 위치에 의미가 있는 자료에 같은 필터를 반복 적용합니다.
예를 들어 DNA 서열을 보고 단백질 결합 여부를 예측할 때, 같은 짧은 염기 배열이 서열의 어느 위치에 있든 비슷한 반응을 만들 수 있습니다.

## 염기를 벡터로 바꾸고 필터를 움직입니다

각 염기를 A·C·G·T 네 칸 중 해당 칸만 `1`인 **원핫 벡터**로 바꾸면, 길이 $L$의 DNA는 $L\times4$ 배열이 됩니다.
폭이 3인 합성곱 필터는 연속한 세 위치를 한 번에 보고, 창 안의 값에 필터 가중치를 곱해 더합니다.
같은 가중치를 다음 창에도 적용하므로 같은 배열이 다른 위치에 나타나면 같은 점수를 낼 수 있습니다.

![intro-03-a](../../../../attachments/notes/ai/deep-learning/architectures/1D-CNN/001-intro-03-a.png)

가상 필터는 창의 첫째·둘째·셋째 위치가 각각 `A`, `C`, `G`와 같을 때마다 1점을 더합니다.
`TACGT`의 창은 `TAC`, `ACG`, `CGT` 순서입니다.

- $L$ : 예제 서열 길이 = $5$ 염기
- $s_1,s_2,s_3$ : 창마다 계산한 점수 = $0,3,0$
- $\max_j s_j$ : 가장 큰 창 점수를 고르는 최댓값 풀링 = $3$

![intro-03-b](../../../../attachments/notes/ai/deep-learning/architectures/1D-CNN/002-intro-03-b.png)

가운데 두 염기의 순서를 바꾼 `TAGCT`는 앞 서열과 염기별 개수가 같습니다.
그러나 창 `TAG`, `AGC`, `GCT`의 점수가 모두 `1`이므로 최댓값도 `1`입니다.
이 비교에서는 염기 개수가 같아도 순서에 따라 필터의 출력이 달라집니다.

## 필터와 출력층은 관측된 목표값으로 학습합니다

실제 CNN은 여러 필터의 가중치를 학습합니다.
결합 분류에서는 각 필터가 감지한 패턴을 출력층에서 조합해 결합 확률을 예측하고, 실험에서 얻은 결합 라벨로 손실을 계산합니다.
최댓값 풀링은 패턴이 강하게 나타났는지 요약합니다.
정확한 위치나 두 패턴 사이 거리가 중요할 때는 위치별 출력을 유지하는 구조를 비교합니다.

**비교할 기준.** 길이 $k$인 염기 조각인 **k-mer**의 개수를 세어 로지스틱 회귀를 학습하면, 조각 빈도만으로 얻는 점수를 알 수 있습니다.
여러 위치의 관계가 중요한 문제라면 Transformer도 비교합니다.
종 풍부도 표에 합성곱을 쓰려면 이웃한 열들에 어떤 공통 구조가 있는지부터 확인합니다.

**계산 예제** 같은 필터를 `ACGTT`에 적용합니다.
첫 창 `ACG`에서 `3`점이므로, 최대 점수는 그대로 `3`이고 시작 위치는 `2 → 1`로 바뀝니다.

## 참고 자료

- [DeepBind 원논문](https://doi.org/f7mkrd)
- [intro-03-a 원본](../../../../attachments/notes/ai/deep-learning/architectures/1D-CNN/003-intro-03-a.excalidraw)
- [intro-03-b 원본](../../../../attachments/notes/ai/deep-learning/architectures/1D-CNN/004-intro-03-b.excalidraw)
- [Transformer](../Transformer와%20Attention.md#transformer)
- [입문 시작](../신경망%20기초.md#딥러닝-입문)
- [모델 선택](../../machine-learning/models/데이터%20특징으로%20모델%20고르기.md)
