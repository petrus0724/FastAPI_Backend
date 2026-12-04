# 회원 관리 (FastAPI + MySQL)

FastAPI와 MySQL로 만든 회원 관리 백엔드 학습 프로젝트입니다.
회원가입, 회원 목록·상세 조회, 비밀번호 변경, 회원 탈퇴를 **HTML 화면**과 **JSON API** 두 가지 방식으로 제공합니다.

## 주요 기능

- 회원가입: 이름, 휴대폰 번호(`010-1234-5678` 형식), 비밀번호(8~20자) 검증 후 저장
- 비밀번호는 bcrypt로 암호화해서 저장 (원문은 저장하지 않음)
- 회원 목록 / 회원 상세 조회 (비밀번호는 응답에 포함되지 않음)
- 비밀번호 변경, 회원 탈퇴 (현재 비밀번호로 본인 확인)
- 같은 휴대폰 번호 중복 가입 방지
- 서버 시작 시 DB와 `user` 테이블 자동 생성

## 기술 스택

| 구분 | 사용 기술 |
|---|---|
| 웹 프레임워크 | FastAPI, Uvicorn |
| DB | MySQL, PyMySQL |
| 데이터 검증 | Pydantic v2 |
| 비밀번호 암호화 | bcrypt |
| 화면 | Jinja2 템플릿 |

## 프로젝트 구조

요청이 처리되는 순서대로 `routers → services → crud → DB` 계층으로 나누었습니다.

```
.
├── main.py                 # 서버 생성, 시작 시 init_db() 실행, 라우터 등록
├── requirements.txt
├── app/
│   ├── config.py           # DB 접속 정보 (환경변수에서 읽음)
│   ├── database.py         # DB 연결(get_connection, get_db), DB·테이블 생성(init_db)
│   ├── schemas.py          # 요청·응답 데이터의 모양과 검증 규칙 (Pydantic)
│   ├── security.py         # 비밀번호 암호화(hash_password), 확인(verify_password)
│   ├── crud.py             # SQL 실행만 담당 (판단 없음)
│   ├── services.py         # 업무 규칙 (중복 가입, 본인 확인, 404 처리 등)
│   └── routers/
│       ├── api_users.py    # JSON API  (/api/users ...)
│       └── pages.py        # HTML 화면 (/, /signup, /users/...)
└── templates/              # base.html, index.html, signup.html, detail.html
```

| 파일 | 역할 | 사용하는 파일 |
|---|---|---|
| `main.py` | 앱 생성, 라우터 등록, 시작 시 DB 준비 | database, routers |
| `config.py` | DB 접속 정보 보관 | - |
| `database.py` | MySQL 연결과 초기화 | config |
| `schemas.py` | 입력·출력 데이터 규칙 | - |
| `security.py` | 비밀번호 암호화·비교 | - |
| `crud.py` | DB에 SQL 실행 | - |
| `services.py` | 업무 규칙 판단 | crud, security, schemas |
| `api_users.py` | JSON API 라우터 | services, crud, schemas, database |
| `pages.py` | HTML 화면 라우터 | services, crud, schemas, database, templates |

## 시작하기

### 1. 준비물

- Python 3.10 이상
- MySQL 서버 (로컬에서 실행 중이어야 합니다)

### 2. 패키지 설치

```bash
pip install fastapi uvicorn pymysql cryptography bcrypt python-multipart jinja2
```

### 3. DB 접속 정보 설정

접속 정보는 환경변수로 설정합니다. 설정하지 않으면 `app/config.py`의 기본값을 사용합니다.

| 환경변수 | 설명 | 기본값 |
|---|---|---|
| `DB_HOST` | MySQL 주소 | `127.0.0.1` |
| `DB_PORT` | MySQL 포트 | `3306` |
| `DB_USER` | 로그인 아이디 | `root` |
| `DB_PASSWORD` | 로그인 비밀번호 | (코드의 기본값, 반드시 본인 비밀번호로 설정) |
| `DB_NAME` | 사용할 DB 이름 | `fastapi_db` |

Windows PowerShell 예시:

```powershell
$env:DB_PASSWORD="본인_MySQL_비밀번호"
```

> **주의:** 실제 비밀번호를 코드나 GitHub에 올리지 마세요. 환경변수로만 설정합니다.

### 4. 서버 실행

`main.py`가 있는 폴더에서 실행합니다. (`templates` 폴더를 현재 폴더 기준으로 찾기 때문에 위치가 중요합니다.)

```bash
uvicorn main:app --reload
```

서버가 켜지면 DB(`fastapi_db`)와 `user` 테이블이 없을 때 자동으로 만들어집니다.

- 화면: http://127.0.0.1:8000/
- API 문서(Swagger): http://127.0.0.1:8000/docs

## 주소 목록

### HTML 화면

| 방식 | 주소 | 설명 |
|---|---|---|
| GET | `/` | 회원 목록 |
| GET | `/signup` | 회원가입 입력 화면 |
| POST | `/signup` | 회원가입 처리 |
| GET | `/users/{user_id}` | 회원 상세 |
| POST | `/users/{user_id}/password` | 비밀번호 변경 |
| POST | `/users/{user_id}/delete` | 회원 탈퇴 |

HTML 폼은 PUT, DELETE를 보낼 수 없어서 POST와 별도 주소(`/password`, `/delete`)를 사용합니다.

### JSON API

| 방식 | 주소 | 설명 | 성공 응답 |
|---|---|---|---|
| POST | `/api/users` | 회원가입 | 201 |
| GET | `/api/users` | 회원 목록 | 200 |
| GET | `/api/users/{user_id}` | 회원 상세 | 200 |
| PUT | `/api/users/{user_id}/password` | 비밀번호 변경 | 200 |
| DELETE | `/api/users/{user_id}` | 회원 탈퇴 | 200 |

요청 예시 (회원가입):

```bash
curl -X POST http://127.0.0.1:8000/api/users \
  -H "Content-Type: application/json" \
  -d '{"name": "홍길동", "phone": "010-1234-5678", "password": "abc12345"}'
```

## 오류 응답

| 코드 | 의미 | 발생하는 경우 |
|---|---|---|
| 400 | 잘못된 입력 | 화면에서 입력 형식이 틀렸을 때 |
| 401 | 인증 실패 | 비밀번호가 일치하지 않을 때 |
| 404 | 찾을 수 없음 | 없는 회원 번호일 때 |
| 409 | 충돌 | 이미 가입된 휴대폰 번호일 때 |
| 422 | 검증 실패 | API로 보낸 JSON이 규칙에 맞지 않을 때 |

## 설계 메모

- **계층 분리:** `crud.py`는 SQL만, `services.py`는 업무 규칙만 담당합니다. 화면용과 API용 라우터가 같은 `services`를 사용하므로 두 방식의 동작이 달라지지 않습니다.
- **DB 연결 관리:** `get_db()`가 요청마다 연결을 열고, 처리가 끝나면 닫습니다. 라우터 함수는 `conn=Depends(get_db)`로 받아 씁니다.
- **SQL 인젝션 방지:** 값은 SQL 문자열에 직접 붙이지 않고 `%s` 자리 표시로 전달합니다.
- **비밀번호 보호:** 응답용 모델(`UserOut`)에는 password 항목이 없고, 목록·상세 조회 SQL도 password를 가져오지 않습니다.
