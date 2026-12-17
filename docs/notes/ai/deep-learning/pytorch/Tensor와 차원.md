---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Tensor와 차원

Tensor는 숫자를 축에 맞춰 저장합니다.
행이 시료이고 열이 species이면 두 시료에서 두 species를 관측한 입력의 모양은 (2, 2)입니다.

![두 시료의 입력 행렬에 가중치를 곱하고 편향을 더한 결과](../../../../attachments/notes/ai/deep-learning/pytorch/Tensor와-차원/001-01-tensor.png)

```python
import torch

x = torch.tensor([[0.2, 0.8], [0.5, 0.5]])
w = torch.tensor([[2.0, -1.0]])
prediction = x @ w.T + 0.5
```

결과는 (2, 1)이며 각 행의 예측은 0.1과 1.0입니다.
`x.mean(dim=0)`은 species별 평균, `x.mean(dim=1)`은 시료별 평균입니다.
CLR은 한 시료 안에서, 표준화는 훈련 시료에 걸쳐 각 열에서 계산합니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/pytorch/Tensor와-차원/002-01-tensor.excalidraw)
