# fastapi-basics

> 7. AI 서비스 백엔드 개발 › 2 FastAPI_Intro + 3-1 FastAPI_Basic · 2026-11-25
> 실습 원본: [thatzcool/AIservice-fastapi_basic](https://github.com/thatzcool/AIservice-fastapi_basic) (step_start, step_routing, step_pydantic)

- FastAPI로 HTML 화면과 JSON을 돌려주는 첫 서버, Pydantic 모델로 요청을 검사하는 메모·회원가입·주문·할 일 API를 만든 실습.
- 주소(URL)와 HTTP 메서드를 함수에 연결하는 라우팅과, 검사 코드 없이 타입 선언만으로 잘못된 요청을 422로 막는 흐름을 손에 익히는 것이 목표.

## 폴더 구조

| 폴더 | 실습 내용 |
|---|---|
| labs_y1oo5b/step_start | • `/`는 Jinja2 템플릿 `home.html`, `/about`은 `about.html`에 소개 문장을 넘겨 HTML 화면으로<br>• `/about/json`, `/contact`는 dict를 돌려줘 JSON으로<br>• `home.html`에 소제목, 링크, 목록 추가 |
| labs_y1oo5b/step_pydantic | • `BaseModel`로 요청 바디 검사: 메모 등록, 회원가입(비밀번호 빼고 응답), 주문 금액 계산, 메모 수정<br>• 할 일 등록, 목록(`skip`, `limit`), 상세, 수정, 삭제<br>• `/todos/page`: 할 일 목록을 Jinja2 표로 |

step_routing은 실습 코드 없이 라우팅 예시만 있는 단계라 따로 폴더를 두지 않음. 라우팅은 step_start에서 직접 짬.

### 폴더 사이 관계

폴더끼리 서로 import하지 않음.

- 두 폴더 다 `main.py` 옆 `templates/`의 HTML만 읽음. 경로를 `main.py` 위치 기준으로 잡아서 다른 폴더에서 실행해도 찾음.
- 둘 다 8000 포트라 같이 켜면 안 됨.

## [이론 요약](https://claude.ai/artifact/NGH1hQfe4Hz85TfHEHD6Qg)

### 웹 서비스 구조: 클라이언트, 서버, 브라우저 저장소

- 클라이언트와 서버는 기계가 아니라 역할로 나눔
    - 요청하는 쪽이 클라이언트(웹에서는 주로 브라우저), 요청을 받아 처리하는 쪽이 서버
    - 프론트엔드는 사용자 입력을 받아 백엔드에 요청하고 결과를 보여 주는 역할, 백엔드는 요청대로 데이터를 처리해 돌려주는 역할
- 브라우저가 서버를 찾아가는 길
    - URL에서 도메인을 뽑아 DNS에 물어 IP를 얻고, IP로 컴퓨터를, 포트로 그 안의 프로그램을 찾아감
        - HTTP 기본 포트가 80이라 주소에서 생략됨. 이 실습 서버는 `127.0.0.1:8000`
    - HTTP: 요청과 응답을 주고받는 웹 통신 규칙. 응답에는 결과를 짧게 알리는 상태 코드(200, 404, 422 …)가 붙음
- 웹 서버와 WAS
    - 웹 서버(NGINX, Apache): 이미지, HTML 같은 정해진 파일을 내줌
    - WAS(Web Application Server, 웹 애플리케이션 서버): 요청마다 코드를 돌려 다른 결과를 만듦. FastAPI 앱이 이쪽
- 데이터를 서버가 아니라 브라우저에 두는 방법
    - 서버에 두는 까닭은 다른 사용자와 나눠 쓰기 위해서. 나 혼자 쓰는 값은 브라우저에 둬도 됨
    - 쿠키: 이름과 값, 만료 시각을 가짐. 요청마다 자동으로 서버에 같이 감
        - `HttpOnly`면 JavaScript가 못 읽어서 XSS(Cross Site Scripting)로 훔치기 어려움, `Secure`면 HTTPS로만 보냄
        - web-authentication 06의 세션 쿠키가 이 방식
    - 웹 스토리지: 쿠키보다 큼(약 10MB, 쿠키는 4KB). 요청에 자동으로 안 붙음
        - 로컬 스토리지는 계속 남고, 세션 스토리지는 탭을 닫으면 지워짐
        - JavaScript로 읽을 수 있어서 로그인 토큰 같은 값은 HttpOnly 쿠키가 더 안전

### 마이크로 프레임워크와 FastAPI

- 프레임워크: 라우팅, DB 접속, 템플릿처럼 자주 쓰는 기능을 미리 만들어 둔 코드와 구조
    - 풀스택 프레임워크(Django, Spring): 필요한 기능이 다 들어 있지만 무겁고 배울 것이 많음
    - 마이크로 프레임워크(Flask, FastAPI): 핵심만 있고 필요한 것을 골라 붙임. 대부분 내가 짠 코드라 문제를 찾기 쉬움
    - "풀스택 프레임워크"의 풀스택은 기능을 다 갖췄다는 뜻이고, 프론트와 백을 다 하는 풀스택 개발자와는 다른 말
- FastAPI를 AI 서비스에 많이 쓰는 까닭
    - Python이라 OpenAI, LangChain 같은 라이브러리를 그대로 불러 씀
    - 비동기(`async def`): LLM 응답처럼 몇 초씩 기다리는 동안 다른 사용자의 요청을 받음
        - Starlette가 비동기 처리, Pydantic이 데이터 검사를 맡음
        - ASGI(Asynchronous Server Gateway Interface): 서버(uvicorn)와 앱(FastAPI)이 비동기로 주고받는 규격
    - 자동 문서: 코드의 타입 힌트와 데코레이터를 읽어 `/docs`(Swagger UI)와 `/redoc`을 만들어 줌
        - 코드가 바뀌면 문서도 같이 바뀜. `/docs`에서 바로 요청을 보내 볼 수 있음
- 실행: `uvicorn main:app --reload`
    - `main`은 파일, `app`은 그 안의 `FastAPI()` 변수
    - `--reload`는 `.py`를 저장하면 서버를 다시 켜 줌
    - step_start는 `if __name__ == "__main__":` 안에서 `uvicorn.run()`을 불러 `python main.py`로도 켜짐

### 라우팅, 타입 힌트, HTTP 메서드

- 라우팅: 들어온 요청의 주소와 메서드를 처리할 함수에 연결하는 것
    - `@app.get("/about")`처럼 함수 위에 데코레이터로 붙임
    - 같은 주소와 메서드를 두 번 등록하면 먼저 등록한 함수만 실행됨
        - step_start에서 `/about`을 HTML로 바꾸면서 JSON 버전을 `/about/json`으로 옮긴 까닭
    - 위에서부터 차례로 맞춰 봄. 그래서 `/todos/page`를 `/todos/{todo_id}`보다 위에 둬야 함
- 함수가 돌려주는 값에 따라 응답 형식이 정해짐
    - dict를 return하면 JSON 응답
    - `templates.TemplateResponse(request, "home.html", {...})`는 HTML 응답
        - 세 번째 인자 dict(context)의 값을 HTML 안에서 `{{ intro }}`로 꺼내 씀(Jinja2 문법)
        - `{% for %}`, `{% if %}`로 반복과 조건도 씀. step_pydantic `todos.html`
- 값을 받는 곳 세 군데
    - 경로 매개변수: `/memos/{memo_id}`처럼 주소 안의 빈칸. 꼭 있어야 함
    - 쿼리 매개변수: `?skip=0&limit=10`처럼 주소 `?` 뒤. 함수 매개변수에 기본값을 주면 생략 가능
    - 요청 바디: JSON 본문. Pydantic 모델 타입으로 받음. GET에는 쓰지 않음
- 타입 힌트: 매개변수 옆에 적은 `memo_id: int`
    - FastAPI가 이 타입대로 문자열 `"5"`를 정수 5로 바꾸고, `"abc"`면 함수를 실행하기 전에 422로 돌려보냄
- HTTP 메서드
    - GET은 조회, POST는 새로 만들기, PUT은 통째로 바꾸기, DELETE는 지우기
    - 네 개를 모으면 CRUD(Create, Read, Update, Delete). step_pydantic 할 일 API 다섯 개가 CRUD를 다 함

### Pydantic, 응답 모델, 예외 처리

- Pydantic: `BaseModel`을 상속한 클래스에 필드와 타입을 적으면 들어온 데이터를 검사하고 바꿔 줌
    - 검증(validation): 필수 필드가 없거나 타입이 틀리면 막음
    - 직렬화(serialization): 모델을 dict나 JSON으로 바꿔 다른 시스템에 넘김. `model_dump()`가 모델 → dict
    - 기본값이 없으면 필수, `= False`나 `= None`처럼 기본값이 있으면 선택
    - 바꿀 수 있으면 바꿔서 받음: `"25"` → 25, 30000 → 30000.0, 2.0 → 2. `"스물"`과 1.5는 422
    - `Field()`로 길이, 범위 같은 조건을 더 걸 수 있음. web-authentication 07의 `Field(min_length=3)`
- 422 응답의 `loc`: 잘못된 값이 어디서 왔는지
    - `["body", "title"]`은 요청 JSON, `["path", "memo_id"]`는 주소, `["query", …]`는 `?` 뒤
- 응답 모델(`response_model`): 돌려줄 데이터의 모양을 정해서 그 밖의 필드를 걸러 냄
    - step_pydantic 회원가입은 password를 빼려고 dict를 직접 만들었음. `response_model`을 쓰면 모델에 없는 password가 자동으로 빠짐
- 응답 클래스(`response_class`): JSON, HTML, 일반 글자, 다른 주소로 보내기(Redirect) 중 무엇으로 보낼지
- 예외 처리: `raise HTTPException(status_code=404, detail="…")`
    - `return`이 아니라 `raise`라 그 아래 코드는 실행되지 않고, FastAPI가 상태 코드와 `{"detail": …}`로 응답함
    - 상태 코드: 200 성공, 201 새로 만들어짐, 400 잘못된 요청, 401 로그인 필요, 403 권한 없음, 404 없음, 422 검사 실패

## 생각해 본 것

**1. (/step_start) `home.html`의 `<p>` 문장을 바꾸고 새로고침하면, 서버를 다시 켜지 않아도 바뀔까?**

바뀜. Jinja2Templates는 요청이 올 때마다 템플릿 파일의 수정 시각을 보고, 바뀌었으면 파일을 다시 읽어 화면을 만듦(auto_reload).
HTML은 요청 때마다 읽는 데이터 파일이라 재시작이 필요 없음. `main.py`를 고치면 코드 자체가 바뀐 거라 서버를 다시 켜야 하고, `--reload`가 `.py` 저장을 보고 대신 다시 켜 줌.

**2. (/step_pydantic) 메모 등록에서 title 없이 보내면 막히는데, 검사 코드를 한 줄도 안 썼다. 누가 막아 준 걸까?**

Pydantic이 막아 줌. FastAPI가 요청 바디 JSON을 `Memo` 모델로 바꾸면서 Pydantic이 필수 필드와 타입을 검사함.
title이 없으면 `create_memo`를 실행하기 전에 422로 돌려보냄. 직접 해 보니 title 없는 요청은 함수 실행 횟수 0, 정상 요청은 1.
`Memo(content="x")`처럼 직접 만들어도 `ValidationError`가 나서, 검사는 Pydantic이 하고 그걸 422 응답으로 바꿔 주는 건 FastAPI.

**3. (/step_pydantic) 회원가입에서 marketing_agree를 안 보냈는데 응답에 false가 들어 있는 이유는?**

모델에서 `marketing_agree: bool = False`로 기본값을 줘서, 안 보내면 Pydantic이 False로 채움. 그래서 함수 안에서 `user.marketing_agree`는 항상 값이 있음.
메모의 is_important는 기본값이 None이라 null로 나옴.
age는 `"스물"`만 422이고, `"25"`처럼 숫자로 된 문자열은 25로 바뀌어서 200.

**4. (/step_pydantic) price를 30000(정수)으로 보냈는데 total_price가 60000.0(실수)인 이유는?**

price를 `float`로 선언해서 Pydantic이 30000을 30000.0으로 바꿔서 넣음. float × int는 float라 60000.0.
discount는 쿠폰이 없을 때 0을 그대로 넣어서 0(정수)으로 나옴. 과제 예상 결과도 `"discount": 0`이라 그대로 둠.
quantity는 1.5만 막히고 2.0은 소수 부분이 0이라 2로 바뀌어 통과함.

**5. (/step_pydantic) 바디 쪽 에러는 loc가 "body"인데, `/memos/abc`는 "path"인 이유는?**

loc 첫 칸은 잘못된 값이 어디서 왔는지 알려 줌. path는 주소, body는 요청 JSON, query는 주소 `?` 뒤.
`/memos/abc`는 주소의 memo_id 자리에 abc를 넣어서 path. 바디가 아니라 주소를 고쳐야 한다는 뜻.
주소와 바디가 둘 다 틀리면 `["path","memo_id"]`, `["body","title"]` 두 개가 같이 나옴.

**6. (/step_pydantic) 없는 할 일 번호를 조회하면 에러인데 200이다. 실무에서는 어떤 코드가 맞을까?**

404 Not Found가 맞음. 200이면 프론트에서 성공으로 보고 todo_id나 todo를 꺼내려다 깨짐.
FastAPI에서는 `raise HTTPException(status_code=404, detail="99번 할 일이 없습니다.")`로 보냄. 다음 날 회원 관리 실습이 이 방식.
과제는 예상 결과대로 200 + `{"error": ...}`로 둠.

**7. (/step_pydantic) 서버를 재시작하고 GET /todos/를 부르면?**

`{"total": 0, "todos": []}`로 다 사라짐. 직접 껐다 켜서 확인함.
todo_db는 Python 프로그램 메모리 안의 리스트라 서버를 끄면 같이 없어짐. `--reload`로 켜 둔 상태에서 `main.py`를 저장해도 서버가 다시 켜져서 똑같이 비워짐.
계속 남기려면 MySQL 같은 DB에 저장해야 함.

**8. (/step_pydantic) 수정, 삭제, 화면을 더 만들면서 무엇을 정했나?**

`/todos/page`는 `/todos/{todo_id}`보다 위에 둠. 아래에 두면 page를 todo_id로 받아서 422(`loc: ["path","todo_id"]`)가 남.
삭제는 `pop` 대신 그 칸을 None으로 비움. pop 하면 뒤 칸이 당겨져서 2번 할 일이 1번이 돼 버림. 목록, total, 화면에서는 None을 뺌.
상세, 수정, 삭제에서 음수 번호도 막음. 안 막으면 Python 음수 인덱스라 `/todos/-1`에서 마지막 할 일이 나옴.

## 실행 방법

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

cd labs_y1oo5b\step_start
uvicorn main:app --reload        # 또는 python main.py

cd labs_y1oo5b\step_pydantic
uvicorn main:app --reload
```

- step_start: http://127.0.0.1:8000/ , `/about`, `/about/json`, `/contact`
- step_pydantic: http://127.0.0.1:8000/docs 에서 API를 골라 Try it out → 요청 JSON 입력 → Execute. 할 일을 몇 개 넣은 뒤 http://127.0.0.1:8000/todos/page
- 할 일은 메모리에만 있어서 서버를 다시 켜면 비워짐.

## 헷갈렸던 개념

- **데코레이터(`@`)**
    - 바로 아래 함수를 다른 함수에 넘겨 기능을 덧붙이는 문법.
    - FastAPI에서는 `@app.get("/")`가 "이 주소로 GET 요청이 오면 아래 함수를 실행"하도록 함수를 등록함.
        - 데코레이터를 붙인 순서가 등록 순서라, 같은 주소면 먼저 붙인 함수가 이김.
    - `def` 줄 끝 콜론(`:`)은 함수 머리가 끝나고 들여쓴 본문이 시작된다는 표시.
- **uvicorn과 ASGI, WSGI**
    - FastAPI는 ASGI 앱이라 혼자서는 요청을 못 받고, ASGI 서버가 앞에서 요청을 받아 넘겨 줘야 함. 그 서버가 uvicorn.
        - 공식 문서 기본이고 가볍고 빠르며 `--reload`로 개발이 편함.
    - WSGI는 요청 하나를 동기로 끝까지 처리하는 예전 규격(Flask, Django 기본).
    - ASGI는 `async`로 기다리는 동안 다른 요청을 처리하고 웹소켓도 지원하는 규격.
- **API**
    - Application Programming Interface. 프로그램끼리 기능을 주고받는 약속(무엇을 어떻게 요청하면 무엇을 돌려주는지).
    - 웹 API는 HTTP 요청과 응답으로 이 약속을 지킴. 이 실습의 `POST /memos/`가 하나의 API.
- **FastAPI와 Postman은 AI 전용이 아님**
    - FastAPI는 범용 Python 웹 API 프레임워크. Python이라 모델 코드와 바로 이어지고 async, Pydantic, 자동 문서 덕에 AI 서비스에 많이 쓸 뿐.
    - Postman도 FastAPI 전용이 아니라 모든 HTTP API를 시험하는 범용 도구. 이 실습에서는 `/docs`가 같은 일을 함.
- **JSON**
    - JavaScript Object Notation. key-value 구조를 글자로 적는 데이터 형식.
    - dict처럼 생겼지만 문자열이라 `json.loads`, `json.dumps`로 서로 바꿈. FastAPI는 return한 dict를 알아서 JSON으로 바꿔 보냄.
    - 표준이 된 까닭: 글자라 언어와 관계없이 읽고, 사람이 읽기 쉽고, XML보다 가볍고, 브라우저 JavaScript가 바로 읽음.
- **웹 화면을 만드는 세 언어**
    - HTML(1991, 구조), CSS(1996, 꾸밈), JavaScript(1995, 동작).
    - JavaScript가 화면을 처음 만든 게 아니라 HTML 위에 움직임을 더함.
    - step_start의 `home.html`, `about.html`은 HTML만, step_pydantic `todos.html`은 `<style>`로 CSS까지 씀.
