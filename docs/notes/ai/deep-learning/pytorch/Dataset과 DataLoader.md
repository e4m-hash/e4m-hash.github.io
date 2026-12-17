---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Dataset과 DataLoader

Dataset은 한 인덱스에 해당하는 입력과 정답을 꺼냅니다.
DataLoader는 여러 인덱스를 골라 한 배치로 만듭니다.

![입력과 정답을 한 쌍으로 섞어 크기 2와 1의 배치로 나눕니다.](../../../../attachments/notes/ai/deep-learning/pytorch/Dataset과-DataLoader/001-02-loader.png)

```python
import torch
from torch.utils.data import DataLoader, TensorDataset

x = torch.tensor([[0.2, 0.8], [0.5, 0.5], [0.7, 0.3]])
y = torch.tensor([[0.1], [1.0], [1.6]])
samples = TensorDataset(x, y)
loader = DataLoader(samples, batch_size=2, shuffle=True)
```

한 에폭에 두 시료와 한 시료로 구성된 두 배치가 나옵니다.
순서를 섞어도 입력과 정답은 같은 인덱스를 사용합니다.
순열 검정에서는 이 대응을 의도적으로 바꿉니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/pytorch/Dataset과-DataLoader/002-02-loader.excalidraw)
