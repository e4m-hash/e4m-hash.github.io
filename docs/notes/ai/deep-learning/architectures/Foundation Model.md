---
type: ml-note
area: deep-learning
tags:
  - ml-engineering
  - study
---

# Foundation Model

대규모 자료에서 여러 과제에 활용할 수 있는 표현을 사전학습한 모델입니다.
DNA 서열을 토큰으로 나누고 문맥을 반영한 벡터로 변환하는 인코더가 한 예입니다.

![서열 조각별 벡터를 한 시료의 벡터로 요약합니다.](../../../../attachments/notes/ai/deep-learning/architectures/Foundation-Model/001-05-embedding.png)

## 리드에서 시료까지

한 시료에 리드 1,000개가 있고 각 리드를 길이 768의 벡터로 나타내면 1,000 × 768 행렬이 됩니다.
리드 방향으로 평균하면 시료당 768개 값이 남습니다.
대사체 예측의 정답은 시료 단위이므로 이 경우 학습 쌍은 한 개입니다.
평균을 쓰면 드문 리드의 영향이 작아질 수 있습니다.

## 참고 자료

- [Excalidraw 원본](../../../../attachments/notes/ai/deep-learning/architectures/Foundation-Model/002-05-embedding.excalidraw)
