---
type: ml-note-index
---

# 딥러닝으로 배우는 WGS 대사체 예측

한 시료의 species 조성으로 여러 대사체를 예측하고, 다른 코호트에서도 사람 간 순서를 잘 예측하는지 평가하는 과정입니다.
딥러닝의 계산 원리를 먼저 익힌 뒤 모델 성능을 평가하는 방법과 WGS, LC-MS의 측정 원리를 살펴봅니다.

## 필수 학습 순서

| 순서 | 학습 영역 | 학습 후 설명할 수 있는 내용 |
|---|---|---|
| 1 | [딥러닝을 위한 수학](../../../math/foundations/index.md) | 행렬의 크기와 가중치를 한 번 갱신하는 계산 |
| 2 | [딥러닝 학습 순서](#딥러닝-학습-순서) | 순전파, 손실, 역전파, 조기 종료와 다중 출력 회귀 |
| 3 | [모델 성능을 읽는 통계](../../../statistics/evaluation/index.md) | 교차검증의 시료별 예측과 대사체별 상관계수 |
| 4 | [미생물과 대사체 측정](../../../../domain/bioinformatics/omics/index.md) | WGS species 조성과 LC-MS 신호의 측정 단위 |

## 처음 따라가는 계산

입력 2와 가중치 1의 곱으로 예측한 값은 2입니다.
실측값이 3이면 제곱오차는 1입니다.
기울기 −4와 학습률 0.1로 가중치를 1.4로 바꾸면 예측은 2.8, 오차의 제곱은 0.04가 됩니다.
수학의 미분과 최적화, 신경망의 역전파, PyTorch의 Autograd가 이 계산으로 연결됩니다.

## 모델을 고를 때

species 표에는 선형 모델과 MLP, 서열에는 CNN과 Transformer, 반복 관측에는 순환 신경망, 관계 정보에는 그래프 신경망의 예제가 있습니다.
딥러닝의 심화 모델에서는 입력을 그대로 전달하는 잔차 연결, 여러 구성원을 함께 학습하는 TabM, 사전학습한 표현을 활용하는 방법을 비교합니다.

## 딥러닝 학습 순서

첫 예제에서 입력 한 개로 예측을 만들고, 다음 단계에서 여러 대사체를 함께 예측하는 신경망으로 확장합니다.
신경망 구성과 학습, 일반화, 선형 회귀와 Elastic Net, 학습 전략, PyTorch가 MiMeNet의 기초입니다.
부스팅 트리와 서열·그래프 모델, 심화 모델은 입력의 구조와 목적에 따라 비교하는 주제입니다.

- [딥러닝 입문](../신경망%20기초.md#딥러닝-입문)

### 신경망의 구성

- [한 표본의 예측과 학습](../신경망%20기초.md#한-표본의-예측과-학습)
- [입력과 표본 대응](../foundations/입력과%20표본%20대응.md)
- [가중치와 편향](../foundations/가중치와%20편향.md)
- [퍼셉트론](../foundations/퍼셉트론.md)
- [은닉층](../foundations/은닉층.md)
- [활성화 함수](../foundations/활성화%20함수.md)
- [비선형 관계 학습](../foundations/비선형%20관계%20학습.md)
- [기본 MLP](../신경망%20기초.md#기본-mlp)

### 신경망의 학습

- [순전파와 출력층](../training/순전파와%20출력층.md)
- [손실 함수](../../machine-learning/foundations/손실%20함수와%20최적화.md#손실-함수)
- [역전파](../training/역전파.md)
- [최적화기와 학습률](../학습%20최적화.md#최적화기와-학습률)
- [미니배치와 에폭](../학습%20최적화.md#미니배치와-에폭)

### 일반화와 정규화

- [과적합과 Bias–Variance](../../machine-learning/foundations/편향%20분산과%20일반화.md#과적합과-biasvariance)
- [L1과 L2 정규화](../../machine-learning/foundations/손실%20함수와%20최적화.md#l1과-l2-정규화)
- [드롭아웃](../training/드롭아웃.md)
- [BatchNorm과 LayerNorm](../training/BatchNorm과%20LayerNorm.md)
- [Early Stopping](../학습%20최적화.md#early-stopping)

### 기준 모델과 신경망 구조

- [선형 회귀](../../machine-learning/models/선형%20모델.md#선형-회귀)
- [Elastic Net](../../machine-learning/models/선형%20모델.md#elastic-net)
- [부스팅 트리](../../machine-learning/models/트리와%20앙상블.md#부스팅-트리)
- [1D CNN](../architectures/1D%20CNN.md)
- [RNN과 GRU 및 LSTM](../architectures/RNN과%20GRU%20및%20LSTM.md)
- [Transformer](../Transformer와%20Attention.md#transformer)
- [그래프 신경망](../architectures/그래프%20신경망.md)

### 학습 전략

- [다중 출력 회귀와 Multi-task Learning](../training/다중%20출력%20회귀와%20Multi-task%20Learning.md)
- [하이퍼파라미터 탐색](../../machine-learning/models/하이퍼파라미터%20탐색.md)
- [앙상블과 모델 선택](../../machine-learning/models/트리와%20앙상블.md#앙상블과-모델-선택)
- [순위 학습](../../machine-learning/models/순위%20학습.md)
- [코호트 분할과 평가](../../machine-learning/evaluation/코호트%20분할과%20평가.md)
- [데이터 특징으로 모델 고르기](../../machine-learning/models/데이터%20특징으로%20모델%20고르기.md)

### PyTorch

- [Tensor와 차원](../pytorch/Tensor와%20차원.md)
- [Dataset과 DataLoader](../pytorch/Dataset과%20DataLoader.md)
- [nn.Module과 층 구성](../pytorch/nn.Module과%20층%20구성.md)
- [Autograd와 기울기](../pytorch/Autograd와%20기울기.md)
- [학습 루프와 평가](../pytorch/학습%20루프와%20평가.md)
- [모델 저장과 예측 복원](../pytorch/모델%20저장과%20예측%20복원.md)

## 예측 결과 해석

- [모델 성능을 읽는 통계](../../../statistics/evaluation/index.md)
- [미생물과 대사체 측정](../../../../domain/bioinformatics/omics/index.md)

## 심화 모델과 실습

- [심화 모델 지도](심화%20모델%20지도.md)
- [Residual MLP](../architectures/Residual%20MLP.md)
- [TabM](../architectures/TabM.md)
- [Autoencoder](../architectures/Autoencoder.md)
- [Attention](../Transformer와%20Attention.md#attention)
- [Foundation Model](../architectures/Foundation%20Model.md)
- [Transfer Learning](../전이%20학습과%20Fine-tuning.md#transfer-learning)
- [WGS 대사체 예측과 PyTorch 예제](WGS%20대사체%20예측과%20PyTorch%20예제.md)
