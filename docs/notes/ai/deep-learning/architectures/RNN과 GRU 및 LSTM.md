---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# RNN과 GRU 및 LSTM

순환 신경망(recurrent neural network, RNN)은 환자별 반복 측정값을 순서대로 읽고, 각 시점의 정보와 이전까지의 상태를 합쳐 새 상태를 만듭니다.
게이트 순환 유닛(gated recurrent unit, GRU)과 장단기 기억 모델(long short-term memory, LSTM)은 이전 정보를 얼마나 유지할지 데이터에 맞춰 조절하는 순환 신경망입니다.

## 같은 측정값도 순서가 바뀌면 상태가 달라집니다

환자 한 명의 두 번에 걸친 대사체 측정값으로 다음 방문의 값을 추정한다고 가정합니다.
그림에서는 입력 $x_t$를 하나씩 읽으며 $h_t=0.5h_{t-1}+x_t$로 상태를 갱신합니다.
$h_0$은 0으로 시작합니다.
숫자 하나로 단순화한 예로, 이전 정보를 매 시점 절반씩 반영합니다.

![intro-04-a](../../../../attachments/notes/ai/deep-learning/architectures/RNN과-GRU-및-LSTM/001-intro-04-a.png)

- $x_1,x_2$ : 두 방문의 대사체 관측값 = $1,3$
- $h_1$ : 첫 방문 직후 상태 = $0.5(0)+1=1$
- $h_2$ : 두 번째 방문 직후 상태 = $0.5\times1+3=3.5$

![intro-04-b](../../../../attachments/notes/ai/deep-learning/architectures/RNN과-GRU-및-LSTM/002-intro-04-b.png)

관측 순서가 `3 → 1`이면 두 번째 상태는 `0.5 × 3 + 1 = 2.5`입니다.
두 환자의 측정값 평균은 같지만 상태는 최근 관측값에 더 크게 반응했습니다.
이 상태를 별도의 출력층에 넣으면 다음 방문의 값을 예측할 수 있습니다.

## 어떤 정보를 다음 시점으로 보낼지 학습합니다

| 모델 | 시점 사이에 전달하는 값 | 정보 유지 방식 |
| --- | --- | --- |
| 기본 RNN | 은닉 상태 $h_t$ | 현재 입력과 직전 은닉 상태를 같은 가중치로 조합해 새 상태를 만듭니다. |
| GRU | 은닉 상태 $h_t$ | 갱신 게이트가 이전 상태와 새 후보 사이의 비중을 조절합니다. 리셋 게이트는 후보를 만들 때 이전 상태를 얼마나 반영할지 정합니다. |
| LSTM | 기억 셀 $c_t$와 은닉 상태 $h_t$ | 망각·입력 게이트가 셀에 남길 이전 정보와 추가할 정보를 조절합니다. 출력 게이트가 셀에서 드러낼 정보를 정합니다. |

**게이트**는 상태의 각 성분을 얼마나 반영할지 결정하는 0과 1 사이의 값입니다.
GRU와 LSTM은 게이트를 계산하는 가중치를 학습합니다.
게이트로 이전 정보를 더 오래 유지할 수 있지만, 방문 수나 환자 수가 적을 때는 추가 구조가 새 환자에서 오차를 줄이는지 검증해야 합니다.

## 다음 방문의 예측 오차를 기준 모델과 비교합니다

다음 방문 값을 예측한다면 가장 최근 측정값을 그대로 쓰거나 최근 변화량을 입력한 선형 회귀를 기준으로 삼을 수 있습니다.
간격이 불규칙하면 마지막 측정 이후 며칠이 지났는지 입력에 포함하거나 간격을 반영하는 모델을 비교합니다.
새 환자를 대상으로 삼는다면 환자 단위로 분할하고, 각 예측에는 예측 시점까지 확보한 측정값만 넣습니다.

**계산 예제** 그림의 계수를 `0.5`에서 `1`로 변경합니다.
두 순서 모두 마지막 상태가 `4`이므로 이 설정은 두 관측의 합만 저장합니다.

## 참고 자료

- [Dive into Deep Learning의 게이트 설명](https://d2l.ai/chapter_recurrent-modern/lstm.html)
- [intro-04-a 원본](../../../../attachments/notes/ai/deep-learning/architectures/RNN과-GRU-및-LSTM/003-intro-04-a.excalidraw)
- [intro-04-b 원본](../../../../attachments/notes/ai/deep-learning/architectures/RNN과-GRU-및-LSTM/004-intro-04-b.excalidraw)
- [입문 시작](../신경망%20기초.md#딥러닝-입문)
- [Transformer](../Transformer와%20Attention.md#transformer)
- [모델 선택](../../machine-learning/models/데이터%20특징으로%20모델%20고르기.md)
