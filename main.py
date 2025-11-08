import glob
import importlib

from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(
    docs_url=None, redoc_url=None, openapi_url=None, swagger_ui_oauth2_redirect_url=None
)
app.mount("/static", StaticFiles(directory="static"), "static")

templates = Jinja2Templates("pages")


@app.get("/")
def index(request: Request):
    return templates.TemplateResponse(request, "index.html", {})


moduleList = glob.glob("routes/*.py")
for module in moduleList:
    app.include_router(
        importlib.import_module(
            module.replace(".py", "").replace("\\", ".").replace("/", ".")
        ).router
    )
