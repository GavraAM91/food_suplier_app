from fastapi import APIRouter, HTTPException


def create_auth_router(auth_service, SignupRequest, LoginRequest) -> APIRouter:
    router = APIRouter(prefix="/auth", tags=["Auth"])

    @router.post("/signup")
    def signup(body: SignupRequest):
        try:
            user = auth_service.signup(
                nama=body.nama,
                email=body.email,
                password=body.password,
                phone=body.phone,
                role=body.role,
                address=body.address,
            )
            return {"status": "ok", "data": {k: v for k, v in user.items() if k != "password"}}
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

    @router.post("/login")
    def login(body: LoginRequest):
        try:
            user = auth_service.login(body.email, body.password)
            return {"status": "ok", "data": user}
        except ValueError as e:
            raise HTTPException(status_code=401, detail=str(e))

    return router
