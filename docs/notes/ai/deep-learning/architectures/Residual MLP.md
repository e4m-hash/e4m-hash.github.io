---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Residual MLP

잔차 블록은 입력 h를 출력까지 직접 전달하고 학습한 변화량 F(h)를 더합니다.
h가 3이고 F(h)가 0.2이면 출력은 3.2입니다.

![입력 3과 잔차 0.2를 더해 3.2를 만듭니다.](../../../../attachments/notes/ai/deep-learning/architectures/Residual-MLP/001-01-residual.png)

## 깊은 모델의 학습

변화량이 0이면 이전 표현이 그대로 전달됩니다.
역전파에서도 덧셈을 통해 기울기가 직접 전달되는 경로가 있습니다.
두 항을 더하려면 차원이 같아야 하므로 너비가 바뀌는 블록은 입력을 새 차원에 맞게 변환합니다.
같은 깊이의 MLP에서 잔차 연결만 달리하면 연결의 효과를 비교할 수 있습니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/architectures/Residual-MLP/002-01-residual.excalidraw)
