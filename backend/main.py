from datetime import datetime, timedelta, timezone
import jwt
from fastapi import HTTPException,FastAPI
from pydantic import BaseModel, Field
from config import settings
from database import get_doctor_password_hash, get_receptionist_password_hash
from security import verify_password
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from database import get_doctor_password_hash, get_doctor_schedule
from fastapi import Depends
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200", "http://127.0.0.1:4200"],
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)

class DoctorLogin(BaseModel):
    doctor_id: int = Field(gt=0, le=2147483647)
    password: str

class ReceptionistLogin(BaseModel):
    receptionist_id: int = Field(gt=0 , le=2147483647)
    password: str

@app.post("/token")
def login(details: DoctorLogin):
    # When someone sends POST /token, FastAPI puts their doctor ID and password in details.

    stored_hash = get_doctor_password_hash(details.doctor_id)
    # Ask database.py for the password hash saved for this doctor ID.

    if not stored_hash or not verify_password(details.password, stored_hash):
        raise HTTPException(status_code=401, detail="Incorrect ID or password")
    # Stop with 401 if there is no saved hash or the typed password is wrong.

    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    # Set the expiry to 30 minutes from now.

    token = jwt.encode(
        {"sub": f"doctor:{details.doctor_id}", "exp": expires},
        settings.JWT_SECRET,
        algorithm="HS256",
    )
    # Sign a token with your secret key. "sub" says who logged in, e.g. "doctor:1".
    # "exp" says when the token expires. HS256 is the signing algorithm.

    return {"access_token": token, "token_type": "bearer"}
    # Send the token back so the app can use it on later requests.

bearer = HTTPBearer()

bearer = HTTPBearer()
# Set up FastAPI to get the token from the request's Authorization header.

def get_current_account(credentials: HTTPAuthorizationCredentials = Depends(bearer)):
    # Depends(bearer) gives this function the credentials sent with the request.
    
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.JWT_SECRET,
            algorithms=["HS256"]
        )
        print(payload)
        # credentials.credentials is the token itself.
        # Check its signature and expiry, and require both "sub" and "exp".

    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    # If the token check fails, stop here with 401.

    return payload["sub"]
    # Give the route the verified account name, e.g. "doctor:1".

@app.get("/doctor/schedule")
def read_my_schedule(account: str = Depends(get_current_account)):
    # Run the same token check before looking up a schedule.
    role, _, account_id = account.partition(":")
    # Split "doctor:1" into "doctor", ":", and "1". The _ holds the unused colon.

    if role != "doctor":
        raise HTTPException(status_code=403, detail="Doctor access required")
    # Stop with 403 if the logged-in account belongs to another role.

    row = get_doctor_schedule(int(account_id))
    # Turn "1" into the number 1 and ask database.py for that doctor's schedule.

    if row is None:
        raise HTTPException(status_code=404, detail="Doctor not found")
    # Stop with 404 if the database has no row for that doctor ID.

    return {"schedule": row.schedule}
    # Send back the schedule stored in that doctor's row.

    print( )

@app.post("/receptionist/login")
def login_receptionist(details: ReceptionistLogin):
    stored_hash = get_receptionist_password_hash(details.receptionist_id)
    if stored_hash is None:
        raise HTTPException(status_code=401, detail = " Invalid Id or password")
    password_matches = verify_password(details.password, stored_hash)  
    if not password_matches:
        raise HTTPException(status_code = 401 , detail = " Invalid Id or password")
    subject =f"receptionist:{details.receptionist_id}"
    expires = datetime.now(timezone.utc) + timedelta(minutes=30)
    payload = {"sub": subject, "exp": expires}
    token = jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")
    return {"access_token": token, "token_type": "bearer"}