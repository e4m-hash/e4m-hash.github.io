# 파일과 폴더 다루기

## 연습 폴더 준비하기

**서버**에서 실행합니다. `cd`가 성공하면 `pwd` 출력의 끝이 `/linux-practice`인지 확인한 뒤 다음 블록으로 넘어갑니다. [경로 표기 확인하기](filesystem.md)

```bash
mkdir -p ~/linux-practice
cd ~/linux-practice
pwd
ls -la
```

첫 실습은 비어 있는 연습 폴더에서 시작합니다. 이 폴더를 이미 사용 중이라면 기존 작업과 겹치지 않는 새 실습 폴더를 정하고, 이후 예제 경로도 함께 바꿉니다.

**서버**의 연습 폴더에서 예제 파일과 결과 폴더를 만듭니다. `less`로 내용을 보고 `q`를 눌러 나옵니다.

```bash
mkdir -p data results
printf 'sample data\n' > data/sample.txt
ls -l data
less data/sample.txt
```

## 복사와 이동

`cp 원본 대상`은 원본을 남겨 두고 복사합니다. `mv 원본 대상`은 원본을 다른 위치로 옮기거나 이름을 바꿉니다. **서버**에서 예제 파일을 `results`에 복사한 뒤 복사본의 이름을 바꿉니다.

```bash
cp -i data/sample.txt results/
mv -i results/sample.txt results/sample-final.txt
ls -l data results
```

결과를 보면 `data/sample.txt`는 그대로 있고, `results`에는 `sample-final.txt`가 있습니다. 대상이 이미 존재하는 디렉터리면 그 안에 원본 이름으로 복사하거나 이동합니다. 같은 이름의 대상 파일이 있으면 덮어쓸 수 있으므로, 예제에서는 확인 질문을 띄우는 `-i`를 사용합니다.

폴더 전체를 복사하려면 **서버**에서 `-R`을 붙입니다. 아래 예제는 `data-copy`라는 경로가 아직 없을 때 실행합니다.

```bash
cp -Ri data data-copy
ls -l data-copy
```

`ls -l`의 첫 열에는 권한이, 뒤쪽에는 소유자와 그룹이 표시됩니다. `r`, `w`, `x`는 읽기, 쓰기, 실행 권한을 뜻하며, 디렉터리의 `x`는 그 안의 경로에 접근할 수 있는 권한입니다. `ls -ld results`로 결과 폴더 자체의 권한을 확인할 수 있습니다.

[Windows PC와 서버 간 전송](transfer.md)에서 `results/sample-final.txt`를 내려받습니다.
