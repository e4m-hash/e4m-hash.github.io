---
type: ml-note
area: deep-learning
priority: P1
status: planned
updated: 2026-08-06
tags:
  - ml-engineering
  - study
---

# Transformer와 Attention

Transformer는 token 간 관계를 attention으로 계산하고 병렬적으로 표현을 갱신합니다.

## 핵심

- query, key, value의 shape과 attention score 흐름을 확인합니다.
- position 정보와 mask가 sequence 의미와 정보 접근 범위를 정합니다.
- context 길이는 memory와 latency 비용에 직접 연결됩니다.

## Attention

Attention은 질의와 각 열쇠의 유사도를 가중치로 바꾸고 값 벡터를 가중평균합니다.
유사도 점수에 softmax를 적용해 가중치가 0.75와 0.25가 되고 값이 2와 6이면 결과는 3입니다.

![값 2와 6을 가중치 0.75와 0.25로 합치면 3입니다.](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/001-04-attention.png)

### 두 종류의 입력

Self-Attention에서는 질의와 열쇠, 값이 같은 입력에서 나옵니다.
Cross-Attention에서는 대사체별 학습 벡터를 질의로, species 표현을 열쇠와 값으로 둘 수 있습니다.
새 시료에서 대사체 실측값을 모르는 상황에서도 학습한 질의 벡터는 사용할 수 있습니다.

## Transformer

Transformer는 서열의 각 위치를 **토큰**이라는 계산 단위로 바꾸고, 현재 위치가 다른 토큰의 정보를 얼마나 사용할지 계산합니다.
앞에서 계산한 어텐션 가중치가 토큰마다 달라집니다.
예를 들어 DNA 서열의 결합 여부를 분류할 때, 멀리 떨어진 두 위치의 정보를 같은 층에서 함께 사용할 수 있습니다.

### 같은 값도 질문에 따라 다른 비율로 합칩니다

각 토큰에서 만드는 세 벡터가 어텐션에서 서로 다른 역할을 합니다.
**질의** $q$는 현재 위치가 찾는 정보, **키** $k_j$는 각 토큰 $j$가 얼마나 관련 있는지 비교하는 데 쓰는 벡터, **값** $v_j$는 실제로 가져올 정보입니다.
세 벡터를 만드는 가중치는 학습합니다.

$$
s_j=\frac{q^{\mathsf T}k_j}{\sqrt{d_k}},\qquad
\alpha_j=\frac{e^{s_j}}{\sum_\ell e^{s_\ell}},\qquad
o=\sum_j\alpha_j v_j
$$

먼저 질의와 키가 얼마나 잘 맞는지 내적으로 점수 $s_j$를 냅니다.
$d_k$는 키 벡터의 길이입니다.
**소프트맥스**는 점수를 합이 1인 가중치 $\alpha_j$로 바꾸고, 출력 $o$는 값을 그 가중치로 합친 결과입니다.

![intro-05-a](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/002-intro-05-a.png)

그림에서는 토큰의 값을 고정하고 B의 점수를 높입니다.
소프트맥스는 지수 $1$과 $3$을 합 $4$로 나눕니다.

- $v_A,v_B$ : 두 토큰에서 가져올 값 = $0,4$
- $s_A,s_B$ : A와 B의 점수 = $0,\ln 3$
- $\alpha_A,\alpha_B$ : A와 B에 배정된 비중 = $0.25,0.75$
- $o$ : 어텐션 출력 = $0.25\times0+0.75\times4=3$

![intro-05-b](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/003-intro-05-b.png)

질의가 바뀌어 점수가 서로 뒤집히면 B의 가중치가 `0.25`로 줄어듭니다.
두 토큰의 값은 같아도 출력은 `1`이 됩니다.

### 어텐션과 위치 정보를 함께 사용합니다

**자기 어텐션**에서는 질의·키·값을 모두 같은 입력 서열에서 만듭니다.
위치 인코딩은 염기의 순서를 알려 주는 단서입니다.
Transformer의 여러 어텐션 헤드는 서로 다른 가중치로 정보를 모으며, 각 블록의 작은 신경망은 모은 정보를 다시 변환합니다.
DNA 결합 분류에서는 이 표현을 모아 결합 확률을 내고, 관측한 결합 라벨로 학습할 수 있습니다.
제한 없는 자기 어텐션은 서열이 길수록 비교할 위치 쌍이 크게 늘어납니다.

**비교할 기준.** 1D CNN은 한 층에서 정해진 폭의 창을 훑습니다.
RNN은 이전 위치의 상태를 다음 위치에 넘깁니다.
긴 거리의 문맥을 쓰려면 Transformer를 비교할 수 있습니다.
짧은 패턴 위주이거나 라벨이 적다면 k-mer 회귀와 작은 CNN의 성능도 함께 확인합니다.
어텐션 가중치는 모델이 값을 합치는 비중을 보여 주며, 염기를 바꿨을 때의 실험 결과는 별도의 검증 대상으로 남습니다.

**계산 예제** 두 점수를 모두 `0`으로 변경합니다.
가중치는 각각 `0.5`이므로 출력은 `2`입니다.

## 연습

- [ ] 짧은 문장의 attention mask와 tensor shape을 손으로 적습니다.

## 연결

- [[신경망 기초]]
- [[전이 학습과 Fine-tuning]]

## 참고 자료

- [Attention 그림 원본](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/004-04-attention.excalidraw)
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762)
- [intro-05-a 원본](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/005-intro-05-a.excalidraw)
- [intro-05-b 원본](../../../attachments/notes/ai/deep-learning/Transformer와-Attention/006-intro-05-b.excalidraw)
- [1D CNN](architectures/1D%20CNN.md)
- [RNN](architectures/RNN과%20GRU%20및%20LSTM.md)
- [입문 시작](신경망%20기초.md#딥러닝-입문)
- [모델 선택](../machine-learning/models/데이터%20특징으로%20모델%20고르기.md)
