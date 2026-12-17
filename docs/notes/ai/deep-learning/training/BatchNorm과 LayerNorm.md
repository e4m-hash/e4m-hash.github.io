---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# BatchNorm과 LayerNorm

BatchNorm(배치 정규화)과 LayerNorm(층 정규화)은 층의 중간값에서 평균을 빼고 표준편차에 해당하는 값으로 나누어 계산 규모를 조절합니다.
기본 MLP `300 → 512 → 400`에는 두 연산이 생략되어 있으며, 추가 실험에서는 은닉층의 가중합과 활성화 함수 사이에 둘 수 있습니다.

## 같은 숫자 표에서 읽는 방향이 다릅니다

![dl-17](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/001-dl-17.png)

표본 8개를 행에, 은닉 유닛 512개를 열에 놓은 표를 떠올리면 됩니다.
위쪽 BatchNorm은 열 하나를 잡고 세로로 읽어 **여러 표본의 같은 유닛**을 비교합니다.
아래쪽 LayerNorm은 행 하나를 잡고 가로로 읽어 **한 표본 안의 여러 유닛**을 비교합니다.

## 같은 숫자 표를 열 방향과 행 방향으로 읽기

![dl-17-math-a](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/002-dl-17-math-a.png)

BatchNorm은 유닛 2의 열을 세로로 읽습니다.
파란 칸은 서로 다른 표본에서 나온 같은 유닛의 값입니다.

- $\mu_{\mathrm{BN}}$ : 유닛 2의 배치 평균 = $(2+4+6)/3=4$

![dl-17-math-b](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/003-dl-17-math-b.png)

LayerNorm은 표본 2의 행을 가로로 읽습니다.
파란 칸은 같은 표본에서 나온 서로 다른 유닛의 값입니다.

- $\mu_{\mathrm{LN}}$ : 표본 2의 유닛 평균 = $(3+4+6)/3\approx4.33$

분산도 각 그림의 파란 칸을 기준으로 계산합니다.

## 평균과 분산을 계산하는 축

| 연산 | $B\times512$ 은닉 가중합에서 통계를 구하는 방향 | 평가할 때 사용하는 통계 |
| --- | --- | --- |
| BatchNorm | 은닉 유닛 하나를 고정하고 미니배치에 있는 표본들을 따라 계산 | 일반적인 설정에서는 학습 중 기록한 이동 통계 |
| LayerNorm | 표본 하나를 고정하고 그 안의 512개 은닉 유닛을 따라 계산 | 해당 표본에서 계산한 통계 |

예를 들어 배치에 표본이 8개면 BatchNorm은 은닉 유닛 하나에 대해 8개 표본의 값으로 통계를 계산합니다.
LayerNorm은 표본마다 512개 값으로 통계를 계산합니다.
두 방법 모두 분산이 작을 때 나눗셈이 안정적이도록 작은 상수를 더하며, 일반적인 설정에서는 정규화한 값에 학습한 크기 계수와 이동값을 적용합니다.

## 코호트 예측 실험에서 확인할 점

BatchNorm은 학습 배치의 크기와 표본 구성에 따라 통계가 달라질 수 있습니다.
훈련과 새 코호트의 분포가 크게 다르면 학습 중 기록한 통계의 영향도 살펴봅니다.
LayerNorm은 각 표본 자체의 값을 사용하므로 다른 표본이 어떤 배치에 섞였는지에 영향을 받지 않습니다.
적용 효과는 같은 제외 코호트에서 비교합니다.

이 층들이 바꾸는 것은 순전파 중의 활성값 척도입니다.
L1·L2 정규화는 회귀 계수나 가중치에 대한 벌점을 손실에 추가합니다.
입력 종 풍부도의 표준화는 모델에 넣기 전에 적용하는 별도의 전처리입니다.

## 참고 자료

- [dl-17 원본](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/004-dl-17.excalidraw)
- [dl-17-math-a 원본](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/005-dl-17-math-a.excalidraw)
- [dl-17-math-b 원본](../../../../attachments/notes/ai/deep-learning/training/BatchNorm과-LayerNorm/006-dl-17-math-b.excalidraw)
- [학습 개요](../wgs-metabolite/WGS%20대사체%20예측과%20PyTorch%20예제.md)
- [은닉층](../foundations/은닉층.md)
- [L1과 L2 정규화](../../machine-learning/foundations/손실%20함수와%20최적화.md#l1과-l2-정규화)
