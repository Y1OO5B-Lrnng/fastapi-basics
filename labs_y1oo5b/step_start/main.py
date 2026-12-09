from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates    # HTML 파일을 읽어 브라우저에 보내 줌. pip install jinja2 필요

app = FastAPI()

from pathlib import Path
BASE_DIR = Path(__file__).resolve().parent
templates = Jinja2Templates(directory=BASE_DIR / "templates")    # main.py 위치 기준이라 다른 폴더에서 실행해도 templates를 찾음

@app.get('/')    # GET /: 첫 화면. templates/home.html을 돌려줌
async def read_root(request: Request):
    return templates.TemplateResponse(request, 'home.html')    # 템플릿을 만들 때 request가 꼭 필요함

@app.get('/about/json')    # /about은 HTML 화면으로 바꿔서 JSON은 이 주소로 옮김. 같은 주소를 두 번 만들면 먼저 등록한 함수만 실행됨
async def about_json():
    return {"message": "안녕하세요, 현대 AI Insight Campus AI 서비스 개발 1기 Y1OO5B입니다."}    # dict를 return하면 FastAPI가 JSON으로 바꿔 보냄

MY_INTRO = "안녕하세요, 현대 AI Insight Campus AI 서비스 개발 1기 Y1OO5B입니다."    # /about 화면에서도 같은 문장을 쓰려고 변수로 뺌

@app.get('/contact')
async def contact():
    return {"name": "Y1OO5B"}    # 과제는 email, phone도 돌려주는 것. 공개 저장소라 둘은 뺌

@app.get('/about')
async def about(request: Request):
    return templates.TemplateResponse(request, 'about.html', {"intro": MY_INTRO})    # 세 번째 인자 dict(context)의 값을 about.html에서 {{ intro }}로 꺼내 씀

if __name__ == "__main__":    # VS Code ▶ 실행 버튼이나 python main.py로도 서버가 켜지게. 모든 주소를 만든 뒤인 파일 맨 끝에 둠
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True,
                app_dir=str(BASE_DIR))
