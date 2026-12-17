---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Autograd와 기울기

`requires_grad=True`인 가중치에서 시작한 연산을 PyTorch가 추적합니다.
손실에서 `backward()`를 호출하면 연쇄법칙으로 계산한 미분값이 `grad`에 누적됩니다.

![순전파에서 손실 1을 계산하고 역전파에서 기울기 −4를 구합니다.](../../../../attachments/notes/ai/deep-learning/pytorch/Autograd와-기울기/001-04-autograd.png)

```python
import torch

w = torch.tensor(1.0, requires_grad=True)
optimizer = torch.optim.SGD([w], lr=0.1)
optimizer.zero_grad()
prediction = 2 * w
loss = (prediction - 3).square()
loss.backward()
optimizer.step()
new_prediction = 2 * w
```

기울기는 −4이고 가중치는 1에서 1.4로 바뀝니다.
기존 `prediction`은 2로 남아 있습니다.
갱신된 가중치로 다시 계산한 `new_prediction`이 2.8입니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/pytorch/Autograd와-기울기/002-04-autograd.excalidraw)
