# 교차검증과 OOF prediction

시료 12개를 3개 폴드로 나누면 매번 8개로 학습하고 남은 4개를 예측합니다.

![세 폴드에서 주황색으로 표시한 시험 시료의 예측을 한 줄에 모읍니다.](../../../attachments/notes/statistics/evaluation/교차검증과-OOF-prediction/001-07-oof.png)

| 회차 | 학습 | 예측 |
|---|---|---|
| 1 | B, C | A |
| 2 | A, C | B |
| 3 | A, B | C |

각 시료가 자신을 학습하지 않은 모델에서 받은 예측이 OOF(out-of-fold) 예측입니다.
세 폴드의 예측을 원래 행 순서로 모으면 12개 시료 모두에 예측이 하나씩 있습니다.

## 10-fold를 10회 반복한 경우

PRISM 155개 시료를 10개로 나누면 한 폴드의 시험 시료는 15개 또는 16개입니다.
한 반복에서 155개 OOF 예측으로 대사체별 ρ를 계산합니다.
10번 반복하면 한 시료에 대사체별 예측이 10개 생기고, 최종 보고에는 반복별 ρ의 평균이 쓰입니다.

## 참고 자료

- [Excalidraw 원본](../../../attachments/notes/statistics/evaluation/교차검증과-OOF-prediction/002-07-oof.excalidraw)

[코호트 분할과 평가](../../ai/machine-learning/evaluation/코호트%20분할과%20평가.md)
