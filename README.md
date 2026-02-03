# Telegram OpenCode Bot

텔레그램에서 오마이오픈코드 사용하기

## 설치 (3분)

### 1. 텔레그램 봇 생성

1. 텔레그램에서 [@BotFather](https://t.me/botfather) 열기
2. `/newbot` 입력
3. 봇 이름 입력 (예: My OpenCode)
4. 봇 username 입력 (예: my_opencode_bot)
5. **토큰 복사** (나중에 사용)

### 2. 내 텔레그램 ID 확인

1. 텔레그램에서 [@userinfobot](https://t.me/userinfobot) 열기
2. `/start` 입력
3. **ID 번호 복사** (예: 123456789)

### 3. 의존성 설치

```bash
cd ~/telegram-opencode-bot
pip3 install -r requirements.txt
```

### 4. 환경 변수 설정

```bash
cd ~/telegram-opencode-bot
cp .env.example .env
```

`.env` 파일 수정:
```
TELEGRAM_TOKEN=여기에_봇_토큰_붙여넣기
ALLOWED_USERS=여기에_내_텔레그램_ID
```

### 5. 실행

```bash
./start.sh
```

## 자동 시작 (macOS)

데스크탑 켤 때 자동 실행:

```bash
# plist 파일에서 토큰과 ID 수정
nano ~/telegram-opencode-bot/com.opencode.telegram-bot.plist

# LaunchAgent 등록
cp ~/telegram-opencode-bot/com.opencode.telegram-bot.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.opencode.telegram-bot.plist

# 상태 확인
launchctl list | grep opencode
```

## 사용법

텔레그램에서 봇에게 메시지 보내면 opencode가 응답

### 명령어

| 명령어 | 설명 |
|--------|------|
| `/start` | 도움말 |
| `/new` | 새 세션 시작 |
| `/session` | 현재 세션 ID 확인 |
| `/cd <경로>` | 작업 디렉토리 변경 |
| `/pwd` | 현재 작업 디렉토리 |

### 예시

```
나: /cd ~/projects/my-app
봇: 작업 디렉토리: /Users/j/projects/my-app

나: 이 프로젝트 구조 설명해줘
봇: [opencode 응답]

나: package.json에 lodash 추가해줘
봇: [opencode가 파일 수정]
```

## 문제 해결

### 봇이 응답하지 않음

```bash
# 로그 확인
tail -f ~/telegram-opencode-bot/logs/stderr.log
```

### opencode 경로 오류

```bash
# opencode 경로 확인
which opencode

# .env에 경로 설정
OPENCODE_PATH=/your/path/to/opencode
```

### 자동 시작 중지

```bash
launchctl unload ~/Library/LaunchAgents/com.opencode.telegram-bot.plist
```

## 구조

```
~/telegram-opencode-bot/
├── bot.py              # 메인 봇 코드
├── start.sh            # 시작 스크립트
├── .env                # 환경 변수 (토큰, ID)
├── .env.example        # 환경 변수 예시
├── requirements.txt    # Python 의존성
├── sessions.json       # 세션 저장 (자동 생성)
├── com.opencode.telegram-bot.plist  # macOS 자동시작
└── logs/               # 로그 디렉토리
```
