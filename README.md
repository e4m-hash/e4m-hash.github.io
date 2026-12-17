# Obsidian 포트폴리오

[![Built with Material for MkDocs](https://img.shields.io/badge/Material_for_MkDocs-526CFE?style=for-the-badge&logo=MaterialForMkDocs&logoColor=white)](https://squidfunk.github.io/mkdocs-material/)

[Obsidian](https://obsidian.md/)으로 쓴 노트를 그대로 발행하는 **개인 포트폴리오** 템플릿입니다.
GitHub에 push하면 GitHub Actions가 자동으로 빌드해 GitHub Pages에 배포합니다.

## 주요 기능
- **포트폴리오 구조** — 홈 · 프로젝트 · 노트 · 도메인 · 논문 · 소개 순으로 탐색합니다.
- **위키링크** — `[[노트 이름]]` 링크가 발행 후에도 동작합니다 (`mkdocs-roamlinks-plugin`).
- **콘텐츠 기능** — LaTeX 수식(MathJax), Mermaid 다이어그램, 형광펜·체크리스트 등 서식, 라이트/다크 모드, 전체 검색.

## Obsidian에서 홈과 노트 관리

홈의 소개와 학습 순서는 `docs/index.md`에서 편집합니다. 대표 프로젝트가 들어갈
위치에 `<!-- featured-projects -->`를 한 번 둡니다. 카드 내용은 공개 프로젝트 노트의
속성에서 가져옵니다. 예를 들어 아래처럼 작성하면 홈에서 해당 노트로 연결됩니다.

```yaml
---
type: project
featured: true
status: completed
description: FunOMIC2 분석을 Nextflow 모듈로 나누고, 실패한 단계부터 다시 실행할 수 있도록 구성했습니다.
stack: [Nextflow DSL2, Docker, Apptainer]
---
```

- 홈에서 제외하려면 `featured`를 끕니다. 공개 범위는 그대로입니다.
- 연구 설계에는 `type: research`, 실행 절차에는 `type: workflow`를 지정합니다.
  노트 목차에 직접 연결하지 않은 공개 문서는 해당 유형의 목록에 자동으로 추가됩니다.
- `tags` 목록과 본문에서 이 문서를 참조한 공개 노트는 페이지 하단에 표시됩니다.
  홈과 폴더 목차는 역링크에서 제외합니다.
- `> [!note] 제목` 아래에 `> 본문`을 이어 쓰면 사이트에서 강조 상자로 표시됩니다.
  링크가 없는 본문 그림은 클릭하거나 키보드로 확대하고 Esc로 닫을 수 있습니다.

## 공개 문서와 비공개 문서

`docs/`의 문서와 첨부파일만 GitHub Pages 공개 대상으로 관리합니다.
`metrank/` 등 다른 폴더는 Nextcloud로 동기화하는 비공개 문서입니다.
Git에는 공개 소스와 발행 도구만 포함합니다. `.git/`은 Nextcloud로 모든 기기에 공유하며,
Git 작업은 한 번에 한 기기에서만 합니다.

Custom Attachment Location은 공개 노트의 첨부파일을
`docs/attachments/<docs 기준 노트 폴더>/<노트 이름>/`에 저장합니다.
비공개 노트의 첨부파일은 `attachments/<Vault 기준 노트 폴더>/<노트 이름>/`에 저장합니다.
플러그인이 처리하지 못한 첨부파일의 기본 위치는 루트 `attachments/`입니다.
Obsidian 설정은 Git에서 제외되므로 Nextcloud의 `.obsidian/` 동기화가 필요합니다.

비공개 노트를 공개할 때는 본문과 첨부파일을 검토한 뒤 `docs/`와 해당 공개
첨부폴더로 함께 옮깁니다. 다른 비공개 노트가 쓰는 첨부파일은 원본을 유지하고
공개용 사본을 만듭니다.

첨부파일 자동 수집과 동일 내용 중복 제거를 켭니다. 여러 노트가 참조하는 첨부파일은
수집 시 건너뜁니다. 중복 제거는 이동 목적지에 내용이 완전히 같은 파일이 있을 때
링크를 그 파일로 모으고 들어오는 파일을 휴지통으로 보냅니다.
공유 첨부파일 구제도 켭니다. 삭제 후 참조 노트가 하나만 남으면 그 노트의
첨부폴더로 자동 이동하고, 여러 개면 대상을 선택합니다. 공개·비공개 영역 사이의
이동도 허용하므로 공개 첨부폴더로 이동한 파일은 발행 전에 내용을 검토합니다.

공개 문서를 비공개로 옮겨도 Git 이력과 이전 배포에서 자동으로 지워지지는 않습니다.

커밋 전 공개 경계 검사는 다음 명령으로 실행합니다. `--staged`는 작업 파일이
아닌 커밋 예정 파일과 내용을 검사합니다. 설치된 pre-commit 훅과 CI도 이 검사를 사용합니다.

```bash
python3 -B scripts/check_public_boundary.py
python3 -B scripts/check_public_boundary.py --staged
python3 -B -m unittest discover -s tests
```

비공개 파일의 Git 추적, 공개 문서의 누락·비공개·모호한 로컬 참조,
공개 소스의 심볼릭 링크는 검사에서 거부합니다. 외부 URL과 코드 예시는 허용합니다.
검사와 Git 제외 규칙은 강제 추가나 훅 생략을 막는 접근통제 수단이 아닙니다.
본문·이미지 자체에 담긴 민감 정보는 공개 전에 직접 검토합니다.

Nextcloud에서는 `site/`, `.cache/`, `.venv/`, `__pycache__/`, 기기별
`workspace*.json`을 제외하고 문서·첨부파일·테마·플러그인 설정과 `.git/`을 동기화합니다.
Nextcloud 제외 규칙은 `.gitignore`와 별개입니다. 기기를 바꿀 때는 현재 기기의 Git 작업과
Nextcloud 업로드를 끝내고, 다음 기기의 문서와 `.git/` 다운로드가 완료된 뒤 작업합니다.
커밋 검사 훅을 사용하려면 각 기기에 `/bin/sh`, `python3`와 훅 실행 권한이 필요합니다.

## 크레딧
[jobindjohn/obsidian-publish-mkdocs](https://github.com/jobindjohn/obsidian-publish-mkdocs) 템플릿 기반.
