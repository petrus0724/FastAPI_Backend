# ════════════════════════════════════════════════════════════
#  api_users.py — JSON 으로 데이터를 주고받는 API 라우터
#  사람이 보는 화면이 아니라 '데이터(JSON)'를 주고받는 주소들이다. Postman·다른 프로그램이 이용한다.
#  이 파일은 요청을 받아서 → services/crud 에 맡기고 → 결과를 돌려주는 '연결 역할'만 한다.
# ════════════════════════════════════════════════════════════
from typing import List                      # List[UserOut] = "UserOut 모양의 데이터가 여러 개 든 리스트"
from fastapi import APIRouter, Depends       # APIRouter = 주소 묶음 / Depends = "이 재료는 FastAPI 가 알아서 넣어 주세요"

from app import crud, services
from app.database import get_db              # 요청마다 DB 연결을 빌려주는 함수 (database.py)
from app.schemas import MessageOut, PasswordUpdate, UserCreate, UserDelete, UserOut

# prefix="/api/users" : 아래 모든 주소 앞에 자동으로 붙는다.  @router.get("") → GET /api/users
# tags=[...]          : http://127.0.0.1:8000/docs (자동 API 문서)에서 묶어 보여 줄 그룹 이름
router = APIRouter(prefix="/api/users", tags=["회원 API"])


@router.post("", response_model=UserOut, status_code=201, summary="회원가입")
# @router.post(...) 를 '데코레이터'라고 한다 = 아래 함수에 "POST /api/users 로 요청이 오면 이 함수를 실행해"라는 표를 붙이는 것
# response_model=UserOut : 돌려줄 데이터를 이 모양으로 걸러서 보낸다(비밀번호 항목 없음)
# status_code=201        : 성공하면 200 대신 201(Created = 새로 만들어졌음)로 응답
def api_signup(user: UserCreate, conn=Depends(get_db)):
    # user: UserCreate  → 이용자가 보낸 JSON 을 UserCreate 규칙으로 자동 검사. 틀리면 이 함수는 실행되지도 않고 422 에러 응답
    # conn=Depends(get_db) → FastAPI 가 get_db 를 실행해서 얻은 DB 연결을 conn 에 넣어 줌 (함수가 끝나면 자동으로 닫힘)
    new_id = services.signup(conn, user)     # services 에 가입 처리를 맡기고 새 회원 번호를 받는다
    return crud.get_user(conn, new_id)       # 방금 만든 회원 정보를 조회해서 돌려준다 → 자동으로 JSON 으로 변환되어 응답


@router.get("", response_model=List[UserOut], summary="회원 목록")
def api_get_users(conn=Depends(get_db)):          # GET /api/users   (받을 데이터 없음, DB 연결만 필요)
    return crud.get_users(conn)                   # 판단할 규칙이 없는 단순 조회라 services 를 거치지 않고 crud 를 직접 부른다


@router.get("/{user_id}", response_model=UserOut, summary="회원 상세")
def api_get_user(user_id: int, conn=Depends(get_db)):   # 주소의 {user_id} 자리의 값이 매개변수로 들어온다. GET /api/users/3 → user_id = 3 (int 로 자동 변환)
    return services.get_user_or_404(conn, user_id)      # 회원이 없으면 services 가 404 에러를 낸다


@router.put("/{user_id}/password", response_model=MessageOut, summary="비밀번호 수정")
def api_change_password(user_id: int, body: PasswordUpdate, conn=Depends(get_db)):
    # PUT = '수정' 요청.  body: PasswordUpdate → 요청 본문(JSON)의 current_password, new_password 를 자동 검사해 담아 줌
    services.change_password(conn, user_id, body.current_password, body.new_password)   # body.칸이름 으로 값을 꺼낸다
    return {"message": "비밀번호가 변경되었습니다."}   # 딕셔너리를 돌려주면 MessageOut 모양을 거쳐 JSON 으로 응답


@router.delete("/{user_id}", response_model=MessageOut, summary="회원 탈퇴")
def api_withdraw(user_id: int, body: UserDelete, conn=Depends(get_db)):
    # DELETE = '삭제' 요청.  본인 확인용 비밀번호를 body(JSON)에 담아 보낸다
    services.withdraw(conn, user_id, body.password)
    return {"message": "회원 탈퇴가 완료되었습니다."}
