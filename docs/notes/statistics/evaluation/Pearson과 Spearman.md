# Pearson과 Spearman

Pearson $r$은 두 값의 선형 관계를 나타냅니다.
Spearman $\rho$는 두 값을 각각 순위로 바꾼 뒤 Pearson 상관을 계산합니다.
같은 값이 여러 번 나오면 해당 순위의 평균을 부여합니다.

![원래 값의 간격은 달라도 두 순위는 일치합니다.](../../../attachments/notes/statistics/evaluation/Pearson과-Spearman/001-03-rank.png)

| 시료 | 실측값 | 예측값 | 실측 순위 | 예측 순위 |
|---|---:|---:|---:|---:|
| A | 10 | 1 | 1 | 1 |
| B | 20 | 2 | 2 | 2 |
| C | 30 | 100 | 3 | 3 |

순서가 같아 $\rho=1$이지만 마지막 예측이 크게 벌어져 $r\approx0.87$입니다.

## MiMeNet에서 상관계수의 관측 단위

| 계산 | 한 쌍의 값 | 쌍을 모으는 단위 |
|---|---|---|
| 설정 탐색 | 실측값과 예측값 | 검증 시료 |
| 외부 성능 ρ | 한 대사체의 실측값과 예측값 | 외부 시료 |
| 두 모델의 성능 상관 r | GitHub ρ와 HuMMANet ρ | 공통 대사체 |

모든 대사체에서 두 번째 모델의 ρ가 첫 번째보다 정확히 0.1 높아도 두 점수의 Pearson r은 1이 될 수 있습니다.
점수가 얼마나 가까운지는 차이도 함께 봅니다.

## 참고 자료

- [Excalidraw 원본](../../../attachments/notes/statistics/evaluation/Pearson과-Spearman/002-03-rank.excalidraw)
