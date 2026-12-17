---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# WGS로 대사체를 예측하는 딥러닝 방법론

여러 코호트의 표본에서 WGS로 얻은 미생물 종 300개의 풍부도를 사용해 대사체 400개의 측정값을 예측합니다.
Ridge와 Elastic Net을 선형 기준 모델로, 기본 다층 퍼셉트론(multilayer perceptron, MLP)을 비선형 기준 모델로 삼습니다.
모델마다 추가한 가정이 학습에 사용하지 않은 코호트의 예측을 개선하는지 비교합니다.

## 공통 예측 문제

같은 표본에서 얻은 종 풍부도와 대사체 측정값을 한 쌍으로 묶어 학습합니다.
예측 시에는 그 표본의 종 풍부도만 사용합니다.
아래의 300개 종과 400개 대사체는 코호트 간에 대응시킬 수 있다고 가정한 특성 수이며, 실제 비교 범위는 종 분류 체계와 대사체 식별자·측정 단위를 맞춘 뒤 정합니다.

- $N$ : 표본 수 = 짝을 맞춘 데이터의 행 수
- $D$ : WGS 특성 수 = $300$
- $M$ : 대사체 수 = $400$
- $i$ : 표본 번호 = $1,\ldots,N$
- $X$ : WGS 입력 행렬 = $N\times300$ 크기
- $Y$ : 대사체 관측 행렬 = $N\times400$ 크기
- $x_i$ : 한 표본의 WGS 벡터 = $X$의 $i$번째 표본
- $\hat{y}_i$ : 한 표본의 대사체 예측 벡터 = $f_\theta(x_i)$
- $f_\theta$ : 예측 모델 = Ridge·Elastic Net·MLP 등 비교 후보
- $\theta$ : 모델 매개변수 = 훈련 표본에서 학습한 계수 또는 가중치와 편향

$$
\begin{align}
X &\in \mathbb{R}^{N\times D}, \qquad Y \in \mathbb{R}^{N\times M} \\
\mathbb{R}^{D} &\xrightarrow{f_\theta} \mathbb{R}^{M} \\
\hat{y}_i &= f_\theta(x_i) \\
D=300,\ M=400 &\quad\Longrightarrow\quad
f_\theta\colon \mathbb{R}^{300}\to\mathbb{R}^{400}
\end{align}
$$

대사체를 측정하지 않은 표본의 WGS도 사전학습에 쓸 수 있습니다.
원시 서열을 입력으로 쓸 경우에는 별도의 서열 인코딩이 필요합니다.

## 기본 MLP에 추가하는 구조와 가정

기본 MLP는 표본마다 종 풍부도 300개를 은닉층 하나의 활성값 512개로 바꿉니다.
출력층은 대사체마다 다른 가중치로 이 512개 값을 조합합니다.
각 후보는 400개 출력이 표현을 공유하는 방식이나 종 정보를 결합하는 방식을 바꿉니다.

| 확인할 가정                                  | 모델과 원리                                                   | 비교 기준               |
| --------------------------------------- | -------------------------------------------------------- | ------------------- |
| 대사체별로 일부 종의 회귀 계수를 0으로 줄이면 예측에 도움이 된다 | **Elastic Net**은 L1과 L2 정규화를 함께 적용합니다. | 대사체별 Ridge 회귀 |
| 종 풍부도와 대사체 사이의 비선형 관계가 예측에 도움이 된다       | **MLP**의 은닉층과 활성화 함수로 비선형 변환을 학습합니다. | 대사체별 Ridge 회귀       |
| 종 풍부도로 예측할 수 있는 대사체 변화가 소수의 공통 패턴에 모인다  | **좁은 병목 MLP**는 적은 수의 잠재값을 400개 출력이 함께 사용하도록 제약합니다. | 기본 MLP              |
| 같은 자료로 학습한 MLP들의 예측 오차가 일부 상쇄된다         | **MLP 앙상블 또는 TabM**은 여러 예측을 평균합니다. TabM은 구성원끼리 가중치를 공유합니다. | 단일 MLP              |
| 대사체마다 유용한 종이 다르고, 같은 대사체에서도 표본에 따라 달라진다 | **Cross-Attention**은 대사체별 질의로 표본의 종 토큰을 읽습니다. | 공통 은닉 벡터를 쓰는 MLP    |
| 여러 종이 공유하는 기능이 코호트 사이에서 안정적인 신호를 제공한다   | **경로 기반 신경망**은 종–기능 주석을 이용해 경로 표현을 만듭니다. | 같은 종 풍부도를 쓰는 기본 MLP |

첫 실습은 Ridge, Elastic Net, 기본 MLP, 좁은 병목 MLP, MLP 앙상블 순서로 진행합니다.
같은 코호트 분할에서 계수 정규화 방식, 비선형 변환, 공유 표현의 폭, 예측 평균이 각각 도움이 되는지 살펴볼 수 있습니다.

## 기준 모델과 WGS 표현학습

![Ridge·Elastic Net 및 LightGBM의 대사체별 회귀 흐름](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/001-baseline-regression.png)

왼쪽 칸은 표본에서 얻은 미생물 종별 풍부도이고, 오른쪽 칸은 모델이 예상한 대사체 측정값입니다.
가운데 위아래 화살표는 같은 입력을 두 종류의 모델에 따로 넣는다는 뜻입니다.
예를 들어 위쪽의 Ridge와 Elastic Net은 종마다 곱하는 숫자에 제약을 두고, 그 결과를 더해 대사체 값을 계산합니다.

### 공통 입력과 기본 회귀

아래 예제의 `x[B, D]`는 전처리된 species 풍부도이고, `y[B, M]`은 같은 표본의 대사체 측정값입니다.
`B=8`은 예제의 배치 크기입니다.
`D=300`과 `M=400`은 앞 절의 가정이며, 데이터는 텐서 흐름을 확인하기 위한 임의 값입니다.
먼저 공통 입력을 실행한 뒤 각 모델 블록을 실행합니다.
기본 회귀와 Attention의 학습 단계는 전체 예제 코드에서 볼 수 있습니다.
실행 파일은 wgs_metabolite_torch_examples.py입니다.

```python
import torch
from torch import nn
from torch.nn import functional as F

torch.manual_seed(7)
B, D, M = 8, 300, 400
x = torch.randn(B, D)
y = torch.randn(B, M)

mlp = nn.Sequential(nn.Linear(D, 512), nn.GELU(), nn.Linear(512, M))
optimizer = torch.optim.Adam(mlp.parameters(), lr=1e-3)
optimizer.zero_grad()
value_loss = F.mse_loss(mlp(x), y)
value_loss.backward()
optimizer.step()
```

### L1·L2 정규화와 Elastic Net

정규화(regularization)는 예측 오차에 회귀 계수의 크기에 따른 벌점(패널티)을 더해 과적합을 줄이는 방법입니다.
**Elastic Net**은 L1과 L2 패널티를 함께 적용해 일부 계수를 정확히 0으로 만들면서 나머지 계수의 크기도 줄일 수 있습니다.

| 정규화        | 벌점                                   | 회귀 계수에 미치는 효과                                                   |
| ---------- | ------------------------------------ | --------------------------------------------------------------- |
| L1 (Lasso) | 계수 절댓값의 합 $\sum_j \lvert w_j \rvert$ | 절댓값 함수가 0에서 꺾이므로, 계수를 조금 움직여 줄일 수 있는 오차보다 벌점 증가가 크면 계수가 0에 머뭅니다. |
| L2 (Ridge) | 계수 제곱의 합 $\sum_j w_j^2$              | 큰 계수에 더 강한 벌점을 줍니다. 벌점의 기울기가 0에 가까워질수록 작아지므로 보통 계수를 0에 가깝게 줄입니다. |

대사체 하나의 선형 회귀에서 $w_j$는 $j$번째 종 풍부도의 계수입니다.
평균제곱오차(MSE)에 두 벌점을 더한 Elastic Net의 목적함수는 다음과 같습니다.
절편에는 벌점을 적용하지 않습니다.

$$
\mathcal{L} = \mathrm{MSE}(y, \hat y)
+ \lambda_1 \sum_{j=1}^{D} \lvert w_j \rvert
+ \lambda_2 \sum_{j=1}^{D} w_j^2
$$

$\lambda_1$과 $\lambda_2$는 각 벌점의 강도입니다.
$\lambda_1$만 양수이면 Lasso, $\lambda_2$만 양수이면 Ridge, 둘 다 양수이면 Elastic Net입니다.
예측부터 계수 갱신까지의 코드는 Elastic Net의 PyTorch 예제에서 확인할 수 있습니다.

예를 들어 두 종의 표준화된 풍부도가 같다면, 계수 `(1, 0)`과 `(0.5, 0.5)`는 같은 예측과 같은 L1 벌점을 냅니다.
L2 벌점은 각각 `1`과 `0.5`이므로 Elastic Net은 두 종에 계수를 나누는 쪽을 선호합니다.
풍부도가 강하게 양의 상관을 보이는 종에도 비슷한 경향이 나타날 수 있습니다.

**실습.** 훈련 분할에서 계산한 평균과 표준편차로 입력을 표준화하고, 훈련 코호트 내부 교차 검증으로 벌점 강도를 고릅니다.
같은 제외 코호트에서 Ridge와 Elastic Net의 대사체별 평균절대오차(MAE)를 비교하고, Elastic Net에서 0이 아닌 계수가 몇 개인지 기록합니다.
선택된 종은 해당 모델에서 예측에 사용된 변수로 해석합니다.

### 기본 MLP가 종 풍부도를 대사체 예측값으로 바꾸는 과정

한 표본의 입력은 WGS에서 종(species) 수준으로 분류한 미생물 300개의 풍부도입니다.
기본 MLP는 이 입력에서 은닉층(hidden layer) 하나의 중간값 512개를 계산하고, 이를 사용해 같은 표본의 대사체 400개 측정값을 예측합니다.
**은닉층 하나**는 중간 계산을 한 단계 거친다는 뜻이고, **512개**는 그 단계에서 병렬로 계산하는 유닛의 수입니다.

![dl-07](../../../../attachments/notes/ai/deep-learning/신경망%20기초/dl-07.png)

#### 퍼셉트론과 은닉 유닛

**퍼셉트론(perceptron)**은 입력마다 가중치를 곱해 더하고 편향을 더한 뒤, 그 값이 문턱을 넘는지에 따라 0 또는 1을 내는 이진 분류 모델입니다.
현대 MLP의 은닉 유닛도 가중합과 편향을 계산하며, 그 결과를 활성화 함수에 넣어 연속적인 값을 만듭니다.
은닉 유닛 $k$의 가중치 $w_{kj}$는 $j$번째 종 풍부도 $x_j$에 곱하는 값이고, $b_k$는 해당 유닛의 편향입니다.

$$
z_k = \sum_{j=1}^{300} w_{kj}x_j + b_k,
\qquad h_k = \phi(z_k),
\qquad k=1,\ldots,512
$$

각 유닛이 서로 다른 가중치를 학습하므로 같은 종 풍부도 벡터에서도 서로 다른 조합에 반응할 수 있습니다.
이렇게 계산한 활성값 $h_k$는 표본마다 달라집니다.
출력층은 대사체마다 자체 가중치와 절편으로 512개 활성값을 조합합니다.
위 PyTorch 예제에서 `nn.Linear(D, 512)`와 `nn.GELU()`가 함께 은닉층 하나를 이루고, `nn.Linear(512, M)`이 `[B, 400]` 예측값을 만듭니다.

#### 활성화 함수와 비선형 관계

**활성화 함수(activation function)** $\phi$는 유닛의 가중합 $z_k$를 활성값 $h_k$로 바꿉니다.
ReLU는 음수를 0으로 만들고 양수는 그대로 전달합니다.
코드에서 사용하는 GELU는 입력값에 따라 전달되는 정도를 부드럽게 바꿉니다.
활성화 함수를 빼면 `300 → 512 → 400`의 두 선형층은 편향을 포함한 하나의 선형 회귀로 합쳐집니다.

예를 들어 종 A와 B의 전처리된 풍부도가 각각 $x_A$와 $x_B$라고 가정합니다.
계산을 단순화해 각 값을 낮음 `0`과 높음 `1`로 놓고, 한 은닉 유닛이 $\mathrm{ReLU}(x_A+x_B-1.5)$를 계산한다고 가정합니다.
두 종이 모두 높을 때만 이 유닛이 `0.5`를 내고, 나머지 경우에는 `0`을 냅니다.
대사체 하나의 출력이 이 유닛에 양의 가중치를 주면, 종 A가 낮음에서 높음으로 바뀔 때 예측값에 더해지는 양은 종 B의 풍부도에 따라 달라집니다.

이처럼 **비선형 관계를 학습한다**는 것은 한 종의 풍부도가 같은 폭으로 바뀌어도 현재 풍부도나 다른 종의 풍부도에 따라 예측값이 다르게 변하는 패턴을 데이터에서 찾는다는 뜻입니다.
위 숫자는 계산을 보여 주는 가정입니다.
실제 학습에서는 예측값과 관측값 사이의 평균제곱오차를 줄이도록 은닉층과 출력층의 가중치 및 편향을 함께 조정합니다.

### 같은 MLP의 순위 학습

값 회귀와 순위 학습의 차이는 `forward`가 아니라 **손실함수**에 있습니다.
이 예제는 동일한 측정 조건의 학습 배치에서 대사체별로 두 개인의 순서를 비교합니다.
동률과 유효한 실측값이 없는 쌍은 제외합니다.

```python
def pairwise_rank_loss(pred, observed):
    i, j = torch.triu_indices(len(pred), len(pred), offset=1, device=pred.device)
    observed_diff = observed[i] - observed[j]  # [pairs, M]
    predicted_diff = pred[i] - pred[j]
    valid = torch.isfinite(observed_diff) & (observed_diff != 0)
    margin = observed_diff[valid].sign() * predicted_diff[valid]
    return F.softplus(-margin).sum() / valid.sum().clamp_min(1)

rank_loss = pairwise_rank_loss(mlp(x), y)
```

실측 순서와 예측 순서가 같으면 `margin`이 양수가 되어 손실이 작아집니다.
값 회귀와 비교할 때는 MLP를 각각 새로 초기화해 별도로 학습합니다.
같은 연구에서 동일한 측정법으로 대사체를 측정한 참여자끼리 쌍을 구성합니다.

### 좁은 병목 MLP

예를 들어 `종 풍부도 300개 → 은닉 유닛 512개 → 병목값 16개 → 대사체 예측값 400개`로 연결합니다.
대사체마다 16개 잠재값을 다르게 조합하므로, 모든 예측 프로필은 최대 16개 공통 변화 방향으로 표현됩니다.
선형 모델에서도 비슷한 가정을 축소계수 회귀(reduced-rank regression)로 시험할 수 있습니다.

은닉 유닛 64개를 사용한 기존 병목 비교 그림에서도 16개 병목값을 거치는 위치를 확인할 수 있습니다.

병목이 너무 좁으면 일부 대사체에만 유용한 종 풍부도 신호를 잃을 수 있습니다.
관측된 대사체들이 함께 변하더라도 그 변화가 식이, 숙주 상태 또는 측정 배치에서 왔다면 종 풍부도로 예측할 수 있는 공통 신호는 작을 수 있습니다.

**실습.** 기본 MLP의 앞쪽 은닉층을 유지한 채 마지막 공유층의 폭을 줄입니다.
훈련 코호트 안에서 폭을 선택하고, 제외한 코호트에서 전체 성능과 대사체별 오차를 비교합니다.

**PyTorch 예제.** `512 → 16` 층에서 모든 대사체가 공유하는 표현을 좁힙니다.
두 번째 선형층의 출력을 확인하면 최종 예측에 전달되는 정보의 폭을 볼 수 있습니다.

```python
bottleneck = nn.Sequential(
    nn.Linear(D, 512), nn.GELU(), nn.Linear(512, 16), nn.Linear(16, M)
)
shared = bottleneck[:3](x)       # [B, 16]
pred = bottleneck[3](shared)    # [B, M]
loss = F.mse_loss(pred, y)
```

### Residual MLP

![잔차 블록을 지난 변화량과 건너뛰기 연결로 전달한 현재 표현을 더하는 과정](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/003-residual-mlp.png)

다층 퍼셉트론(multilayer perceptron, MLP)은 여러 층을 거쳐 입력을 바꿉니다.
Residual MLP의 각 잔차 블록은 이전 표현을 그대로 전달하면서, 그 표현에 얼마나 더할지 학습합니다.

- $\ell$ : 층 번호 = $0,1,\ldots$ 중 현재 단계
- $h_\ell$ : 현재 층의 표현 = 손계산에서 $3$
- $F_\theta(h_\ell)$ : 학습한 변화량 = 손계산에서 $0.2$
- $\theta$ : 잔차 함수의 매개변수 = 잔차 블록의 학습 가능한 가중치와 편향
- $h_{\ell+1}$ : 다음 층의 표현 = 손계산에서 $3+0.2=3.2$
- $B$ : 배치의 표본 수 = PyTorch 예제에서 $8$

$$
\begin{align}
h_{\ell+1} &=
\underbrace{h_\ell}_{\text{현재 표현}} +
\underbrace{F_\theta(h_\ell)}_{\text{변화량}} \\
3+0.2 &= 3.2 \\
\mathbb{R}^{B\times D} &\xrightarrow{f_\theta} \mathbb{R}^{B\times M}
\end{align}
$$

잔차 연결은 층을 깊게 쌓을 때 기존 표현을 전달하고 각 블록이 변화량을 학습하도록 돕습니다.
얕은 MLP에서 충분한 성능을 얻으면 층을 추가하거나 잔차 연결을 넣어도 개선 폭이 작을 수 있습니다.

**실습.** 일반 MLP와 Residual MLP를 비교하고, 필요하면 LightGBM도 비교합니다.
잔차 연결 효과를 확인할 때는 나머지 구조와 학습 조건을 맞춥니다.
BatchNorm과 LayerNorm, ReLU·GELU·SiLU, 드롭아웃과 가중치 감쇠, 평균제곱오차(MSE)·Huber 손실·가중 MSE는 개별 실험에서 비교합니다.

**PyTorch 예제.** `block(h)`는 `h`와 같은 크기의 변화량을 만듭니다.
`h + block(h)`에서 더하기를 없애면 동일한 변환층을 쓰는 비교 모델을 만들 수 있습니다.

```python
embed = nn.Linear(D, 64)
block = nn.Sequential(nn.Linear(64, 64), nn.GELU(), nn.Linear(64, 64))
head = nn.Linear(64, M)

h = embed(x)
pred = head(h + block(h))  # [B, M]
loss = F.mse_loss(pred, y)
```

### TabM

![공통 가중치를 구성원별로 조정하고 여러 예측을 평균하는 과정](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/004-tabm.png)

TabM은 하나의 모델 안에서 예측을 여러 개 만들고 평균합니다.
구성원들의 오차가 서로 다를 때 평균은 예측 변동을 줄일 수 있습니다.
새 코호트에서 구성원들이 같은 방향으로 틀리면 평균의 효과는 제한적입니다.
각 구성원이 공통 가중치를 공유하므로 독립된 MLP를 여러 개 학습하는 것보다 가중치를 적게 둘 수 있습니다.
아래는 기반이 되는 BatchEnsemble의 계산입니다.

- $k$ : 앙상블 구성원 번호 = PyTorch 예제에서 $1,\ldots,4$
- $W$ : 공통 가중치 행렬 = PyTorch 예제에서 $32\times300$ 크기
- $r_k,\ s_k$ : 구성원별 조정 벡터 = PyTorch 예제에서 각각 32개와 300개의 조정값
- $W_k$ : 구성원별 가중치 행렬 = $W\odot(r_k s_k^\top)$
- $\odot$ : 같은 위치끼리의 곱 = 두 행렬에서 행·열 번호가 같은 값끼리 곱함

$$
\begin{align}
W_k &=
\underbrace{W}_{\text{공통 가중치}}
\odot
\underbrace{(r_k s_k^\top)}_{\text{구성원별 조정}}
\end{align}
$$

**실습.** 학습 시 구성원별 손실을 계산하고, 추론 시 예측을 평균합니다.
단일 MLP와 독립적으로 학습한 여러 모델의 앙상블(Deep Ensemble)에 대해 정확도, 매개변수 수, 추론 시간을 비교합니다.
구성원 간 예측 분산을 불확실성 지표로 쓸 때는 실제 오차나 예측 구간의 포함률과 얼마나 잘 맞는지 검증합니다.

**PyTorch 예제.** TabM의 기반인 BatchEnsemble 층 하나를 구현합니다.
입력 축을 조정하는 `s`와 출력 축을 조정하는 `r`만 구성원별로 다르며, 선형층의 가중치는 공유합니다.

```python
K, H = 4, 32
shared = nn.Linear(D, H, bias=False)
s = nn.Parameter(1 + 0.02 * torch.randn(K, D))
r = nn.Parameter(1 + 0.02 * torch.randn(K, H))
head = nn.Linear(H, M)

hidden = shared(x[:, None, :] * s) * r  # [B, K, H]
member_pred = head(F.gelu(hidden))     # [B, K, M]
loss = (member_pred - y[:, None, :]).square().mean()
pred = member_pred.mean(dim=1)         # [B, M]
```

완전한 TabM 구현에서는 구성원별 조정을 여러 층에 적용할 수 있습니다.
이 예제에서는 구성원별 예측에 손실을 주고, 최종 예측은 구성원 축에서 평균합니다.

### 경로 정보를 반영한 신경망

![종–기능 주석이 허용하는 연결로 종 풍부도를 경로 표현에 모으는 예](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/005-pathway-network.png)

경로 연결을 모델에 넣으면 여러 종이 공유하는 기능을 하나의 표현으로 묶을 수 있습니다.
아래 식의 마스크는 주석으로 뒷받침되는 입력–경로 연결만 허용합니다.
PASNet은 경로 주석을 신경망의 연결 구조에 반영한 사례입니다.

종 풍부도만 입력할 경우 종–기능 주석을 통해 경로에 연결합니다.
같은 종 안에서도 균주마다 보유 기능이 다를 수 있으므로, 이 경로 표현은 표본에서 직접 측정한 기능 풍부도와 다릅니다.
주석이 불완전하면 엄격한 마스크가 유용한 연결까지 차단할 수 있습니다.

- $x$ : 입력 벡터 = 한 표본의 종 풍부도 300개
- $W$ : 연결 가중치 행렬 = PyTorch 예제에서 $4\times300$ 크기
- $A$ : 연결 마스크 = 허용된 연결은 $1$, 차단된 연결은 $0$
- $b$ : 편향 = PyTorch 예제에서 경로별 1개씩 총 4개
- $\sigma$ : 활성화 함수 = PyTorch 예제에서 GELU
- $h_{\mathrm{dense}}$ : 전체 연결 층의 출력 = $\sigma(Wx+b)$
- $h_{\mathrm{masked}}$ : 마스크를 적용한 층의 출력 = $\sigma((W\odot A)x+b)$
- $i,\ j$ : 연결의 행과 열 번호 = PyTorch 예제에서 $i=1,\ldots,4$ 및 $j=1,\ldots,300$

$$
\begin{align}
h_{\mathrm{dense}} &= \sigma(Wx+b) \\
h_{\mathrm{masked}} &= \sigma\bigl((W\odot A)x+b\bigr) \\
(W\odot A)_{ij} &=
\begin{cases}
W_{ij}, & A_{ij}=1 \quad (\text{연결 유지}) \\
0, & A_{ij}=0 \quad (\text{연결 차단})
\end{cases}
\end{align}
$$

**실습.** 같은 종 풍부도 표로 일반 MLP와 경로 정보를 넣은 MLP를 비교합니다.
경로 연결을 강제하는 마스크와 자유롭게 연결하는 가지를 추가한 모델을 비교할 수 있습니다.
표본별 KEGG Orthology(KO) 풍부도를 확보했다면 먼저 일반 MLP에서 KO의 추가 효과를 비교합니다.
그다음 같은 입력을 사용해 경로 연결 구조의 효과를 비교합니다.

**PyTorch 예제.** 예시 연결을 0과 1로 표시합니다.
경로 층의 가중치에 마스크를 곱하면 허용된 종–경로 연결만 순전파와 기울기 계산에 참여합니다.

```python
P = 4
allowed = torch.zeros(P, D)
allowed[torch.arange(D) % P, torch.arange(D)] = 1  # 임의의 예시 연결

pathway_layer = nn.Linear(D, P)
head = nn.Linear(P, M)
pathways = F.gelu(F.linear(x, pathway_layer.weight * allowed, pathway_layer.bias))
pred = head(pathways)  # [B, M]
loss = F.mse_loss(pred, y)
```

### Masked Autoencoder

![가린 종 풍부도 값을 복원하고 원래 값과 비교하는 자기지도 학습](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/006-masked-autoencoder.png)

마스크드 오토인코더(Masked Autoencoder, MAE)는 WGS 표에서 일부 값만 보여 주고 가려진 값을 맞히도록 학습합니다.
원래 WGS 값 자체가 정답이므로 대사체 측정값이 없는 표본도 사전학습에 쓸 수 있습니다.

- $\mathcal{M}$ : 가린 특성의 위치 집합 = 가린 종의 열 번호
- $|\mathcal{M}|$ : 가린 특성의 수 = 손계산에서 $2$, PyTorch 예제에서 $300/4=75$
- $j$ : 특성 위치 = $j\in\mathcal{M}$인 열만 손실에 포함
- $x_j$ : 원래 값 = 가리기 전의 해당 열 관측값
- $\hat{x}_j$ : 복원한 값 = 디코더가 복원한 해당 열의 값
- $\mathcal{L}_{\mathrm{MAE}}$ : 복원 손실 = 손계산에서 $(1^2+2^2)/2=2.5$

$$
\begin{align}
\mathcal{L}_{\mathrm{MAE}}
&= \frac{1}{|\mathcal{M}|}\sum_{j\in\mathcal{M}}
\underbrace{(x_j-\hat{x}_j)^2}_{\text{가린 위치의 제곱 오차}} \\
\frac{1^2+2^2}{2} &= 2.5
\end{align}
$$

**실습.** 일반 오토인코더와 노이즈 제거 오토인코더를 구현한 뒤 무작위 또는 경로 단위로 입력을 가립니다.
WGS 풍부도의 0값과 조성 자료 특성을 고려해 마스킹 비율을 비교합니다.
대사체 측정이 없는 WGS를 활용해 인코더를 사전학습하고, 짝지어진 학습 표본에서 인코더를 고정한 선형 예측과 전체 미세조정을 비교합니다.
사전학습 없이 초기화한 동일 구조를 기준으로 둡니다.

신경망 설계는 층과 연결을 정하는 일입니다.
미세조정은 사전학습 가중치에서 출발해 대사체 예측 손실로 인코더의 일부 또는 전부를 갱신하는 일입니다.
동일 구조의 무작위 초기화와 미세조정을 비교하면 사전학습 초기화의 효과를, 인코더 고정과 미세조정을 비교하면 인코더 갱신의 효과를 살펴볼 수 있습니다.
외부 Foundation model을 사용하려면 모델이 요구하는 입력 단위와 형식이 표본별 종 풍부도 표에 맞는지 확인합니다.

**PyTorch 예제.** 종 풍부도 일부를 가리고, 마스크를 입력에 함께 전달합니다.
마스크 덕분에 인코더는 가리기 위해 넣은 0과 원래 입력값 0을 구별할 수 있습니다.

```python
masked = torch.randperm(D)[: D // 4]
mask = torch.zeros_like(x, dtype=torch.bool)
mask[:, masked] = True

encoder = nn.Sequential(nn.Linear(2 * D, 64), nn.GELU())
decoder = nn.Linear(64, D)
visible = x.masked_fill(mask, 0)
reconstructed = decoder(encoder(torch.cat((visible, mask.to(x.dtype)), dim=-1)))
loss = F.mse_loss(reconstructed[mask], x[mask])

# 사전학습한 인코더를 WGS → 대사체 예측으로 전환
head = nn.Linear(64, M)
pred = head(encoder(torch.cat((x, torch.zeros_like(x)), dim=-1)))  # [B, M]
```

## 구조 모델과 두 오믹스의 표현 연결

### Cross-Attention

![대사체별 질의와 종 토큰의 키로 가중치를 계산해 종 토큰의 값을 합산하는 과정](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/007-cross-attention.png)

각 표본에서 종 ID와 풍부도를 결합해 종 토큰 300개를 만들고, 대사체별로 학습 가능한 질의 400개를 둡니다.
각 질의는 그 표본의 종 토큰을 읽고 필요한 정보를 가중합합니다.
같은 대사체도 종 풍부도에 따라 다른 조합을 읽을 수 있습니다.
종의 조합이 표본 간에 거의 일정하거나 독립 표본이 적으면 이 추가 유연성의 이점은 제한적일 수 있습니다.

- $Q$ : 대사체별 질의 행렬 = 표본당 대사체 400개에 대응하는 질의
- $K$ : WGS 특성의 키 행렬 = 표본당 종 토큰 300개에서 만든 키
- $V$ : WGS 특성의 값 행렬 = 표본당 종 토큰 300개에서 만든 값
- $d_k$ : 질의와 키의 벡터 차원 = PyTorch 예제에서 헤드 1개일 때 $32$, 4개일 때 $8$
- $S$ : 특성별 점수 행렬 = 헤드별 $400\times300$ 크기
- $A$ : 특성별 가중치 행렬 = 헤드별 각 행의 합이 $1$인 $400\times300$ 행렬
- $i,\ j$ : 질의와 키의 번호 = $i=1,\ldots,400$ 및 $j=1,\ldots,300$

$$
\begin{align}
S &= \frac{QK^\top}{\sqrt{d_k}} \\
A &= \operatorname{softmax}_{\text{키 방향}}(S),
\qquad \sum_j A_{ij}=1 \\
\operatorname{Attention}(Q,K,V) &=
\underbrace{AV}_{\text{WGS 값의 가중평균}}
\end{align}
$$

**실습.** Self-Attention과 Multi-Head Attention을 익힌 뒤 학습 가능한 대사체별 임베딩을 질의로 사용합니다.
WGS 특성 토큰으로 키와 값을 만들어 대사체마다 다른 입력 표현을 읽도록 설계합니다.
예측 대상의 실제 측정값을 질의에 넣으면 평가에 정답이 노출됩니다.
Attention 가중치는 모델 내부의 가중치이며 그 자체로 생물학적 인과를 뒷받침하지 않습니다.

**PyTorch 예제.** 두 구조가 사용하는 종 토큰은 같습니다.
Self-Attention은 종이 다른 종을 읽고, Cross-Attention은 학습 가능한 대사체 질의가 종을 읽습니다.
`heads=1`과 `heads=4`는 같은 코드 경로에서 비교할 수 있습니다.

```python
E = 32
taxon_ids = nn.Parameter(torch.randn(D, E) * 0.02)
abundance_projection = nn.Linear(1, E, bias=False)
taxa = taxon_ids + abundance_projection(x.unsqueeze(-1))  # [B, D, E]

# Self-Attention: Q, K, V가 모두 종 토큰이다.
self_attention = nn.MultiheadAttention(E, 4, batch_first=True)
taxon_context, _ = self_attention(taxa, taxa, taxa, need_weights=False)
self_head = nn.Linear(E, M)
self_pred = self_head((taxa + taxon_context).mean(dim=1))  # [B, M]

# Cross-Attention: Q는 대사체 질의이고 K, V는 종 토큰이다.
metabolite_queries = nn.Parameter(torch.randn(M, E) * 0.02)
queries = metabolite_queries.unsqueeze(0).expand(B, -1, -1)  # [B, M, E]
cross_head = nn.Linear(E, 1)

for heads in (1, 4):
    cross_attention = nn.MultiheadAttention(E, heads, batch_first=True)
    context, weights = cross_attention(queries, taxa, taxa, average_attn_weights=False)
    cross_pred = cross_head(context).squeeze(-1)  # [B, M]
    assert weights.shape == (B, heads, M, D)
    loss = F.mse_loss(cross_pred, y)
```

임베딩 폭이 32일 때 1개 Head는 32차원 전체를 한 번 읽고, 4개 Head는 8차원 표현에서 각각 읽은 결과를 합칩니다.
`weights[b, h, m, d]`는 표본 `b`에서 Head `h`가 대사체 `m`을 예측할 때 종 `d`에 준 가중치입니다.
이 블록의 반복문은 텐서 모양을 확인합니다.
실제 비교는 각 모델을 처음부터 별도로 학습합니다.

### 이종 그래프 신경망

![관계 유형에 따라 변환한 메시지를 합쳐 경로 노드의 표현을 갱신하는 예](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/008-heterogeneous-gnn.png)

미생물, 유전자, 경로, 대사체를 그래프의 노드로 두면 연결을 따라 정보를 모을 수 있습니다.
관계를 여러 종류로 나누면 유전자와 경로의 연결, 경로와 대사체의 연결을 서로 다른 방식으로 처리할 수 있습니다.

- $v,\ u$ : 갱신할 노드와 이웃 노드 = $v$는 현재 갱신 대상, $u$는 $v$와 연결된 노드
- $\ell$ : 층 번호 = $0,1,\ldots$ 중 현재 단계
- $h_v^{(\ell)},\ h_u^{(\ell)}$ : 현재 노드와 이웃 노드의 표현 = 현재 층에서 각각 $v$와 $u$에 저장된 벡터
- $h_v^{(\ell+1)}$ : 갱신된 노드 표현 = 자기 메시지와 이웃 메시지를 합하고 활성화한 벡터
- $r,\ R$ : 관계 유형과 관계 유형 집합 = PyTorch 예제의 두 유형은 종 → 경로와 경로 → 대사체
- $\mathcal{N}_r(v)$ : 관계별 이웃 집합 = $v$에 관계 $r$로 연결된 노드의 집합
- $W_0,\ W_r$ : 자기 정보와 관계별 이웃 정보에 적용하는 가중치 = 자기 정보용 행렬과 관계 $r$의 메시지 변환 행렬
- $c_{v,r}$ : 관계별 정규화 계수 = 관계별 평균을 쓸 때 $|\mathcal{N}_r(v)|$
- $\sigma$ : 활성화 함수 = PyTorch 예제의 종 → 경로 집계에서 GELU

$$
\begin{align}
h_v^{(\ell+1)}
&= \sigma\left(
\underbrace{W_0h_v^{(\ell)}}_{\text{자기 정보}}
+\underbrace{\sum_{r\in R}\sum_{u\in\mathcal{N}_r(v)}
\frac{W_rh_u^{(\ell)}}{c_{v,r}}}_{\text{관계별 이웃 정보의 합}}
\right)
\end{align}
$$

**실습.** GCN, GraphSAGE, GAT에서 메시지 전달을 익힌 뒤 R-GCN과 Heterogeneous Graph Transformer로 확장합니다.
KEGG나 MetaCyc에서 가져온 관계로 그래프를 구성하고, 표본별 WGS 풍부도를 노드 특성으로 넣습니다.
경로 마스크 모델이나 관계 유형을 합친 그래프와 비교하면 유형별 관계를 구분하는 효과를 평가할 수 있습니다.

**PyTorch 예제.** 종 → 경로와 경로 → 대사체를 다른 관계로 두고 각 관계에 별도의 메시지 변환을 사용합니다.
같은 관계의 이웃은 평균합니다.
그래프 연결은 실행을 위한 가상 예시입니다.

```python
P, E = 4, 16
taxon_to_pathway = (torch.arange(P)[:, None] == torch.arange(D) % P).float()
pathway_to_metabolite = (torch.arange(M)[:, None] % P == torch.arange(P)).float()
taxon_to_pathway /= taxon_to_pathway.sum(dim=1, keepdim=True).clamp_min(1)

taxon_message = nn.Linear(1, E, bias=False)
pathway_message = nn.Linear(E, E, bias=False)
head = nn.Linear(E, 1)

taxa = taxon_message(x.unsqueeze(-1))                      # [B, D, E]
pathways = F.gelu(taxon_to_pathway @ taxa)                 # [B, P, E]
metabolites = pathway_to_metabolite @ pathway_message(pathways)
pred = head(metabolites).squeeze(-1)                        # [B, M]
loss = F.mse_loss(pred, y)
```

경로 마스크 모델은 연결을 가중치에 적용합니다.
이 예제는 노드 표현을 만든 뒤 연결을 따라 두 단계의 메시지를 전달하는 구조를 보여 줍니다.

### Cross-modal VAE

![WGS에서 얻은 잠재 분포를 표본추출해 대사체를 교차 복원하는 경로](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/009-cross-modal-vae.png)

변분 오토인코더(variational autoencoder, VAE)는 입력을 압축할 때 잠재값 하나를 고정하는 대신 그 값이 나올 분포를 학습합니다.
두 종류의 오믹스에 적용하면 WGS에서 얻은 잠재값을 대사체 복원에 사용할 수 있습니다.

- $x$ : 입력 = 기본 수식에서는 복원할 입력, 교차 복원 코드에서는 WGS 풍부도 300개
- $z$ : 잠재 변수 = PyTorch 예제에서 잠재값 8개
- $\phi,\ \theta$ : 인코더와 디코더의 매개변수 = 훈련 중 학습하는 두 신경망의 가중치와 편향
- $q_\phi(z\mid x)$ : 인코더가 추정한 잠재 분포 = 인코더가 평균과 분산을 정하는 대각 가우시안 분포
- $p_\theta(x\mid z)$ : 디코더의 복원 분포 = 잠재 변수로 복원할 입력의 조건부 분포
- $p(z)$ : 잠재 변수의 기준 분포 = PyTorch 예제에서 $\mathcal N(0,I)$
- $D_{\mathrm{KL}}$ : 분포 차이를 나타내는 KL 발산 = $q_\phi(z\mid x)$에서 $p(z)$로의 KL 발산
- $\mathcal{L}_{\mathrm{VAE}}$ : 기본 VAE 손실 = 평균 복원 손실과 KL 발산의 합

$$
\begin{align}
\mathcal{L}_{\mathrm{VAE}}
&= \underbrace{-\mathbb{E}_{q_\phi(z\mid x)}
  [\log p_\theta(x\mid z)]}_{\text{평균 복원 손실}} \\
&\quad + \underbrace{D_{\mathrm{KL}}
  \bigl(q_\phi(z\mid x)\,\|\,p(z)\bigr)}_{\text{기준 분포와의 차이}}
\end{align}
$$

**실습.** 재매개변수화, $\beta$-VAE와 잠재 변수를 디코더가 무시하는 현상(posterior collapse)을 익힙니다.
두 오믹스의 인코더를 연결할 때 Product of Experts와 Mixture of Experts를 살펴보고, WGS 인코더에서 얻은 잠재 표현을 대사체 디코더에 전달하는 교차 복원을 구현합니다.
평가 시에는 WGS만 관측한 조건에서 기준 회귀 모델과 비교합니다.

**PyTorch 예제.** WGS 인코더가 잠재분포의 평균과 로그분산을 만들고, 그 분포에서 뽑은 잠재값으로 대사체를 복원합니다.
WGS → 대사체 교차 복원 경로만 구현한 예입니다.

```python
Z = 8
encoder = nn.Sequential(nn.Linear(D, 32), nn.GELU(), nn.Linear(32, 2 * Z))
decoder = nn.Sequential(nn.Linear(Z, 32), nn.GELU(), nn.Linear(32, M))

mu, logvar = encoder(x).chunk(2, dim=-1)
z = mu + torch.exp(0.5 * logvar) * torch.randn_like(mu)
pred = decoder(z)  # [B, M]
reconstruction = 0.5 * (pred - y).square().sum(dim=-1).mean()
kl = 0.5 * (mu.square() + logvar.exp() - 1 - logvar).sum(dim=-1).mean()
loss = reconstruction + kl
```

기본 MLP는 동일 입력에 대해 고정된 출력을 계산합니다.
이 예제는 학습이 끝나면 같은 WGS에서도 잠재값을 다시 뽑아 여러 대사체 벡터를 만들 수 있습니다.

### 대조학습

![같은 표본의 WGS·대사체 표현과 다른 표본의 표현을 비교하는 과정](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/010-contrastive-learning.png)

대조학습은 같은 표본에서 나온 WGS와 대사체의 표현이 서로 비슷해지도록 학습합니다.
한 WGS 표본에 대해 함께 학습하는 다른 대사체 표본 중에서 짝을 찾는 문제로 볼 수 있습니다.

- $i$ : 기준 WGS 표본의 번호 = $1,\ldots,B$
- $j$ : 배치 안 대사체 후보의 번호 = $1,\ldots,B$
- $z_i^x$ : 기준 WGS 표현 = PyTorch 예제에서 16차원 벡터
- $z_j^y$ : 배치 안 대사체 후보 표현 = PyTorch 예제에서 16차원 벡터
- $z_i^y$ : 기준 WGS와 짝이 맞는 대사체 표현 = $j=i$인 후보의 대사체 표현
- $\operatorname{sim}$ : 표현 간 유사도 함수 = 예제에서는 정규화한 두 벡터의 내적
- $\tau$ : 온도 = PyTorch 예제에서 $0.1$
- $\mathcal{L}_i$ : InfoNCE 손실 = 정답 짝에 배정한 확률의 음의 로그

$$
\begin{align}
\mathcal{L}_i
&= -\log
\frac{\overbrace{\exp(\operatorname{sim}(z_i^x,z_i^y)/\tau)}^{\text{정답 짝의 점수}}}
     {\underbrace{\sum_j \exp(\operatorname{sim}(z_i^x,z_j^y)/\tau)}_{\text{모든 후보의 점수 합}}}
\end{align}
$$

**실습.** CLIP은 두 종류의 입력을 같은 표본 기준으로 짝짓는 방식을 보여 줍니다.
실습에서는 코사인 유사도와 투영층을 활용하고, 양성·음성 쌍을 구성합니다.
표현을 정렬한 뒤 WGS 인코더에 회귀 출력층을 붙여 대사체 예측에 도움이 되는지 평가합니다.
서로 다른 표본도 대사 상태가 비슷할 수 있으므로 배치의 모든 비대응 쌍을 음성으로 처리했을 때의 영향을 확인합니다.

**PyTorch 예제.** 같은 배치에서 `x[i]`와 `y[i]`가 한 쌍입니다.
두 인코더의 결과로 `[B, B]` 유사도 행렬을 만들고, 대각선의 대응 표본을 찾도록 양방향 분류 손실을 계산합니다.

```python
E = 16
wgs_encoder = nn.Linear(D, E)
metabolite_encoder = nn.Linear(M, E)
wgs_latent = F.normalize(wgs_encoder(x), dim=-1)
metabolite_latent = F.normalize(metabolite_encoder(y), dim=-1)
logits = wgs_latent @ metabolite_latent.T / 0.1
labels = torch.arange(x.size(0), device=x.device)
loss = (F.cross_entropy(logits, labels) + F.cross_entropy(logits.T, labels)) / 2

# WGS 인코더에 별도의 대사체 예측층을 붙인다.
regression_head = nn.Linear(E, M)
pred = regression_head(wgs_encoder(x))
regression_loss = F.mse_loss(pred, y)
```

대조 손실은 짝을 찾는 표현을 학습합니다.
대사체 값을 예측하려면 사전학습 뒤 회귀층을 연결하고 대사체 측정값에 맞춰 학습합니다.

## 시간 변화와 여러 가능한 결과를 다루는 모델

### Neural ODE

![신경망의 변화율을 적분해 불규칙한 관측 시점 사이의 상태를 추정하는 예](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/011-neural-ode.png)

Neural ODE는 현재 상태를 보고 상태가 얼마나 빠르게 바뀌는지 예측합니다.
그 변화율을 시간에 따라 누적하면 측정 시점 사이의 상태를 추정할 수 있습니다.

- $t$ : 연속 시간 = PyTorch 예제의 적분 범위는 $0$에서 $0.9$까지
- $h(t)$ : 시간에 따른 상태 = PyTorch 예제에서 상태값 16개
- $f_\theta$ : 변화율을 계산하는 신경망 = PyTorch 예제에서 상태와 시각을 받는 `rate`
- $\theta$ : 신경망 매개변수 = 변화율 신경망에서 학습하는 가중치와 편향
- $k$ : 적분 단계 번호 = PyTorch 예제에서 두 적분 구간에 차례로 $0,1$
- $t_k$ : 현재 시점 = PyTorch 예제에서 $0$ 또는 $0.25$
- $\Delta t$ : 시간 간격 = $t_{k+1}-t_k$로 계산하며 PyTorch 예제에서는 $0.25$와 $0.65$
- $h_k,\ h_{k+1}$ : 현재 단계와 다음 단계의 상태 = 각각 $h(t_k)$와 다음 시점의 근삿값

$$
\begin{align}
\frac{dh(t)}{dt} &= f_\theta(h(t),t) \\
h_{k+1} &=
\underbrace{h_k}_{\text{현재 상태}} +
\underbrace{\Delta t\,f_\theta(h_k,t_k)}_{\text{시간 간격}\,\times\,\text{변화율}}
\end{align}
$$

**실습.** 일반 미분방정식(ordinary differential equation, ODE), 오일러와 룽게–쿠타 적분, 수반 민감도 방법을 익힌 뒤 Latent ODE로 확장합니다.
동일 개인의 반복 측정이 있다면 불규칙한 관측 시점 사이의 미생물군과 대사체 궤적을 추정합니다.
횡단면 자료만 있으면 개체별 시간 궤적을 검증하기 어려워 실습 우선순위를 낮춥니다.

**PyTorch 예제.** 한 배치의 공통 관측 시각 세 개를 가정합니다.
변화율을 출력하는 같은 신경망을 반복 사용하고, 각 구간의 길이를 곱해 오일러 적분을 합니다.

```python
times = x.new_tensor([0.0, 0.25, 0.9])
encoder = nn.Linear(D, 16)
rate = nn.Sequential(nn.Linear(17, 32), nn.Tanh(), nn.Linear(32, 16))
head = nn.Linear(16, M)

h = encoder(x)
states = [h]
for start, end in zip(times[:-1], times[1:]):
    time_input = start.expand(x.size(0), 1)
    derivative = rate(torch.cat((h, time_input), dim=-1))
    h = h + (end - start) * derivative
    states.append(h)

trajectory = head(torch.stack(states, dim=1))  # [B, 3, M]
observed_last = y  # 예제에서는 마지막 시점의 관측으로 가정
loss = F.mse_loss(trajectory[:, -1], observed_last)
```

시간 간격이 모델의 계산에 직접 들어갑니다.
실제 종단 학습에서는 개인별 관측 시각과 대사체 측정값을 대응시키고, 관측한 시점의 예측값에서 손실을 계산합니다.

### Conditional Diffusion

![학습에서 잡음을 예측하는 경로와 생성에서 조건부로 잡음을 제거하는 경로](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/012-conditional-diffusion.png)

조건부 확산 모델은 WGS 하나에서 가능한 여러 대사체 벡터를 생성합니다.
학습할 때는 실제 대사체 벡터에 무작위 잡음을 더하고, WGS를 참고해 어떤 잡음을 더했는지 맞히도록 훈련합니다.

- $x$ : WGS 조건 벡터 = 종 풍부도 300개
- $y_0$ : 원래 대사체 벡터 = 잡음을 넣기 전 대사체 값 400개
- $t$ : 확산 단계 = PyTorch 예제의 단계 인덱스 $0,\ldots,19$
- $y_t$ : 잡음을 더한 대사체 벡터 = PyTorch 예제에서 $\sqrt{\bar\alpha_t}\,y_0+\sqrt{1-\bar\alpha_t}\,\epsilon$
- $\epsilon$ : 실제로 더한 잡음 = PyTorch 예제에서 표준정규 난수 400개
- $\epsilon_\theta(y_t,t,x)$ : 신경망이 추정한 잡음 = 신경망이 출력한 잡음 추정값 400개
- $\theta$ : 신경망 매개변수 = 잡음 예측 신경망에서 학습하는 가중치와 편향
- $\mathcal{L}_{\mathrm{diff}}$ : 잡음 예측 손실 = 실제 잡음과 추정 잡음의 제곱오차 기댓값

$$
\begin{align}
\mathcal{L}_{\mathrm{diff}}
&= \mathbb{E}_{(x,y_0),\,t,\,\epsilon}
\left[
\underbrace{\left\|\epsilon-\epsilon_\theta(y_t,t,x)\right\|_2^2}
_{\text{실제 잡음과 추정 잡음의 제곱 오차}}
\right]
\end{align}
$$

**실습.** 가우시안 분포, 마르코프 과정, 잡음 제거 확산 확률 모형(DDPM), 스코어 매칭 순서로 공부합니다.
한 WGS 프로필에서 여러 대사체 벡터를 생성해 분포와 공분산 보존을 평가합니다.
연구 목표가 대사체별 단일 예측값이라면 MLP 또는 확률적 회귀에서 먼저 필요한 예측 성능을 확인합니다.

**PyTorch 예제.** 학습에서는 `[WGS, 잡음이 섞인 대사체, 단계]`에서 잡음을 예측합니다.
생성에서는 난수로 시작해 WGS를 조건으로 잡음을 단계별로 제거합니다.

```python
steps = 20
betas = torch.linspace(0.01, 0.20, steps, device=x.device)
alphas = 1 - betas
alpha_bar = alphas.cumprod(dim=0)
denoiser = nn.Sequential(nn.Linear(D + M + 1, 64), nn.GELU(), nn.Linear(64, M))

t = torch.randint(steps, (x.size(0),), device=x.device)
noise = torch.randn_like(y)
signal = alpha_bar[t, None]
noisy = signal.sqrt() * y + (1 - signal).sqrt() * noise
predicted_noise = denoiser(torch.cat((x, noisy, t[:, None] / steps), dim=-1))
loss = F.mse_loss(predicted_noise, noise)

# 학습 완료 후 사용하는 한 번의 역확산 샘플링
with torch.no_grad():
    sample = torch.randn_like(y)
    for step in reversed(range(steps)):
        time = x.new_full((x.size(0), 1), step / steps)
        eps = denoiser(torch.cat((x, sample, time), dim=-1))
        sample = (sample - betas[step] * eps / (1 - alpha_bar[step]).sqrt()) / alphas[step].sqrt()
        if step > 0:
            variance = betas[step] * (1 - alpha_bar[step - 1]) / (1 - alpha_bar[step])
            sample = sample + variance.sqrt() * torch.randn_like(sample)
```

`sample[B, M]`은 표본마다 생성한 대사체 벡터 한 개입니다.
같은 WGS에서 시작 잡음을 바꾸면 여러 벡터를 생성할 수 있습니다.
임의 입력과 미학습 가중치로 실행한 이 예제는 텐서 흐름을 확인하는 용도입니다.

## 모델 비교와 검증

- **코호트 단위 평가.** 코호트를 하나씩 제외하고 나머지 코호트에서 학습합니다.
모든 모델에 같은 분할을 적용하고, 같은 환자의 표본이 훈련과 평가에 걸치지 않도록 합니다.
전처리 모수, 특성 선택과 모델 설정은 훈련 코호트 안에서 결정합니다.
사전학습에 쓰인 데이터와 평가 표본의 중복도 확인합니다.
- **측정값 대응과 전처리.** 코호트별 종 분류 체계, 대사체 식별자, 측정 단위와 플랫폼을 확인합니다.
같은 대사체 이름이라도 단위나 신호 스케일을 맞출 근거가 부족하면 원척도 오차를 직접 합쳐 해석하기 어렵습니다.
상대 풍부도에는 중심 로그비(CLR)나 등거리 로그비(ILR) 변환을 검토하고 0의 처리 원칙을 정합니다.
대사체 결측은 원인을 확인한 뒤 관측값에만 적용하는 손실을 고려합니다.
- **점 예측.** 평균절대오차(MAE)를 코호트별·대사체별로 계산하고 평가에 사용한 관측 표본 수를 함께 기록합니다.
스케일이 다른 대사체의 오차를 요약할 때는 훈련 데이터에서 추정한 공통 규칙으로 척도를 맞춥니다.
평균제곱근오차(RMSE), 결정계수 $R^2$ 또는 Pearson·Spearman 상관을 추가해 큰 오차, 기준 예측 대비 설명력, 측정값과의 연관을 살펴볼 수 있습니다.
- **분포 예측.** 분포 거리는 에너지 거리 또는 최대 평균 불일치(MMD)로 비교하고, 대사체 간 공분산이 보존되는지 확인합니다.
예측 구간은 명목 수준과 실제 포함률, 구간 폭을 함께 보고합니다.
데이터의 변동성과 모델 자체의 불확실성을 구분해 해석합니다.
- **구성 요소의 기여와 비용.** 잔차 연결, 경로 정보, 사전학습, 대조학습을 하나씩 제거하거나 추가해 효과를 비교합니다.
매개변수 수, 부동소수점 연산량(FLOPs), 추론 시간을 동일한 측정 조건에서 기록합니다.

통합 모델을 실험할 때는 MAE로 사전학습한 WGS 인코더와 경로 기반 인코더를 결합하고, 필요하면 Cross-Attention으로 특징을 합칩니다.
대조학습은 짝지어진 표본의 표현을 학습할 때 적용할 수 있습니다.
평가에서 기여를 확인한 구성 요소를 사용하고, 점 예측에는 회귀 출력층을, 분포 예측에는 VAE나 확산 모델을 연결합니다.

## WGS 대사체 예측 PyTorch 전체 예제

임의로 생성한 표본 8개, 종 특성 6개, 대사체 3개로 모델별 학습 단계를 한 번씩 실행합니다.
선형 모델의 학습 단계는 Elastic Net 노트에서 단계별로 설명합니다.

```python
import torch
from torch import nn
from torch.nn import functional as F

class ResidualMLP(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32):
        super().__init__()
        self.embed = nn.Linear(n_taxa, width)
        self.block = nn.Sequential(nn.Linear(width, width), nn.GELU(), nn.Linear(width, width))
        self.output = nn.Linear(width, n_metabolites)

    def forward(self, x):
        h = self.embed(x)
        return self.output(h + self.block(h))

class TaxonTokens(nn.Module):
    def __init__(self, n_taxa, width):
        super().__init__()
        self.taxon_id = nn.Parameter(torch.randn(n_taxa, width) * 0.02)
        self.abundance = nn.Linear(1, width, bias=False)

    def forward(self, x):
        return self.taxon_id + self.abundance(x.unsqueeze(-1))  # [B, D, E]

class SelfAttentionRegressor(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32, heads=4):
        super().__init__()
        self.tokens = TaxonTokens(n_taxa, width)
        self.attention = nn.MultiheadAttention(width, heads, batch_first=True)
        self.output = nn.Linear(width, n_metabolites)

    def forward(self, x):
        taxa = self.tokens(x)
        context, _ = self.attention(taxa, taxa, taxa, need_weights=False)
        return self.output((taxa + context).mean(dim=1))

class CrossAttentionRegressor(nn.Module):
    def __init__(self, n_taxa, n_metabolites, width=32, heads=4):
        super().__init__()
        self.tokens = TaxonTokens(n_taxa, width)
        self.queries = nn.Parameter(torch.randn(n_metabolites, width) * 0.02)
        self.attention = nn.MultiheadAttention(width, heads, batch_first=True)
        self.output = nn.Linear(width, 1)

    def forward(self, x):
        taxa = self.tokens(x)  # [B, D, E]
        queries = self.queries.unsqueeze(0).expand(x.size(0), -1, -1)  # [B, M, E]
        context, _ = self.attention(queries, taxa, taxa, need_weights=False)
        return self.output(context).squeeze(-1)  # [B, M]

def pairwise_rank_loss(pred, target):
    # shortcut: all pairs in one comparable batch, sample pairs for large batches
    first, second = torch.triu_indices(pred.size(0), pred.size(0), offset=1, device=pred.device)
    target_diff = target[first] - target[second]  # [pairs, M]
    pred_diff = pred[first] - pred[second]
    valid = torch.isfinite(target_diff) & (target_diff != 0)
    loss = F.softplus(-target_diff[valid].sign() * pred_diff[valid])
    return loss.sum() / valid.sum().clamp_min(1)

def main():
    torch.manual_seed(7)
    B, D, M = 8, 6, 3
    hidden_width = 512
    x = torch.randn(B, D)  # toy data in place of transformed abundance
    y = torch.randn(B, M)  # toy data in place of measured metabolites

    def mlp():
        return nn.Sequential(nn.Linear(D, hidden_width), nn.GELU(), nn.Linear(hidden_width, M))

    models = {
        'Linear': nn.Linear(D, M),
        'MLP-value': mlp(),
        'MLP-rank': mlp(),
        'Bottleneck MLP': nn.Sequential(
            nn.Linear(D, hidden_width), nn.GELU(), nn.Linear(hidden_width, 2), nn.Linear(2, M)
        ),
        'Residual MLP': ResidualMLP(D, M),
        'Self-Attention': SelfAttentionRegressor(D, M),
        'Cross-Attention (1 head)': CrossAttentionRegressor(D, M, heads=1),
        'Cross-Attention (4 heads)': CrossAttentionRegressor(D, M, heads=4),
    }
    models['MLP-rank'].load_state_dict(models['MLP-value'].state_dict())
    models['Cross-Attention (4 heads)'].load_state_dict(models['Cross-Attention (1 head)'].state_dict())

    for name, model in models.items():
        optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
        optimizer.zero_grad()
        pred = model(x)
        assert pred.shape == y.shape
        loss = pairwise_rank_loss(pred, y) if name == 'MLP-rank' else F.mse_loss(pred, y)
        if name == 'Linear':
            loss = loss + 0.01 * model.weight.abs().sum() + 0.01 * model.weight.square().sum()
        assert torch.isfinite(loss)
        loss.backward()
        optimizer.step()
        print(f'{name:26s}  output={tuple(pred.shape)}  loss={loss.item():.4f}')

    ordered = torch.arange(4.0).reshape(-1, 1)
    assert pairwise_rank_loss(ordered, ordered) < pairwise_rank_loss(-ordered, ordered)
    assert pairwise_rank_loss(ordered, torch.zeros_like(ordered)).item() == 0
    model = models['Cross-Attention (4 heads)']
    queries = model.queries.unsqueeze(0).expand(B, -1, -1)
    taxa = model.tokens(x)
    with torch.no_grad():
        _, weights = model.attention(queries, taxa, taxa, average_attn_weights=False)
    assert weights.shape == (B, 4, M, D)
    torch.testing.assert_close(weights.sum(dim=-1), torch.ones(B, 4, M))
    print(f'Cross-Attention weights: {tuple(weights.shape)}')

if __name__ == '__main__':
    main()
```

## 참고 자료

- [생명정보학을 위한 딥러닝 입문](../신경망%20기초.md#딥러닝-입문)
- [013-wgs_metabolite_torch_examples.py](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/013-wgs_metabolite_torch_examples.py)
- [Elastic Net 노트](../../machine-learning/models/선형%20모델.md#pytorch-예제에서-목적함수를-계산하고-계수를-갱신하기)
- [은닉 유닛 64개를 사용한 기존 병목 비교 그림](../../../../attachments/notes/ai/deep-learning/wgs-metabolite/WGS-대사체-예측과-PyTorch-예제/014-basic-and-bottleneck-mlp.png)
- [Gorishniy Y, Rubachev I, Khrulkov V, Babenko A. Revisiting Deep Learning Models for Tabular Data. NeurIPS. 2021.](https://arxiv.org/abs/2106.11959)
- [Gorishniy Y, Kotelnikov A, Babenko A. TabM: Advancing Tabular Deep Learning with Parameter-Efficient Ensembling. ICLR. 2025.](https://arxiv.org/abs/2410.24210)
- [Hao J, Kim Y, Kim TK, Kang M. PASNet: pathway-associated sparse deep neural network for prognosis prediction from high-throughput data. BMC Bioinformatics. 2018. 19:510. doi:10.1186/s12859-018-2500-z.](https://pubmed.ncbi.nlm.nih.gov/30558539/)
- [He K et al. Masked Autoencoders Are Scalable Vision Learners. CVPR. 2022.](https://arxiv.org/abs/2111.06377)
- [Vaswani A et al. Attention Is All You Need. NeurIPS. 2017.](https://arxiv.org/abs/1706.03762)
- [Schlichtkrull M et al. Modeling Relational Data with Graph Convolutional Networks. ESWC. 2018.](https://arxiv.org/abs/1703.06103)
- [Hu Z, Dong Y, Wang K, Sun Y. Heterogeneous Graph Transformer. The Web Conference. 2020.](https://arxiv.org/abs/2003.01332)
- [Kingma DP, Welling M. Auto-Encoding Variational Bayes. ICLR. 2014.](https://arxiv.org/abs/1312.6114)
- [Radford A et al. Learning Transferable Visual Models From Natural Language Supervision. ICML. 2021.](https://arxiv.org/abs/2103.00020)
- [Chen RTQ, Rubanova Y, Bettencourt J, Duvenaud DK. Neural Ordinary Differential Equations. NeurIPS. 2018.](https://arxiv.org/abs/1806.07366)
- [Ho J, Jain A, Abbeel P. Denoising Diffusion Probabilistic Models. NeurIPS. 2020.](https://arxiv.org/abs/2006.11239)
- [Prince SJD. Understanding Deep Learning. MIT Press. 2023.](https://udlbook.github.io/udlbook/)
- [Dive into Deep Learning](https://d2l.ai/)
- [Karpathy A. Neural Networks: Zero to Hero. 온라인 강의.](https://karpathy.ai/zero-to-hero.html)
- [Stanford University. CS224W: Machine Learning with Graphs. 강의 자료.](https://web.stanford.edu/class/cs224w/)
- [PyTorch. PyTorch Tutorials. 공식 문서.](https://pytorch.org/tutorials/)
- [Yandex Research. Revisiting Deep Learning Models for Tabular Data (RTDL). GitHub 저장소.](https://github.com/yandex-research/rtdl-revisiting-models)
- [Yandex Research. TabM. GitHub 저장소.](https://github.com/yandex-research/tabm)
- [PyTorch Geometric. PyTorch Geometric Documentation. 공식 문서.](https://pytorch-geometric.readthedocs.io/)
- [scvi-tools. scvi-tools Documentation. 공식 문서.](https://docs.scvi-tools.org/)
- [Chen RTQ. torchdiffeq. GitHub 저장소.](https://github.com/rtqichen/torchdiffeq)
- [Hugging Face. Diffusers Documentation. 공식 문서.](https://huggingface.co/docs/diffusers/)
- [Izenman AJ. Reduced-rank regression for the multivariate linear model. Journal of Multivariate Analysis. 1975.](https://www.sciencedirect.com/science/article/pii/0047259X75900421)
- [Zou H, Hastie T. Regularization and Variable Selection Via the Elastic Net. Journal of the Royal Statistical Society Series B. 2005. 67(2), 301–320.](https://doi.org/10.1111/j.1467-9868.2005.00503.x)
