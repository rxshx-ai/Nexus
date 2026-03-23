from fastapi import FastAPI
from app.api import routes
from app.db import models, database

models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="AI-Powered Film Piracy Detection")

from fastapi.middleware.cors import CORSMiddleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes.router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
