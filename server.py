from fastapi import FastAPI
import uvicorn
from typing import Optional
from Controller.collector import CollectorController
from Controller.analyst import AnalystController
from Controller.researcher import ResearcherController
from Controller.reportor import ReportorController

app = FastAPI(title="Trending Intelligence Agent API", version="1.0.0")

middleware = []
app.middleware_stack = app.build_middleware_stack(middleware)

# 初始化各个控制器
collector_ctrl = CollectorController()
analyst_ctrl = AnalystController()
researcher_ctrl = ResearcherController()
reportor_ctrl = ReportorController()

app.include_router(collector_ctrl.router)
app.include_router(analyst_ctrl.router)
app.include_router(researcher_ctrl.router)
app.include_router(reportor_ctrl.router)


if __name__ == "__main__":
    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=True)
