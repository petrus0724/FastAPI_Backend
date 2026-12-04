# 검사 통과 후 services.signup() 호출
# 중복 가입, 회원 존재 여부, 본인 확인 등의 역할
# security(암호), crud(DB), schemas(데이터규칙) 사용
# pages.py(화면용), api_user.py(API용)이 이 파일 사용


import pymysql
from fastapi import HTTPException
from app import crud
from app.shcemas import UserCreate
from app.security import hass_password, verify_password # 암호화 담당

def signup(conn, data:UserCreate) -> int:
# 회원가입 처리 / data -> 형식 검사를 통과한 신청서, 성공하면 새 회원 번호 돌려줌
    try:
        return crud.create_user(conn, data.name, data.phone, hass_password(data.password))
    # hash_password(data.password) -> 비밀번호 원문을 암호문으로 변경
    # crud.create_user(...) -> 이름, 번호, 암호문을 DB에 저장 (원문은 저장 X)
    except pymysql.err.IntegrityError # DB가 UNIQUE 규칙 위반으로 거절 시 발생하는 에러
        conn.rollback() # 하던 저장 작업을 되돌린다
        raise HTTPException(status_code = 409, detail = "이미 가입된 휴대폰 번호입니다")
        # 409 = Conflict(충돌). 라우터가 이 메시지를 이용자에게 보여줌

def get_user_or_404(conn, user_id: int) -> dict: # 회원 1명을 불러옴, 없으면 404 에러() / 딕셔너리로 돌려줌
    user = crud.get_user(conn, user_id)
    if user is None: # 그런 번호의 회원이 없다면
        raise HTTPException(status_code = 404, detail = "회원을 찾을 수 없습니다")
    return user

def check_password(conn, user_id: int, password:str) -> None:
    # 본인 확인 전용 함수 / 통과하면 None, 실패하면 에러 발생
    # 비밀번호 변경 or 탈퇴 두 곳에서 똑같이 사용
    hashed = crud.get_password_hash(conn, user_id) # DB에 저장된 암호문 꺼냄(없으면 None)
    if hashed is None:
        raise HTTPException(status_code = 404, detail = "회원을 찾을 수 없습니다")
    if not verify_password(password, hashed): #입력한 비밀번호와 암호문 비교 -> 다를 경우
        raise HTTPException(status_code = 401, detail = "비밀번호가 일치하지 않습니다")

def change_password(conn, user_id : int, current_pw: str, new_pw : str) -> None:
    check_password(conn, user_id, current_pw) # 현재 비밀번호로 본인 확인
    crud.update_password(conn, user_id, hash_password(new_pw)) # 새 비밀번호를 암호화해서 저장

def withdraw(conn, user_id : int, password: str) -> None:
    check_password(conn, user_id, password) : # 본인 확인
    crud.delete_user(conn, user_id) # 통과했을때만 회원 삭제



