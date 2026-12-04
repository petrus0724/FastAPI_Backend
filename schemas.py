# pages.py가 UserCreate를 만드는 순간 이름, 번호, 비밀번호 규칙을 검사
# 규칙에 맞지 않으면 400 안내
# 이런 형태의 데이터만 받겠다 / 이런 형태로 돌려주겠다를 정한 규칙

from datetime import datetime
from pydantic import BaseModel, Field

PHONE_PATTERN = r"^010-\d{4}-\d{4}$"


class UserCreate(BaseModel): # 회원가입때 받는 데이터(이용자가 보내야하는 3개 항목) / 규칙에 맞지 않으면 불가
    name : str = Field(..., min_length = 1, max_length = 50)
    phone : str = Field(..., pattern = PHONE_PATTERN) # PHONE_PATTERN 규칙에 맞아야 통과
    password : str = Field(..., min_length= 8, max_length = 20) # 8~20자, 저장 전에 services가 암호화

class UserOut(BaseModel): 
    # 회원정보를 돌려줄때 / 서버가 이용자에게 응답할때 사용
    # (보안 장치) password 항목이 없음 -> DB에서 비밀번호를 꺼내도 밖으로 나가지 않음
    id : int
    name : str
    phone : str
    created_at : datetime # 가입 시간

class PasswordUpdate(BaseModel): # 비밀번호 변경때 받는 데이터
    current_password : str # 현재 비밀번호, 본인 확인용이라 규칙 없음
    new_password : str = Field(..., min_length, max_length=20) # 새 비밀번호 -> 새로 정하는 것으로 8~20자 규칙

class UserDelete(BaseModel): # 탈퇴할때 받는 데이터
    password : str     # 본인 확인용

class MessageOut(BaseModel): # 비밀번호 변경 안내 문구를 돌려줄 때 형태
    message: str 
