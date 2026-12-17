# 대사체 식별과 Harmonization

서로 다른 연구에서 같은 대사체를 비교하려면 이름과 화학적 의미, 측정값이 표현하는 양을 구분합니다.

![연구 간 일대일 대응과 이성질체 합산 측정의 차이](../../../attachments/domain/bioinformatics/omics/대사체-식별과-Harmonization/001-08-matching.png)

| 사례 | 판단에 필요한 정보 |
|---|---|
| 이름은 다르고 식별자가 같습니다. | 동의어와 식별자의 화학종 범위 |
| 같은 이름으로 여러 피크가 있습니다. | 이온 형태, 분리 조건, 중복 주석 |
| 한 연구가 이성질체를 합산했습니다. | 다른 연구에서 분리 측정한 항목과의 관계 |
| 같은 물질을 다른 단위로 측정했습니다. | 단위, 로그 변환, 정규화 이력 |

이름을 통일하면 대응 후보를 찾기 쉽습니다.
농도와 상대 신호의 차이나 이성질체 분리 여부는 별도로 해석합니다.
현재 GitHub와 HuMMANet 비교의 공통 대사체는 이름이 일대일로 연결된 항목입니다.

## 참고 자료

- [Excalidraw 원본](../../../attachments/domain/bioinformatics/omics/대사체-식별과-Harmonization/002-08-matching.excalidraw)
