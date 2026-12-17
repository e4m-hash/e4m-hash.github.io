# 서버에 접속하기

## 1. WSL에서 SSH 키 만들기

[Windows PC에서 Ubuntu 준비하기](index.md)를 마친 뒤 **WSL(Ubuntu)**에서 실행합니다. 이 문서의 SSH 키와 설정 파일은 WSL의 홈 디렉터리 아래 `~/.ssh`에 둡니다. 이후 접속과 전송에도 같은 Ubuntu 터미널을 사용합니다.

```bash
mkdir -p ~/.ssh
chmod 700 ~/.ssh
ls -la ~/.ssh
```

같은 이름의 개인키나 공개키가 있으면 다음 명령의 `-f`에 새 파일명을 지정합니다.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_research
```

덮어쓸지 묻는 메시지가 나오면 `n`을 입력합니다. 키를 만들 때는 개인키를 보호할 암호(passphrase)를 설정합니다. 이 암호는 서버 계정의 비밀번호와 별개입니다.

| 파일 | 용도 |
| --- | --- |
| `~/.ssh/id_ed25519_research` | 개인키. WSL의 홈 디렉터리에 보관합니다. |
| `~/.ssh/id_ed25519_research.pub` | 공개키. 연구실에 등록할 파일입니다. |

연구실에서 RSA 키 사용을 지정했다면 키 생성 명령을 `ssh-keygen -t rsa -b 3072 -f ~/.ssh/id_rsa_research`로 바꿉니다. 기존 키를 사용하라는 안내를 받았다면 제공된 경로를 사용합니다. 아래의 `IdentityFile`과 공개키 등록 예제에도 같은 파일명을 적용합니다. [OpenSSH ssh-keygen 매뉴얼](https://man.openbsd.org/ssh-keygen)

## 2. 접속 설정 저장하기

**WSL(Ubuntu)**에서 `nano ~/.ssh/config`를 실행합니다. 파일이 없으면 아래 내용을 새로 넣습니다. 기존 설정이 있으면 같은 `Host BDSL` 블록을 편집하거나, 해당 블록을 추가합니다. 공통 설정인 `Host *`가 있으면 `Host BDSL`을 그보다 앞에 둡니다.

```sshconfig
Host BDSL
  HostName research.example.org
  Port 2222
  User lab-user
  IdentityFile ~/.ssh/id_ed25519_research
  IdentitiesOnly no
  AddKeysToAgent yes
  ServerAliveInterval 30
  ServerAliveCountMax 3
```

| 항목 | 설정할 값 |
| --- | --- |
| `Host` | 접속할 때 쓸 별칭. 이 안내서에서는 `BDSL`을 사용합니다. |
| `HostName`, `Port`, `User` | 연구실에서 받은 접속 주소, SSH 포트, 내 계정 이름으로 바꿉니다. |
| `IdentityFile` | WSL에 있는 개인키의 경로를 넣습니다. |
| `IdentitiesOnly no` | SSH 에이전트에 있는 다른 키도 인증에 사용할 수 있습니다. |
| `AddKeysToAgent yes` | SSH 에이전트가 실행 중이면 파일에서 읽은 키를 에이전트에 추가합니다. |
| `ServerAliveInterval 30`, `ServerAliveCountMax 3` | 서버에서 데이터를 받지 못하면 30초 간격으로 응답을 요청하고, 응답 없이 한도에 이르면 접속을 종료합니다. |

`nano`에서 Ctrl+O를 누르고 Enter로 저장한 뒤 Ctrl+X로 나옵니다. **WSL(Ubuntu)**에서 아래 명령을 실행합니다. 다른 개인키를 사용한다면 두 번째 줄의 경로도 바꿉니다.

```bash
chmod 600 ~/.ssh/config
chmod 600 ~/.ssh/id_ed25519_research
ssh -G BDSL
```

`ssh -G` 출력에서 `hostname`, `port`, `user`, `identityfile`을 확인합니다. [OpenSSH ssh_config 매뉴얼](https://man.openbsd.org/ssh_config)

## 3. 공개키 등록하기

연구실에서 안내한 등록 절차에 `id_ed25519_research.pub` 파일을 사용합니다. 내용만 보내야 한다면 **WSL(Ubuntu)**에서 `cat ~/.ssh/id_ed25519_research.pub`로 출력한 공개키 한 줄을 복사합니다.

서버에 이미 로그인할 수 있고 연구실에서 직접 등록을 허용한다면, **WSL(Ubuntu)**에서 `ssh-copy-id -i ~/.ssh/id_ed25519_research.pub BDSL`을 실행할 수 있습니다. 이 명령은 서버 계정의 `~/.ssh/authorized_keys`에 공개키를 등록합니다. 처음 연결할 때 지문을 묻는다면 아래와 같이 확인합니다. [OpenSSH ssh-copy-id 매뉴얼](https://github.com/openssh/openssh-portable/blob/master/contrib/ssh-copy-id.1)

## 4. 접속과 종료

**WSL(Ubuntu)**에서 접속합니다.

```bash
ssh BDSL
```

첫 접속 때 표시되는 서버 호스트 키 지문이 연구실에서 받은 값과 일치하면 연결을 진행합니다. 값이 다르거나 이전에 접속한 서버의 지문이 바뀌었다는 메시지가 나오면 접속을 멈추고 연구실에 확인합니다.

**서버**에서 호스트와 계정을 확인합니다.

```bash
hostname
whoami
pwd
```

접속을 마칠 때는 **서버**에서 `exit`를 실행해 WSL로 돌아옵니다. [OpenSSH ssh 매뉴얼](https://man.openbsd.org/ssh)

다음은 [Linux 디렉터리 구조](filesystem.md)입니다.
