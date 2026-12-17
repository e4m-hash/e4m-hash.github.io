# Bootstrap과 신뢰구간

외부 참여자가 A, B, C, D라면 같은 수만큼 복원 추출한 한 표본은 A, A, D, B일 수 있습니다.
각 참여자의 실측값과 두 모델의 예측을 함께 가져오면 비교의 짝이 유지됩니다.

![복원 추출에서 A가 두 번 포함되고 C는 빠지는 예](../../../attachments/notes/statistics/evaluation/Bootstrap과-신뢰구간/001-06-bootstrap.png)

## 모델 차이의 불확실성

각 복원 표본에서 대사체별 ρ를 다시 계산한 뒤 같은 패널의 평균 차이를 구합니다.
반복한 평균 차이의 2.5백분위수와 97.5백분위수가 백분위 방식의 95% 신뢰구간입니다.
고정된 모델에서 참여자만 다시 뽑으면 시험 표본의 변동을 평가합니다.

두 모델의 시료가 일대일로 대응되고 시료별 예측이 있어야 이 방법을 적용할 수 있습니다.
대사체별 ρ만 담긴 비교표로는 참여자를 다시 뽑을 수 없습니다.

## 참고 자료

- [Excalidraw 원본](../../../attachments/notes/statistics/evaluation/Bootstrap과-신뢰구간/002-06-bootstrap.excalidraw)
