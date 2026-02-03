#!/bin/bash

cd "$(dirname "$0")"

# 환경 변수 로드 (.env 파일이 있으면)
if [ -f .env ]; then
    export $(grep -v '^#' .env | xargs)
fi

# 봇 실행
python3 bot.py
