from __future__ import annotations

from datetime import datetime, timezone
from typing import Annotated, Optional

from fastapi import Cookie, Depends, FastAPI, Header, HTTPException, Request, Response, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.models import CommonHeaders, LoginRequest, Product, UserCreate
from app.session import (
    ACTIVE_SESSIONS,
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE_SECONDS,
    UnauthorizedError,
    authenticate_user,
    create_session,
    get_profile_payload,
    validate_session_token,
)

app = FastAPI(title="FastAPI KR2", version="1.0.0")

sample_products = [
    Product(product_id=123, name="Smartphone", category="Electronics", price=599.99),
    Product(product_id=456, name="Phone Case", category="Accessories", price=19.99),
    Product(product_id=789, name="Iphone", category="Electronics", price=1299.99),
    Product(product_id=101, name="Headphones", category="Accessories", price=99.99),
    Product(product_id=202, name="Smartwatch", category="Electronics", price=299.99),
]


async def parse_login_request(request: Request) -> LoginRequest:
    content_type = request.headers.get("content-type", "")

    if "application/json" in content_type:
        payload = await request.json()
    elif "application/x-www-form-urlencoded" in content_type or "multipart/form-data" in content_type:
        form_data = await request.form()
        payload = dict(form_data)
    else:
        try:
            payload = await request.json()
        except Exception:
            form_data = await request.form()
            payload = dict(form_data)

    try:
        return LoginRequest(**payload)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=exc.errors()) from exc


async def get_common_headers(
    user_agent: Annotated[Optional[str], Header(alias="User-Agent")] = None,
    accept_language: Annotated[Optional[str], Header(alias="Accept-Language")] = None,
) -> CommonHeaders:
    if not user_agent or not accept_language:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User-Agent and Accept-Language headers are required.",
        )

    try:
        return CommonHeaders(user_agent=user_agent, accept_language=accept_language)
    except ValidationError as exc:
        first_error = exc.errors()[0]
        raise HTTPException(status_code=400, detail=first_error["msg"]) from exc


HeaderDependency = Annotated[CommonHeaders, Depends(get_common_headers)]


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "FastAPI KR2 is running"}


@app.post("/create_user")
def create_user(user: UserCreate) -> UserCreate:
    return user


@app.get("/products/search")
def search_products(
    keyword: str,
    category: Optional[str] = None,
    limit: int = 10,
) -> list[Product]:
    keyword_lower = keyword.strip().lower()
    category_lower = category.strip().lower() if category else None

    filtered_products = []
    for product in sample_products:
        matches_keyword = keyword_lower in product.name.lower()
        matches_category = category_lower is None or product.category.lower() == category_lower

        if matches_keyword and matches_category:
            filtered_products.append(product)

    return filtered_products[:limit]


@app.get("/product/{product_id}")
def get_product(product_id: int) -> Product:
    for product in sample_products:
        if product.product_id == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")


@app.post("/login")
async def login(request: Request, response: Response) -> dict[str, str]:
    login_data = await parse_login_request(request)

    if not authenticate_user(login_data.username, login_data.password):
        return JSONResponse(status_code=401, content={"message": "Unauthorized"})

    user_id, session_token = create_session(login_data.username)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=session_token,
        httponly=True,
        secure=False,
        max_age=SESSION_MAX_AGE_SECONDS,
        samesite="lax",
    )

    return {
        "message": "Login successful",
        "user_id": user_id,
        "username": login_data.username,
    }


@app.get("/user")
def get_user(
    response: Response,
    session_token: Annotated[Optional[str], Cookie(alias=SESSION_COOKIE_NAME)] = None,
) -> dict[str, str | bool]:
    try:
        session_state = validate_session_token(session_token or "")
    except UnauthorizedError as exc:
        return JSONResponse(status_code=401, content={"message": exc.message})

    if session_state.refreshed_token:
        ACTIVE_SESSIONS[session_state.user_id]["created_at"] = str(int(datetime.now().timestamp()))
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=session_state.refreshed_token,
            httponly=True,
            secure=False,
            max_age=SESSION_MAX_AGE_SECONDS,
            samesite="lax",
        )

    return get_profile_payload(session_state.user_id, session_state.username)


@app.get("/profile")
def get_profile(
    response: Response,
    session_token: Annotated[Optional[str], Cookie(alias=SESSION_COOKIE_NAME)] = None,
) -> dict[str, str | bool]:
    try:
        session_state = validate_session_token(session_token or "")
    except UnauthorizedError as exc:
        return JSONResponse(status_code=401, content={"message": exc.message})

    if session_state.refreshed_token:
        ACTIVE_SESSIONS[session_state.user_id]["created_at"] = str(int(datetime.now().timestamp()))
        response.set_cookie(
            key=SESSION_COOKIE_NAME,
            value=session_state.refreshed_token,
            httponly=True,
            secure=False,
            max_age=SESSION_MAX_AGE_SECONDS,
            samesite="lax",
        )

    return get_profile_payload(session_state.user_id, session_state.username)


@app.get("/headers")
def headers(headers: HeaderDependency) -> dict[str, str]:
    return {
        "User-Agent": headers.user_agent,
        "Accept-Language": headers.accept_language,
    }


@app.get("/info")
def info(response: Response, headers: HeaderDependency) -> dict[str, dict[str, str] | str]:
    response.headers["X-Server-Time"] = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": headers.user_agent,
            "Accept-Language": headers.accept_language,
        },
    }
