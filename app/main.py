from fastapi import FastAPI
from app.api import router

app = FastAPI(
    title="n8n Workflow Popularity System",
    description="API to identify popular n8n workflows from YouTube, Discourse, and Google Trends.",
    version="1.0.0"
)

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
