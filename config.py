# DB에 접속할때 필요한 정보를 변수로 기재 / 값만 보관
# database.py의 get_connection()이 DB에 접속할 때 사용
# init_db()와 get_db()가 get_connection()을 통해 간접적으로 사용
# 환경변수 : 컴퓨터에 이름 = 값 형태로 저장해 두는 설정

import os

DB_HOST = os.getenv("DB_HOST", "127.0.0.1") 
# 컴퓨터에 DB_HOST라는 환경변수가 설정되어 있으면 그 값을 사용
# 없으면 "127.0.0.1" 사용 / 로컬 호스트
 
DB_PORT = int(os.getenv("DB_PORT", "3306"))
# DB 포트번호 / MySQL 기본: 3306 / 환경변수는 항상 str로 오니 int로 변환

DB_USER = os.getenv("DB_USER","root")
# DB에 로그인할 아이디

DB_PASSWORD = os.getenv("DB_PASSWORD", "password1234")
# DB에 로그인 할때 비밀번호
# 실제 비밀번호는 환경변수로 설정 (코드에 적지 않기)

DB_NAME = os.getenv("DB_NAME", "fastapi_db")
# 사용할 DB 이름, 없으면 init_db가 만듬