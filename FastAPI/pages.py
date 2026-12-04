# POST / signup 요청이 서버에 도착하면, get_db가 빌려준 연결(conn)을 받고 시작
# 입력 검사 -> services 호출 -> 결과에 따라 화면 이동/에러 표시
# 가입은 page_sign_up_form, page_signup

from fastapi import APIRouter, Depends, Form, HTTPExeption, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from pydantic import ValiddationError
from app import crud, services
from app.database import get_db
from app.schemas import PasswordUpdate, UserCreate

router = APIRouter
templates = Jinja2Templates(directory="templates")

MESSAGES = {
    "signup": "회원가입이 완료되었습니다.",
    "deleted": "회원 탈퇴가 완료되었습니다.",
    "password": "비밀번호가 변경되었습니다.",
}

FIELD_ERRORS = {
    "name": "이름은 1~50자로 입력하세요.",
    "phone": "휴대폰 번호는 010-1234-5678 형식으로 입력하세요.",
    "password": "비밀번호는 8~20자로 입력하세요.",
    "new_password": "새 비밀번호는 8~20자로 입력하세요.",}

def validation_message(e: ValidationError) -> str:
    """Pydantic 검증 에러 -> 한글 메시지 (완성본 제공)""" 
    # 함수 설명문
    # Pydantic이 만든 에러를 위의 한글 문구로 바꾸는 함수
    field = e.errors()[0]["loc"][0] # 에러에서 어느칸인지 이름을 꺼냄
    return Field_Errors.get(field, "입력값을 확인하세요.")
    # 딕셔너리.get(키, 기본값) -> 있으면 그 문구, 없으면 기본 문구

def render_detail(request: Request, conn, user_id: int, msg:str = "", error:str = "", status_code:int =200):
    # 회원 상세화면을 만드는 함수 -> 상세 보기, 비밀번호 변경 후, 탈퇴 실패 등 모두 이 함수 사용
    user = services.get_user_or_404(conn, user_id) # 회원정보 가져오기 / 없으면 404
    return templates.TemplateResponse(request, "detail.html", {"user":user, "msg":msg, "error":error},status_code = status_code)
    # 이 데이터를 채워 HTML을 완성해 응답

@router.get("/") # 회원 목록 화면
def page_index(request : Request, msg:str = " ", conn=Depends(get_db)):
    # msg: str = "" -> 주소 뒤 ?msg=signup의 값을 받음 / 없으면 빈 글자
    return templates.TemplateResponse(request, "index.html", {"users":crud.get_users(conn), "msg":MESSAGES.get(msg, "")})
    # 전체 회원 목록 + 성공 안내 문구

@router.get("/signup") # 회원가입 선택시 
def page_signup_form(request : Request, name:str = Form(...), phone:str = Form(...), password: str = Form(...), conn=Depends(get_db)):
    # name: str = Form(...) -> 폼의 <input name = "name">에 입력된 값 받음 -> 필수
    form = {"name":name, "phone": phone} # 실패했을때 입력 칸을 채우기 위해 보관, 비밀번호는 보안상 제외
    try:
        services.signup(conn, UserCreate(name=name, phone=phone, password=password))
        # UserCreate(...)를 만드는 순간 검사 -> 틀리면 ValidationError
        # 통과하면 services.signup 암호화, 저장까지 처리
    except ValidError as e:
        return template.TemplateResponse(request, "signup.html", {"error":validation_message(e), "form" : form}, status_code=400)
        # 같은 가입화면 + 안내문 + 상태코드 400
    except HTTPException as e:
        return templates.TemplateResponse(request,"signup.html", {"error":e.detail, "form": form}, status_code=e.status_code)
        # e.detail -> 에러메시지, e.status_code -> 409
    return RedirectResponse("/?msg=signup", status_code=303)
    # 성공 시 -> "/?msg=signup 주소로 이동하라고 알린다
    # 새로고침하면 같은 신청서가 전송되어 중복 가입될 수 있다
    # 이동하면 목록 화면을 새로 요청하게 되어 안전

@router.get("/users/{user_id}") # 회원 상세화면
def page_detail(request:Request, user_id: int, conn=Depends(get_db)):
    return render_detail(request, conn, user_id)

@router.post("/users/{user_id}/password") # 비밀번호 변경
def page_change_password(request:Request, user_id:int, current_password:str = Form(...), new_password:str = Form(...), conn = Depends(get_db)):
    try:
        body = PasswordUpdate(current_password = current_password, new_password = new_password)
        # 새로운 비밀번호의 형식 검사
        services.change_password(conn, user_id, body.current_password, body.new_password)
        # 본인확인 + 변경
    except ValidationError as e: # 새로운 비밀번호가 8~20자가 아니면 -> 400
        return render_detail(request, conn, user_id, error = Validation_message(e), status_code=400)
    except HTTPException as e: # 현재 비밀번호 불일치 -> 401
        return render_detail(request, conn, user_id, error=e.detail, status_code = e.status_code)
    return render_detail(request, conn, user_id, msg = MESSAGE["password"])
    # 성공 -> 같은 상세화면에 성공표시

@router.post("/user/{user_id}/delete") # 회원 탈퇴
def page_withdraw(request: Request, user_id: int, password: str = Form(...), conn=Depends(get_db)):
    try:
        services.withdraw(conn, user_id, password) # 본인 확인 후 삭제
    except HTTPException as e: # 비밀번호 불일치 등 상세 화면에 에러표시
        return render_detail(request, conn, user_id, error=e.detail, status_code = e.status_code)
    return RedirectResponse("/?msg = deleted", status_code = 303) # 성공 -> 목록 화면이동 + 탈퇴완료 문구 
    