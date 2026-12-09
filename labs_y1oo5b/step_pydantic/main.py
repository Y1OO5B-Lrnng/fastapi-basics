from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI(title="마이 메모 앱 · Pydantic 실무 과제")

BASE_DIR = Path(__file__).resolve().parent                       # 다른 폴더에서 실행해도 templates를 찾게 main.py 위치 기준
templates = Jinja2Templates(directory=BASE_DIR / "templates")

# 과제 1. 메모 등록: POST /memos/
class Memo(BaseModel):
    title: str                                   # 필수
    content: str                                 # 필수
    is_important: Optional[bool] = None          # 선택, 안 보내면 None → JSON null

@app.post("/memos/")
async def create_memo(memo: Memo):
    return {"memo": memo.model_dump()}           # 모델 → 딕셔너리 → JSON 응답

# 과제 2. 회원가입, 비밀번호는 돌려주지 않기: POST /users/signup
class UserSignup(BaseModel):
    username: str
    email: str
    password: str
    age: int
    marketing_agree: bool = False                # 선택, 안 보내면 False

@app.post("/users/signup")
async def signup(user: UserSignup):
    user_info = {    # model_dump()를 그대로 돌려주면 password까지 나가서, 필요한 값만 꺼내 딕셔너리를 직접 만듦
        "username": user.username,
        "email": user.email,
        "age": user.age,
        "marketing_agree": user.marketing_agree,
    }
    return {"message": f"{user.username}님, 가입을 환영합니다!", "user": user_info}

# 과제 3. 쇼핑몰 주문 금액 계산: POST /orders/
class Order(BaseModel):
    product_name: str
    price: float                                 # 30000 을 보내도 30000.0 으로 바뀜
    quantity: int                                # 1.5 처럼 소수면 422
    coupon_code: Optional[str] = None

@app.post("/orders/")
async def create_order(order: Order):
    total_price = order.price * order.quantity                      # 금액 계산은 서버에서 (클라이언트 값 안 믿음)
    discount = total_price * 0.1 if order.coupon_code == "WELCOME10" else 0
    final_price = total_price - discount
    return {
        "product_name": order.product_name,
        "quantity": order.quantity,
        "total_price": total_price,
        "discount": discount,
        "final_price": final_price,
    }

# 과제 4. 메모 수정 (경로 매개변수 + 요청 바디): PUT /memos/{memo_id}
class MemoUpdate(BaseModel):                     # 필드는 과제 1 Memo 와 같음
    title: str
    content: str
    is_important: Optional[bool] = None

@app.put("/memos/{memo_id}")
async def update_memo(memo_id: int, memo: MemoUpdate):              # memo_id 는 주소에서, memo 는 바디(JSON)에서
    return {"memo_id": memo_id, "updated_memo": memo.model_dump()}

# 과제 5. 할 일(To-Do) 관리: 등록, 목록, 상세 조회
class Todo(BaseModel):
    task: str
    priority: int = 3
    done: bool = False

todo_db = []                                     # 리스트 인덱스 = todo_id. 서버 메모리라 재시작하면 비워짐

@app.post("/todos/")
async def create_todo(todo: Todo):
    todo_db.append(todo.model_dump())
    return {"todo_id": len(todo_db) - 1, "todo": todo_db[-1]}       # 방금 넣은 칸 번호 = 길이 - 1

@app.get("/todos/")
async def read_todos(skip: int = 0, limit: int = 10):
    todos = [t for t in todo_db if t is not None]                  # (도전) 삭제한 칸(None)은 빼고
    return {"total": len(todos), "todos": todos[skip : skip + limit]}

# (도전) GET /todos/page: Jinja2 화면
@app.get("/todos/page")    # /todos/{todo_id} 보다 위에 둬야 함. 아래에 두면 "page" 를 todo_id 로 받아서 422 남
async def todos_page(request: Request):
    rows = [(i, t) for i, t in enumerate(todo_db) if t is not None]
    return templates.TemplateResponse(request, "todos.html", {"rows": rows})

@app.get("/todos/{todo_id}")
async def read_todo(todo_id: int):
    if todo_id < 0 or todo_id >= len(todo_db) or todo_db[todo_id] is None:   # 음수 인덱스(-1 → 마지막 칸)도 막음
        return {"error": f"{todo_id}번 할 일이 없습니다."}
    return {"todo_id": todo_id, "todo": todo_db[todo_id]}

# (도전) PUT, DELETE /todos/{todo_id}
@app.put("/todos/{todo_id}")
async def update_todo(todo_id: int, todo: Todo):
    if todo_id < 0 or todo_id >= len(todo_db) or todo_db[todo_id] is None:
        return {"error": f"{todo_id}번 할 일이 없습니다."}
    todo_db[todo_id] = todo.model_dump()
    return {"todo_id": todo_id, "todo": todo_db[todo_id]}

@app.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int):
    if todo_id < 0 or todo_id >= len(todo_db) or todo_db[todo_id] is None:
        return {"error": f"{todo_id}번 할 일이 없습니다."}
    deleted = todo_db[todo_id]
    todo_db[todo_id] = None                      # pop 하면 뒤 칸 번호가 하나씩 당겨져서 None 으로 비워 둠
    return {"todo_id": todo_id, "deleted": deleted}
