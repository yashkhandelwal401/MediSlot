from sqlalchemy import URL, create_engine, text
from config import settings

url_object = URL.create(
    "postgresql+psycopg",
    username = settings.DB_USER ,
    password = settings.DB_PASSWORD ,  
    host = settings.DB_HOST ,
    database = settings.DB_NAME,
    port = settings.DB_PORT
)

# CreatingURL programatically 

engine = create_engine(url_object)

def get_doctor_password_hash(doctor_id: int):
    query = text("SELECT password_hash FROM doctor WHERE doctor_id = :doctor_id")
    with engine.connect() as connection:
        return connection.execute(query, {"doctor_id": doctor_id}).scalar_one_or_none()

# Get the doctor's saved password hash by ID to check their login password.

def get_doctor_schedule(doctor_id: int):
    query = text("SELECT schedule FROM doctor WHERE doctor_id = :doctor_id")
    with engine.connect() as connection:
        return connection.execute(query, {"doctor_id": doctor_id}).one_or_none()

#Look up doctor 1 and return their schedule.

def get_receptionist_password_hash(receptionist_id: int):
    query =text("SELECT password_hash FROM receptionist WHERE receptionist_id = :receptionist_id ")
    with engine.connect() as connection:
        result= connection.execute(query,{"receptionist_id":receptionist_id})   
        return result.scalar_one_or_none()