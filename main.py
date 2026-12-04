# main.py -> database.py
# 프로그램의 입구 (서버생성, 창구 생성, 시작할 때 할 일 결정)
# 서버 실행 시 app이 만들어지고 주소 파일 2개 연결
# 서버가 켜지면 init_db() 한번 실행

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import init_db  
# database.py에서 init_db 함수 가져옴, 실제 호출은 lifespan에서 진행
# DB연결 생성, 회원 테이블이 없으면 생성

from app.routers import api_users, pages 
# app/routers/ 폴더의 모듈 2개 가져옴
# api_users -> /api/users...주소 처리, 프로그램용 JSON 데이터 응답
# pages -> /, /users...주소 처리, 이용자가 보는 HTML 화면으로 응답

@asynccontextmanager # 이 함수를 시작/종료 구조로 변환
async def lifespan(app:FastAPI): #FastAPI가 자동으로 app을 넘겨줌
    init_db()  # [시작] 요청 받기 전에 DB, 테이블 준비
    yield  # 서버 동작, yield 아래의 코드는 서버 종료 시 실행

app = FastAPI(title = "회원관리", lifespan = lifespan)
# title -> /docs 페이지에 보이는 이름
# lifespan -> 위에서 만든 함수를 켜질때 실행할 함수로 등록
# 괄호없이 함수 이름만 기재

app.include_router(api_users.router) # JSON 주소 연결
app.include_router(pages.router)     # HTML 화면 주소 연결
