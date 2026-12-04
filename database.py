# 하는 일: MySQL(DB 프로그램)과 연결하는 것과 관련된 코드를 모아 둔 파일
#   1) get_connection() : MySQL에 연결을 만든다
#   2) get_db()         : 요청 하나를 처리하는 동안 쓸 연결을 준비하고, 끝나면 닫는다
#   3) init_db()        : 서버를 켤 때 DB와 user 표(테이블)를 만든다

import pymysql
from app import config

def get_connection(with_db: bool = True):
# MySQL에 연결을 만들어 돌려주는 함수. 접속 정보는 config.py에서 가져온다.
# with_db: True면 특정 DB(fastapi_db)를 선택한 상태로 접속, False면 DB를 선택하지 않고 접속
# 값을 안 넘기면 True로 동작

    return pymysql.connect(
        host = config.DB_HOST, port = config.DB_PORT, user = config.DB_USER,
        password = config.DB_PASSWORD, database = config.DB_NAME if with_db else None,
        # with_db가 True면 DB 이름("fastapi_db"), False면 None(선택 안 함)
        # DB가 아직 없을 때는 이름을 지정해서 접속하면 오류 발생, 그때는 False로 접속

        charset = "utf8mb4", # 한글, 이모지가 깨지지 않는 문자 인코딩
        cursorclass = pymysql.cursors.DictCursor,)
        # 조회 결과를 {"name": "이름"} 처럼 딕셔너리로 반환

def get_db():
    # 요청 하나가 처리되는 동안 사용할 DB 연결을 준비하는 함수.
    # 직접 호출하지 않는다. 라우터 함수의 매개변수에 conn=Depends(get_db)라고 쓰면
    # FastAPI가 요청이 올 때마다 이 함수를 실행하고, 만들어진 연결을 conn에 넣어 준다.
    conn = get_connection() #DB 연결을 하나 만든다
    try:
        yield conn # 연결을 라우터 함수에 넘겨주고, 라우터 함수가 일을 끝낼때까지 여기서 대기
    finally:  # 라우터 함수가 끝나면 성공이든 오류든 실행, 연결을 닫는다
        conn.close()

CREATE_USER_TABLE = """
CREATE TABLE IF NOT EXISTS user ( -- 'user' 표가 없을 때만 만든다 (이미 있으면 그냥 넘어감)
id INT AUTO_INCREMENT PRIMARY KEY, -- 회원 번호: 새 회원마다 1,2,3... 자동으로 매겨짐. PRIMARY KEY =
사람을 구분하는 고유 번호
name VARCHAR(50) NOT NULL, -- 이름: 글자 최대 50자, NOT NULL = 비워 둘 수 없음
phone VARCHAR(13) NOT NULL UNIQUE, -- 휴대폰: UNIQUE = 같은 번호가 2번 들어갈 수 없음 (중복 가입 방지)
password VARCHAR(255) NOT NULL, -- 암호화된 비밀번호 (원문이 아님! 암호문이 길어서 255자 칸)
created_at DATETIME DEFAULT CURRENT_TIMESTAMP, -- 가입한 시각: 안 적어도 DB가 지
금 시각을 자동 기록
updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP -- 수정 시각: 줄이 고쳐질 때마다 자
동 갱신
)
"""

def init_db(): # 서버가 켜지면 main.py가 1번 호출 / DB와 표가 없으면 만든다
    with get_connection(with_db=False) as conn: # with 블록이 끝나면 conn이 자동으로 정리(닫힘)
        with conn.cursor() as cur:    # cursor -> SQL 문장을 DB에 보내고 결과를 받는 도구
            cur.execute(f"CREATE DATABASE IF NOT EXISTS {config.DB_NAME}"
                        "DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
            # DB 이름은 %s 자리표시로 넣을 수 없어서 이 방식 사용(DB 이름이 config.py에서 오고 사용자 입력이 아니므로 안전)
            # utf8mb4 = 한글을 저장할 수 있는 문자 방식
        conn.commit() # commit -> 변경 내용을 DB에 확정 저장

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(CREATE_USER_TABLE) # 위에서 정의한 SQL로 user 표 생성
        conn.commit()
