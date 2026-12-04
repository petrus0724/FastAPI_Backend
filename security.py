# services.signup이 DB에 저장하기 직전에 hass_password 호출 (비밀번호 변경·탈퇴 때는 verify_password 로 본인 확인)
# 비밀번호 암호화(hass_password) / 입력값이 맞는지 비교(verify_password)
# salt = 암호문을 만들때 섞는 무작위 값
# hash = 원래 값으로 되돌릴 수 없게 만든 암호문

import bcrypt # 비밀번호 암호화 전문 도구

def hash_password(plain:str) -> str:
# plain = 이용자가 입력한 원래 비밀번호
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    # .encode("utf-8") = str -> bytes 변환
    # bcrypt.gensalt() = 매번 새로 만드는 무작위 값
    # bcrypt.hashpw() = salt를 사용해 되돌릴 수 없는 긴 문자열 생성
    # .decode("utf-8") = bytes -> str / DB의 글자칸에 저장용으로

def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
# 입력한 비밀번호(plain)이 DB에 저장된 암호문(hashed)와 일치하는지 확인(True/False)
# --> 암호문을 원문으로 풀지 않음
# 암호문 안의 salt를 이용해 다시 암호화 해보고 결과가 같은지 비교