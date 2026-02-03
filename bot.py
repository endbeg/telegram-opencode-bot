#!/usr/bin/env python3
"""
Telegram <-> OpenCode Bridge Bot
텔레그램에서 오마이오픈코드 사용하기
"""

import asyncio
import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)
from telegram.constants import ParseMode, ChatAction

# ============================================================
# 설정
# ============================================================

# 텔레그램 봇 토큰 (BotFather에서 발급)
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN", "YOUR_BOT_TOKEN_HERE")

# 허용된 사용자 ID (보안용 - 본인만 사용)
# 텔레그램에서 @userinfobot 으로 자신의 ID 확인 가능
ALLOWED_USERS = os.getenv("ALLOWED_USERS", "").split(",")
ALLOWED_USERS = [int(uid.strip()) for uid in ALLOWED_USERS if uid.strip()]

# opencode 경로
OPENCODE_PATH = os.getenv("OPENCODE_PATH", "/opt/homebrew/bin/opencode")

# 작업 디렉토리 (opencode가 실행될 위치)
WORK_DIR = os.getenv("WORK_DIR", str(Path.home()))

# 세션 저장 파일
SESSION_FILE = Path(__file__).parent / "sessions.json"

# 로깅 설정
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

# ============================================================
# 세션 관리
# ============================================================

class SessionManager:
    """사용자별 opencode 세션 관리"""
    
    def __init__(self):
        self.sessions: dict[int, str] = {}  # user_id -> session_id
        self.load()
    
    def load(self):
        if SESSION_FILE.exists():
            try:
                with open(SESSION_FILE) as f:
                    data = json.load(f)
                    self.sessions = {int(k): v for k, v in data.items()}
            except Exception as e:
                logger.error(f"Failed to load sessions: {e}")
    
    def save(self):
        try:
            with open(SESSION_FILE, "w") as f:
                json.dump(self.sessions, f)
        except Exception as e:
            logger.error(f"Failed to save sessions: {e}")
    
    def get(self, user_id: int) -> Optional[str]:
        return self.sessions.get(user_id)
    
    def set(self, user_id: int, session_id: str):
        self.sessions[user_id] = session_id
        self.save()
    
    def clear(self, user_id: int):
        if user_id in self.sessions:
            del self.sessions[user_id]
            self.save()

sessions = SessionManager()

# ============================================================
# OpenCode 실행
# ============================================================

async def run_opencode(
    message: str,
    session_id: Optional[str] = None,
    work_dir: Optional[str] = None,
) -> tuple[str, Optional[str]]:
    """
    opencode run 실행하고 결과 반환
    
    Returns:
        (응답 텍스트, 새 세션 ID)
    """
    cmd = [OPENCODE_PATH, "run"]
    
    # 세션 유지
    if session_id:
        cmd.extend(["--session", session_id])
    
    # JSON 출력
    cmd.extend(["--format", "json"])
    
    # 메시지
    cmd.append(message)
    
    logger.info(f"Running: {' '.join(cmd)}")
    
    try:
        process = await asyncio.create_subprocess_exec(
            *cmd,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=work_dir or WORK_DIR,
        )
        
        stdout, stderr = await asyncio.wait_for(
            process.communicate(),
            timeout=300,  # 5분 타임아웃
        )
        
        output = stdout.decode("utf-8", errors="replace")
        error = stderr.decode("utf-8", errors="replace")
        
        if error:
            logger.warning(f"stderr: {error}")
        
        return parse_opencode_output(output)
        
    except asyncio.TimeoutError:
        return "타임아웃: 응답이 너무 오래 걸렸습니다. (5분 초과)", None
    except Exception as e:
        logger.error(f"Error running opencode: {e}")
        return f"오류: {str(e)}", None

def parse_opencode_output(output: str) -> tuple[str, Optional[str]]:
    """
    opencode JSON 출력 파싱
    
    Returns:
        (응답 텍스트, 세션 ID)
    """
    if not output.strip():
        return "응답 없음", None
    
    session_id = None
    response_parts = []
    
    # JSON Lines 파싱
    for line in output.strip().split("\n"):
        if not line.strip():
            continue
        
        try:
            event = json.loads(line)
            event_type = event.get("type")
            
            # 세션 ID 추출
            if event_type == "session.start":
                session_id = event.get("payload", {}).get("session", {}).get("id")
            
            # 텍스트 응답 추출
            elif event_type == "text":
                text = event.get("payload", "")
                if text:
                    response_parts.append(text)
            
            # 어시스턴트 메시지
            elif event_type == "assistant.message":
                content = event.get("payload", {}).get("content", "")
                if content:
                    response_parts.append(content)
            
            # 에러
            elif event_type == "error":
                error_msg = event.get("payload", {}).get("message", "Unknown error")
                response_parts.append(f"Error: {error_msg}")
                
        except json.JSONDecodeError:
            # JSON이 아닌 라인은 일반 텍스트로 처리
            if line.strip():
                response_parts.append(line)
    
    response = "".join(response_parts) if response_parts else output
    return response, session_id

# ============================================================
# 텔레그램 핸들러
# ============================================================

def is_allowed(user_id: int) -> bool:
    """사용자 인증 확인"""
    if not ALLOWED_USERS:
        return True  # 제한 없음
    return user_id in ALLOWED_USERS

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """시작 명령어"""
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("권한이 없습니다.")
        return
    
    await update.message.reply_text(
        "*OpenCode Telegram Bot*\n\n"
        "텔레그램에서 오마이오픈코드를 사용할 수 있습니다.\n\n"
        "*명령어:*\n"
        "/start - 도움말\n"
        "/new - 새 세션 시작\n"
        "/session - 현재 세션 ID 확인\n"
        "/cd <경로> - 작업 디렉토리 변경\n"
        "/pwd - 현재 작업 디렉토리\n\n"
        "메시지를 보내면 opencode가 응답합니다.",
        parse_mode=ParseMode.MARKDOWN,
    )

async def new_session(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """새 세션 시작"""
    if not is_allowed(update.effective_user.id):
        return
    
    user_id = update.effective_user.id
    sessions.clear(user_id)
    await update.message.reply_text("새 세션을 시작합니다.")

async def show_session(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """현재 세션 ID 표시"""
    if not is_allowed(update.effective_user.id):
        return
    
    user_id = update.effective_user.id
    session_id = sessions.get(user_id)
    
    if session_id:
        await update.message.reply_text(f"현재 세션: `{session_id}`", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text("활성 세션이 없습니다. 메시지를 보내면 새 세션이 시작됩니다.")

async def change_dir(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """작업 디렉토리 변경"""
    if not is_allowed(update.effective_user.id):
        return
    
    if not context.args:
        await update.message.reply_text("사용법: /cd <경로>")
        return
    
    new_path = " ".join(context.args)
    new_path = os.path.expanduser(new_path)
    
    if os.path.isdir(new_path):
        context.user_data["work_dir"] = new_path
        await update.message.reply_text(f"작업 디렉토리: `{new_path}`", parse_mode=ParseMode.MARKDOWN)
    else:
        await update.message.reply_text(f"디렉토리가 존재하지 않습니다: {new_path}")

async def show_pwd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """현재 작업 디렉토리 표시"""
    if not is_allowed(update.effective_user.id):
        return
    
    work_dir = context.user_data.get("work_dir", WORK_DIR)
    await update.message.reply_text(f"작업 디렉토리: `{work_dir}`", parse_mode=ParseMode.MARKDOWN)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """일반 메시지 처리"""
    if not is_allowed(update.effective_user.id):
        await update.message.reply_text("권한이 없습니다.")
        return
    
    user_id = update.effective_user.id
    message = update.message.text
    work_dir = context.user_data.get("work_dir", WORK_DIR)
    
    # 타이핑 표시
    await context.bot.send_chat_action(
        chat_id=update.effective_chat.id,
        action=ChatAction.TYPING,
    )
    
    # 기존 세션 가져오기
    session_id = sessions.get(user_id)
    
    # opencode 실행
    response, new_session_id = await run_opencode(
        message=message,
        session_id=session_id,
        work_dir=work_dir,
    )
    
    # 세션 ID 저장
    if new_session_id:
        sessions.set(user_id, new_session_id)
    
    # 응답 전송 (4096자 제한 처리)
    await send_long_message(update, response)

async def send_long_message(update: Update, text: str):
    """긴 메시지 분할 전송"""
    MAX_LENGTH = 4000  # 여유 있게 설정
    
    if len(text) <= MAX_LENGTH:
        await update.message.reply_text(
            text,
            parse_mode=ParseMode.MARKDOWN,
            disable_web_page_preview=True,
        )
        return
    
    # 긴 메시지 분할
    parts = []
    current = ""
    
    for line in text.split("\n"):
        if len(current) + len(line) + 1 > MAX_LENGTH:
            parts.append(current)
            current = line
        else:
            current = current + "\n" + line if current else line
    
    if current:
        parts.append(current)
    
    for i, part in enumerate(parts):
        try:
            await update.message.reply_text(
                part,
                parse_mode=ParseMode.MARKDOWN,
                disable_web_page_preview=True,
            )
        except Exception:
            # 마크다운 파싱 실패시 일반 텍스트로
            await update.message.reply_text(
                part,
                disable_web_page_preview=True,
            )

# ============================================================
# 메인
# ============================================================

def main():
    """봇 시작"""
    if TELEGRAM_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("=" * 60)
        print("텔레그램 봇 토큰을 설정해주세요!")
        print()
        print("1. @BotFather 에서 봇 생성")
        print("2. 토큰 복사")
        print("3. 환경 변수 설정:")
        print()
        print("   export TELEGRAM_TOKEN='your_token_here'")
        print("   export ALLOWED_USERS='your_user_id'")
        print()
        print("또는 이 파일의 TELEGRAM_TOKEN 변수를 직접 수정")
        print("=" * 60)
        return
    
    print("OpenCode Telegram Bot 시작...")
    print(f"작업 디렉토리: {WORK_DIR}")
    print(f"opencode 경로: {OPENCODE_PATH}")
    
    if ALLOWED_USERS:
        print(f"허용된 사용자: {ALLOWED_USERS}")
    else:
        print("경고: 모든 사용자가 접근 가능합니다!")
    
    # 봇 생성
    app = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # 핸들러 등록
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", start))
    app.add_handler(CommandHandler("new", new_session))
    app.add_handler(CommandHandler("session", show_session))
    app.add_handler(CommandHandler("cd", change_dir))
    app.add_handler(CommandHandler("pwd", show_pwd))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # 봇 실행
    app.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
