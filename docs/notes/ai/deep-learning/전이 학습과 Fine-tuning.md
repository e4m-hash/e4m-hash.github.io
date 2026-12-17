---
type: ml-note
area: deep-learning
priority: P1
status: planned
updated: 2026-08-06
tags:
  - ml-engineering
  - study
---

# 전이 학습과 Fine-tuning

사전학습 모델은 데이터 크기, latency와 배포 조건에 맞춰 feature extractor 또는 fine-tuning 방식으로 사용합니다.

## 핵심

- 먼저 frozen baseline을 만들고 full tuning 필요성을 확인합니다.
- 학습 데이터와 사전학습 데이터의 domain 차이를 기록합니다.
- parameter-efficient tuning도 base model과 adapter version을 함께 관리합니다.

## Transfer Learning

사전학습한 인코더의 출력을 새 과제의 입력으로 사용합니다.
인코더를 고정하면 새 출력층만 학습하고, 미세조정에서는 인코더의 일부 또는 전체도 바뀝니다.

![출력층만 학습할 때와 인코더까지 함께 조정할 때의 차이](../../../attachments/notes/ai/deep-learning/전이-학습과-Fine-tuning/001-06-transfer.png)

### 학습 비용과 평가

인코더를 고정하면 같은 시료의 임베딩을 여러 설정에서 재사용할 수 있습니다.
미세조정하면 가중치가 바뀔 때마다 표현을 다시 계산합니다.
두 방법을 비교할 때는 같은 참여자 분할과 같은 대사체 패널을 사용합니다.
사전학습에 시험 코호트가 포함되었는지도 결과의 해석에 영향을 줍니다.

## 연습

- [ ] frozen baseline과 일부 layer fine-tuning을 같은 split에서 비교합니다.

## 연결

- [[Transformer와 Attention]]
- [[평가와 신뢰성]]

## 참고 자료

- [Transfer Learning 그림 원본](../../../attachments/notes/ai/deep-learning/전이-학습과-Fine-tuning/002-06-transfer.excalidraw)
