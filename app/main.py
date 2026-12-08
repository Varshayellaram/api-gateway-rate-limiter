
from fastapi import FastAPI
from app.database import check_database_connection
from fastapi import Request
from fastapi.responses import JSONResponse
from app.client_service import get_client_by_api_key
from app.rate_limiter import check_rate_limit
import redis

app = FastAPI(title="API Gateway & Rate Limiter")


@app.get("/")
def home():
    return {"message": "API Gateway is running"}


@app.get("/health")
def health_check():
    try:
        check_database_connection()
        return {
            "status": "healthy",
            "database": "connected"
        }
    except Exception:
        return {
            "status": "unhealthy",
            "database": "disconnected"
        }


@app.middleware("http")
async def authenticate_client(request: Request, call_next):

    # Allow health checks without an API key
    if request.url.path in ["/", "/health", "/docs", "/openapi.json", "/redoc"]:
        return await call_next(request)

    api_key = request.headers.get("X-API-Key")

    if not api_key:
        return JSONResponse(
            status_code=401,
            content={"detail": "API key missing"}
        )

    client = get_client_by_api_key(api_key)

    if not client:
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid API key"}
        )

    if not client["is_active"]:
        return JSONResponse(
            status_code=403,
            content={"detail": "API key is disabled"}
        )

    request.state.client = client

    try:
        result = check_rate_limit(
            client["client_id"],
            client["rate_limit"],
            client["window_seconds"]
        )

    except redis.RedisError:
        return JSONResponse(
            status_code=503,
            content={"detail": "Rate limiting service unavailable"}
        )

    if not result["allowed"]:
        response = JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded"}
        )

        response.headers["Retry-After"] = str(result["retry_after"])
        response.headers["X-RateLimit-Limit"] = str(result["limit"])
        response.headers["X-RateLimit-Remaining"] = "0"

        return response

    response = await call_next(request)

    response.headers["X-RateLimit-Limit"] = str(result["limit"])
    response.headers["X-RateLimit-Remaining"] = str(result["remaining"])

    return response

@app.get("/protected")
def protected_route(request: Request):
    client = request.state.client

    return {
        "message": "Access granted",
        "client": client["client_name"]
    }