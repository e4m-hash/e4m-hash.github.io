---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# TabM

TabM은 여러 모델이 큰 가중치 행렬을 공유하고 각 구성원은 작은 벡터로 입력과 출력을 조정합니다.
같은 입력을 받아도 구성원마다 다른 예측을 만들 수 있습니다.

![공통 가중치 앞뒤에 구성원별 조정을 적용한 후 예측을 평균합니다.](../../../../attachments/notes/ai/deep-learning/architectures/TabM/001-02-tabm.png)

## 구성원별 학습과 평균

한 대사체의 정답이 2이고 두 구성원의 예측이 1과 3이면 각 제곱오차의 평균은 1입니다.
평균 예측 2의 제곱오차는 0입니다.
구성원별 손실을 평균하면 각 구성원이 스스로 정확하게 예측하도록 학습할 수 있습니다.
시험 시에는 구성원별 예측을 평균합니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/architectures/TabM/002-02-tabm.excalidraw)
