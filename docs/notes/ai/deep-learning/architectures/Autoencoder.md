---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Autoencoder

인코더는 입력을 짧은 벡터로 압축하고 디코더는 원래 입력을 복원합니다.
species 300개를 32개 값으로 압축한 뒤 300개로 복원하는 구조가 한 예입니다.

![300개 입력을 32개 값으로 압축한 후 300개로 복원합니다.](../../../../attachments/notes/ai/deep-learning/architectures/Autoencoder/001-03-bottleneck.png)

## 일부를 가린 입력

Masked Autoencoder는 관측한 값을 일부 가리고 원래 값을 복원하는 과제를 학습합니다.
가려진 값과 관측된 0을 구분하는 표시가 있으면 두 경우를 서로 다르게 처리할 수 있습니다.
학습한 인코더에 대사체 출력층을 연결하면 복원 과제에서 예측 과제로 전환할 수 있습니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/architectures/Autoencoder/002-03-bottleneck.excalidraw)
