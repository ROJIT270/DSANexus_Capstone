from starlette.middleware.base import BaseHTTPMiddleware
from fastapi.responses import JSONResponse
from utils.jwt_handler import verify_token

class AuthMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request, call_next):

        # Public routes
        public_routes = [
            "/docs",
            "/openapi.json",
            "/redoc",
            "/auth/login",
            "/auth/register",
            "/auth/forgot-password",
            "/auth/verify-otp",
            "/auth/reset-password"
        ]

        if request.url.path in public_routes:
            return await call_next(request)

        auth_header = request.headers.get("Authorization")

        if not auth_header:
            return JSONResponse(
                status_code=401,
                content={"message": "Authorization header missing"}
            )

        try:
            scheme, token = auth_header.split()

            if scheme.lower() != "bearer":
                raise Exception()

        except:
            return JSONResponse(
                status_code=401,
                content={"message": "Invalid Authorization header"}
            )

        payload = verify_token(token)

        if not payload:
            return JSONResponse(
                status_code=401,
                content={"message": "Invalid or expired token"}
            )

        # Store user info
        request.state.user = payload

        response = await call_next(request)
        return response