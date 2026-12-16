from fastapi import APIRouter, Depends, Response, Request, HTTPException
from pymongo.errors import DuplicateKeyError
from app.services import auth_service as auth
from app.repositories import user_repository as users
from app.schemas.auth import Credentials, Registration, Profile

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
guard = [Depends(auth.csrf), Depends(auth.throttle)]
router.add_api_route("/csrf", auth.csrf_token, methods=["GET"])


@router.post("/signup", status_code=201, dependencies=guard)
def signup(body: Registration, response: Response) -> Profile:
    auth.limit(("signup", body.email), 5)
    try:
        user = users.create(
            body.name, body.email, auth.hash_password(body.password.get_secret_value())
        )
    except DuplicateKeyError:
        raise HTTPException(
            409, "Registration unavailable for this email. Try signing in."
        ) from None
    return auth.issue(user, response)


@router.post("/login", dependencies=guard)
def login(body: Credentials, response: Response) -> Profile:
    auth.limit(("login", body.email), 8)
    user = users.lookup(body.email)
    if not auth.verify(user, body.password.get_secret_value()):
        raise HTTPException(401, "Incorrect email or password.")
    return auth.issue(user, response)


@router.get("/me")
def profile(user=Depends(auth.authenticated)) -> Profile:
    return user


@router.post("/logout", dependencies=[Depends(auth.csrf)])
def logout(request: Request, response: Response, user=Depends(auth.authenticated)):
    users.revoke(*request.state.session)
    for name in [auth.cookie, auth.csrf_cookie]:
        response.delete_cookie(
            name, path="/", secure=auth.secure, httponly=True, samesite="strict"
        )
    return {"signed_out": True}
