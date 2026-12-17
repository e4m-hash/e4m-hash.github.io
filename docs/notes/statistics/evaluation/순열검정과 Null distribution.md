# 순열검정과 Null distribution

원래 시료 쌍이 (A, A), (B, B), (C, C)이면 대사체 행 순서를 바꿔 (A, C), (B, A), (C, B)를 만들 수 있습니다.
각 시료의 대사체 벡터 안에서 열 간 관계는 유지됩니다.

![대사체 행 전체를 옮겨 입력과의 짝을 바꾸는 순열](../../../attachments/notes/statistics/evaluation/순열검정과-Null-distribution/001-05-shuffle.png)

## 순열 점수의 분포

섞인 자료에서 학습과 평가를 반복해 얻는 점수의 분포가 경험적 영분포입니다.
95백분위수가 0.13이면 배경 점수 중 약 95%가 0.13 이하라는 뜻입니다.

MiMeNet은 순열 반복과 대사체의 점수를 모아 하나의 기준을 만들고 실제 반복 평균 ρ와 비교합니다.
이 기준을 넘은 대사체의 비율과 개별 대사체별 다중검정 결과는 별개입니다.
반복 방문이 있는 자료는 같은 사람의 관측을 함께 이동해야 개인 내 관계가 유지됩니다.

## 참고 자료

- [Excalidraw 원본](../../../attachments/notes/statistics/evaluation/순열검정과-Null-distribution/002-05-shuffle.excalidraw)
