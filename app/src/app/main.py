from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from mangum import Mangum
from pydantic import BaseModel, EmailStr

from app.core.errors import DomainError
from app.core.user import User, register

app = FastAPI(
    title="FastAPI - Deployed with SST",
    description="An example FastAPI app deployed with SST v4, demonstrating two key features: request/response validation and OpenAPI schema definitions.",
    version="1.0.0",
)


class ExampleResponse(BaseModel):
    message: str
    email: EmailStr


@app.exception_handler(DomainError)
def handle_domain_error(_request: Request, exc: DomainError) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": str(exc)})


@app.get("/")
def hello_world():
    return {"message": "hello world"}


@app.post("/")
def create_user(user: User) -> ExampleResponse:
    register(user)
    return ExampleResponse(message="User created", email=user.email)


handler = Mangum(app, lifespan="off")
