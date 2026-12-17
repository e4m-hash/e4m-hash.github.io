---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# nn.Module과 층 구성

`nn.Module`은 학습할 매개변수와 연산을 묶습니다.
입력이 다음 층으로 순서대로 전달되는 MLP는 `nn.Sequential`로 표현할 수 있습니다.

![입력 2개에서 은닉값 4개를 거쳐 출력 1개를 계산합니다.](../../../../attachments/notes/ai/deep-learning/pytorch/nn.Module과-층-구성/001-03-module.png)

```python
from torch import nn

model = nn.Sequential(
    nn.Linear(2, 4),
    nn.ReLU(),
    nn.Dropout(0.1),
    nn.Linear(4, 1),
)
```

입력 두 개를 은닉값 네 개로 바꾼 뒤 출력 한 개를 계산합니다.
첫 층에 가중치 8개와 편향 4개, 마지막 층에 가중치 4개와 편향 1개가 있어 총 17개를 학습합니다.
ReLU와 Dropout은 이 예에서 학습할 매개변수가 없습니다.
출력층 뒤에 ReLU가 없어 음수인 CLR 값도 예측할 수 있습니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/pytorch/nn.Module과-층-구성/002-03-module.excalidraw)
