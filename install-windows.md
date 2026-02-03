# Windows 11 설치 가이드

## 1. 필수 프로그램 설치 (5분)

### opencode 설치
PowerShell (관리자 권한)에서:
```powershell
# winget으로 설치 (추천)
winget install opencode

# 또는 scoop으로
scoop install opencode
```

### Python 설치
```powershell
winget install Python.Python.3.12
```

설치 후 PowerShell 재시작

---

## 2. 텔레그램 봇 생성 (2분)

1. 텔레그램에서 [@BotFather](https://t.me/botfather) 열기
2. `/newbot` 입력
3. 봇 이름 입력 (예: My OpenCode)
4. 봇 username 입력 (예: my_opencode_bot)
5. **토큰 복사해두기**

### 내 텔레그램 ID 확인

1. 텔레그램에서 [@userinfobot](https://t.me/userinfobot) 열기
2. `/start` 입력
3. **ID 번호 복사** (예: 123456789)

---

## 3. 봇 파일 설치 (3분)

### 폴더 생성 및 파일 복사
```powershell
mkdir C:\opencode-bot
cd C:\opencode-bot
```

아래 파일들을 `C:\opencode-bot\` 폴더에 복사:
- `bot.py`
- `requirements.txt`
- `start.bat`

### 의존성 설치
```powershell
cd C:\opencode-bot
pip install -r requirements.txt
```

---

## 4. 설정 (1분)

`start.bat` 파일을 메모장으로 열고 수정:

```batch
set TELEGRAM_TOKEN=여기에_봇_토큰_붙여넣기
set ALLOWED_USERS=여기에_내_텔레그램_ID
```

---

## 5. 실행 테스트

`start.bat` 더블클릭

텔레그램에서 봇에게 메시지 보내서 테스트

---

## 6. 자동 시작 설정 (컴퓨터 켜면 자동 실행)

### 방법 1: 시작 프로그램 폴더 (간단)

1. `Win + R` → `shell:startup` 입력 → Enter
2. `start.bat` 파일의 **바로가기**를 이 폴더에 복사

### 방법 2: 작업 스케줄러 (숨김 실행)

1. `Win + R` → `taskschd.msc` → Enter
2. 오른쪽 "작업 만들기" 클릭
3. 일반 탭:
   - 이름: `OpenCode Telegram Bot`
   - "가장 높은 수준의 권한으로 실행" 체크
4. 트리거 탭:
   - 새로 만들기 → "로그온할 때" 선택
5. 동작 탭:
   - 새로 만들기
   - 프로그램: `pythonw.exe`
   - 인수: `C:\opencode-bot\bot.py`
   - 시작 위치: `C:\opencode-bot`
6. 조건 탭:
   - "컴퓨터의 AC 전원이 켜져 있는 경우에만" 체크 해제
7. 확인

### 방법 3: 백그라운드 서비스 (NSSM)

```powershell
# NSSM 설치
scoop install nssm

# 서비스 등록
nssm install OpenCodeBot pythonw.exe "C:\opencode-bot\bot.py"
nssm set OpenCodeBot AppDirectory "C:\opencode-bot"
nssm set OpenCodeBot AppEnvironmentExtra "TELEGRAM_TOKEN=your_token" "ALLOWED_USERS=your_id"

# 서비스 시작
nssm start OpenCodeBot
```

---

## 7. 문제 해결

### opencode를 찾을 수 없음
```powershell
# 경로 확인
where opencode

# start.bat에서 전체 경로 지정
set OPENCODE_PATH=C:\Users\YourName\AppData\Local\Programs\opencode\opencode.exe
```

### Python을 찾을 수 없음
```powershell
# Python 경로 확인
where python

# 환경 변수 PATH에 Python 추가
```

### 봇이 응답 안 함
- 토큰이 올바른지 확인
- ALLOWED_USERS가 내 ID와 일치하는지 확인
- 방화벽이 Python 차단하는지 확인

---

## 완료!

이제 핸드폰 텔레그램에서 봇에게 메시지 보내면 데스크탑의 opencode가 응답함.

```
나: 안녕
봇: [opencode 응답]

나: /cd C:\Projects\my-app
봇: 작업 디렉토리: C:\Projects\my-app

나: 이 프로젝트 설명해줘
봇: [프로젝트 분석 결과]
```
