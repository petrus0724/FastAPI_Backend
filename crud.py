# ════════════════════════════════════════════════════════════
#  crud.py — DB에 SQL 명령만 내리는 파일
#  CRUD = Create(만들기) · Read(읽기) · Update(고치기) · Delete(지우기)
#  ★ 이 파일은 '판단'을 하지 않는다. (중복인가? 본인인가? 는 services.py 몫)
#  ★ conn(DB 연결)은 get_db 가 열고 닫는다. 이 파일에서는 절대 닫지 않는다.
#
#  자주 나오는 말
#   · cursor : SQL 문장을 DB 에 보내고 결과를 받는 도구.   with ... as cur : 다 쓰면 자동으로 정리
#   · %s     : 값이 들어갈 자리 표시. 값은 따로 튜플로 넘긴다 → 이용자가 SQL 문장을 조작하는 해킹(SQL 인젝션) 방지
#   · commit : '저장 확정'. INSERT/UPDATE/DELETE 후에 해야 DB에 진짜 반영된다 (SELECT 는 불필요)
# ════════════════════════════════════════════════════════════

def create_user(conn, name: str, phone: str, hashed_pw: str) -> int:
    # 새 회원 1명을 user 표에 추가하고, 새로 매겨진 회원 번호를 돌려준다.
    # 예) create_user(conn, "홍길동", "010-1234-5678", "$2b$12$Xk...")  →  3  (3번째 회원)
    with conn.cursor() as cur:
        cur.execute("INSERT INTO user (name, phone, password) VALUES (%s, %s, %s)",
                    (name, phone, hashed_pw))     # id·created_at 은 적지 않아도 DB가 자동으로 채운다
        new_id = cur.lastrowid                    # lastrowid = 방금 INSERT 로 생긴 줄의 id (AUTO_INCREMENT 번호)
    conn.commit()                                 # 저장 확정. (같은 번호가 이미 있으면 execute 에서 IntegrityError 가 발생해 여기까지 오지 않는다)
    return new_id


def get_users(conn) -> list:
    # 전체 회원 목록. -> list : '리스트를 돌려준다'는 표시
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, phone, created_at FROM user ORDER BY id DESC")   # ORDER BY id DESC = 번호 큰 순(최근 가입자가 위)
        return cur.fetchall()     # fetchall = 결과를 전부 가져오기 → [{"id":3,...}, {"id":2,...}]
                                  # ★ SELECT 목록에 password 가 없다 → 목록에는 비밀번호 칸 자체를 가져오지 않는다


def get_user(conn, user_id: int):
    # 회원 1명 조회. 예) get_user(conn, 3) → {"id":3,"name":"홍길동",...}   없으면 None
    with conn.cursor() as cur:
        cur.execute("SELECT id, name, phone, created_at FROM user WHERE id = %s", (user_id,))   # WHERE id = 3 : 조건에 맞는 줄만
        return cur.fetchone()     # fetchone = 한 줄만 가져오기 (조건에 맞는 줄이 없으면 None)
                                  # (user_id,) 의 쉼표 : 값이 1개여도 '튜플'이라는 표시


def get_password_hash(conn, user_id: int):
    # 본인 확인용으로 '저장된 암호문'만 꺼낸다. 이 값은 서버 안에서만 쓰이고 밖으로 나가지 않는다.
    with conn.cursor() as cur:
        cur.execute("SELECT password FROM user WHERE id = %s", (user_id,))
        row = cur.fetchone()
    return row["password"] if row else None   # row 가 있으면 그 안의 password 값, 회원이 없으면 None  (한 줄짜리 if-else)


def update_password(conn, user_id: int, hashed_pw: str) -> None:
    # 비밀번호 교체. 받는 값은 이미 암호화된 새 비밀번호(hashed_pw).  -> None : 돌려주는 값 없음
    with conn.cursor() as cur:
        cur.execute("UPDATE user SET password = %s WHERE id = %s", (hashed_pw, user_id))   # WHERE 를 빼먹으면 '모든 회원'의 비번이 바뀐다! 꼭 필요
    conn.commit()


def delete_user(conn, user_id: int) -> None:
    # 회원 삭제. 되돌릴 수 없다 → services 가 본인 확인을 마친 뒤에만 부른다.
    with conn.cursor() as cur:
        cur.execute("DELETE FROM user WHERE id = %s", (user_id,))   # 마찬가지로 WHERE 필수
    conn.commit()
