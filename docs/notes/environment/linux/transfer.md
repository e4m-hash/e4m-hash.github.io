# Windows PC와 서버 간 전송

`rsync`는 SSH 접속 설정을 사용해 파일과 폴더를 주고받을 수 있습니다. 이 예제는 [WSL의 SSH 설정](ssh.md)에 있는 `BDSL` 별칭과 [파일 실습](files.md)에서 만든 서버의 `~/linux-practice`를 사용합니다. WSL과 서버 양쪽에 `rsync`가 필요합니다.

## 실행 위치와 전송 방향

SSH 세션이 열려 있다면 **서버**에서 `exit`를 실행해 WSL로 돌아옵니다. 이 문서의 전송 명령은 **WSL(Ubuntu)**에서 실행합니다.

명령 마지막 두 경로는 원본과 목적지 순서입니다. `BDSL:linux-practice/`는 서버 계정 홈 아래의 `linux-practice`를 가리킵니다. `~/linux-practice/`는 전송 명령을 실행하는 WSL 계정의 홈 아래에 있습니다.

## Windows PC에서 서버로 올리기

**WSL(Ubuntu)**에서 연습 폴더를 만들고 서버로 보낼 파일을 준비합니다. 아래 블록은 `upload` 폴더가 없거나 비어 있을 때 실행합니다.

```bash
mkdir -p ~/linux-practice/upload
printf 'upload test\n' > ~/linux-practice/upload/from-local.txt
```

**WSL(Ubuntu)**에서 먼저 `--dry-run`으로 전송 대상과 파일 목록을 확인합니다. `-r`은 하위 폴더까지 복사하고, `-t`는 수정 시각을 유지하며, `-v`는 전송 정보를 표시합니다.

```bash
rsync -rtv --dry-run ~/linux-practice/upload/ BDSL:linux-practice/
```

목록이 맞으면 **WSL(Ubuntu)**에서 전송합니다. 대상에 같은 이름의 파일이 있으면 갱신될 수 있습니다.

```bash
rsync -rtv ~/linux-practice/upload/ BDSL:linux-practice/
```

**WSL(Ubuntu)**에서 `ssh BDSL`로 다시 접속한 뒤, **서버**에서 `ls -l ~/linux-practice/from-local.txt`로 도착한 파일을 확인합니다. 다음 전송 예제로 넘어가기 전에 `exit`로 WSL에 돌아옵니다.

## 서버에서 Windows PC로 내려받기

**WSL(Ubuntu)**에서 내려받을 폴더를 준비하고 전송할 파일을 확인합니다.

```bash
mkdir -p ~/linux-practice/download
rsync -rtv --dry-run BDSL:linux-practice/results/ ~/linux-practice/download/
```

처음 실습한다면 미리 보기 결과에 `sample-final.txt`가 표시됩니다. 목록이 맞으면 **WSL(Ubuntu)**에서 전송하고 파일을 확인합니다.

```bash
rsync -rtv BDSL:linux-practice/results/ ~/linux-practice/download/
ls -l ~/linux-practice/download/sample-final.txt
```

목적지인 `download/`가 이미 있을 때 원본 끝의 `/`가 만드는 차이입니다. [rsync 매뉴얼](https://download.samba.org/pub/rsync/rsync.1)

| 원본 | 내려받은 파일의 위치 |
| --- | --- |
| `BDSL:linux-practice/results/` | `download/sample-final.txt` |
| `BDSL:linux-practice/results` | `download/results/sample-final.txt` |

## Windows 파일 탐색기와 경로

**WSL(Ubuntu)**에서 아래 명령을 실행하면 내려받은 폴더가 Windows 파일 탐색기에 열립니다. [Microsoft WSL 파일 시스템 안내](https://learn.microsoft.com/ko-kr/windows/wsl/filesystems)

```bash
cd ~/linux-practice/download && explorer.exe .
```

Windows에 이미 저장된 파일을 올릴 때는 WSL에서 Windows 드라이브 경로를 사용합니다. 예를 들어 `C:\Users\WindowsUser\Downloads\sample.txt`는 WSL에서 `/mnt/c/Users/WindowsUser/Downloads/sample.txt`입니다. `WindowsUser`와 나머지 경로는 Windows 파일 탐색기에서 확인한 실제 경로로 바꿉니다. [Microsoft WSL 파일 시스템 안내](https://learn.microsoft.com/ko-kr/windows/wsl/filesystems)

**WSL(Ubuntu)**에서 Windows 쪽 파일의 업로드를 미리 확인하는 예입니다. 경로에 공백이 있어도 하나의 경로로 전달되도록 따옴표로 감쌉니다. 목록이 맞으면 `--dry-run`을 뺀 명령으로 전송합니다.

```bash
rsync -rtv --dry-run "/mnt/c/Users/WindowsUser/Downloads/sample.txt" BDSL:linux-practice/
```

## 전송이 막힐 때

- `Permission denied (publickey)`가 나오면 **WSL(Ubuntu)**에서 `ssh BDSL`로 접속을 확인하고 [공개키 등록과 SSH 설정](ssh.md)을 확인합니다.
- 파일이나 폴더에서 `Permission denied`가 나오면 해당 경로가 있는 쪽에서 `ls -l`과 `ls -ld`로 원본 읽기 권한과 목적지 쓰기 권한을 확인합니다. 공유 저장소 권한은 연구실에 문의합니다.
- `No space left on device`가 나오면 목적지가 있는 쪽에서 `df -h ~/linux-practice`로 여유 공간을 확인합니다. 계정별 용량 제한은 연구실의 저장소 안내에서 확인합니다.
