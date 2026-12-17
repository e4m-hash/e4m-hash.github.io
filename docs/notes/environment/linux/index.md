# Linux 서버 사용 안내서

Windows PC에서 연구실 Linux 서버를 처음 사용하는 사람을 위한 안내서입니다. SSH로 접속하고, 서버에서 파일을 다룬 뒤, Windows PC와 서버 사이에서 파일을 주고받습니다.

## 시작하기 전에

- 연구실에 SSH 접속 주소, 포트, 내 서버 계정 이름, VPN 필요 여부를 확인합니다.
- 공개키 등록 방법과 첫 접속 때 확인할 서버 호스트 키 지문을 받습니다.
- 연구 데이터에 사용할 공유 저장소 경로와 계정별 저장 용량 제한을 확인합니다.

## Windows PC에서 Ubuntu 준비하기

WSL(Windows Subsystem for Linux)은 Windows에서 Linux 터미널을 사용할 수 있게 해 줍니다. 이 안내서에서는 WSL의 Ubuntu에서 SSH와 rsync를 실행합니다.

이미 WSL을 사용한다면 **PowerShell**에서 `wsl --list --verbose`를 실행해 Ubuntu가 설치되어 있는지 확인합니다. Ubuntu가 없다면 **관리자 권한 PowerShell**에서 설치합니다. Windows에서 다시 시작하라는 메시지가 나오면 재시작합니다. 관리되는 PC에서 설치 권한이 필요하면 PC 관리자에게 문의합니다. [Microsoft WSL 설치 안내](https://learn.microsoft.com/ko-kr/windows/wsl/install)

```powershell
wsl --install -d Ubuntu
```

설치 후 Windows 시작 메뉴에서 **Ubuntu**를 엽니다. 처음 실행할 때 만드는 Ubuntu 사용자와 암호는 이 PC의 WSL 환경에서 사용합니다. SSH에 사용할 서버 계정은 연구실에서 받은 계정입니다.

**WSL(Ubuntu)**에서 아래 명령으로 필요한 도구가 있는지 확인합니다. 설치된 명령은 실행 파일 경로가 표시됩니다.

```bash
command -v ssh
command -v ssh-keygen
command -v rsync
command -v nano
```

빠진 명령이 있으면 **WSL(Ubuntu)**에서 설치합니다. `sudo`가 암호를 물으면 Ubuntu 사용자 암호를 입력합니다. [Ubuntu 패키지 설치 안내](https://ubuntu.com/server/docs/how-to/software/package-management/)

```bash
sudo apt update
sudo apt install openssh-client rsync nano
```

## 명령을 실행하는 위치

| 표시 | 어디에서 실행하는지 |
| --- | --- |
| **PowerShell** | Windows에서 WSL 설치 상태를 확인하고 Ubuntu를 설치할 때 |
| **WSL(Ubuntu)** | PC의 Ubuntu 터미널에서 SSH 키를 만들거나 접속·전송할 때 |
| **서버** | Ubuntu 터미널에서 SSH 접속에 성공한 뒤 서버 파일을 다룰 때 |

같은 터미널 창에서도 `ssh BDSL`로 접속하면 실행 위치가 서버로 바뀌고, 서버에서 `exit`를 입력하면 WSL로 돌아옵니다. `~`는 현재 실행 위치에 따라 WSL 사용자 홈 또는 서버 계정 홈을 가리킵니다.

## 첫 실습

1. [서버에 접속하기](ssh.md)에서 WSL에 SSH 키를 만들고 `ssh BDSL`로 접속합니다.
2. [Linux 디렉터리 구조](filesystem.md)에서 홈 디렉터리와 현재 디렉터리를 확인합니다.
3. [파일과 폴더 다루기](files.md)에서 서버에 `~/linux-practice`를 만들고 예제 파일을 복사하고 이름을 바꿉니다.
4. [Windows PC와 서버 간 전송](transfer.md)에서 WSL로 돌아와 예제 파일을 올리고, 결과를 내려받아 Windows 파일 탐색기에서 엽니다.
