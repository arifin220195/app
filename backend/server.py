from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import hashlib
import jwt
from passlib.context import CryptContext

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security setup
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
JWT_SECRET = "school_management_secret_key_2024"
JWT_ALGORITHM = "HS256"

# Create the main app
app = FastAPI(title="School Management System")
api_router = APIRouter(prefix="/api")

# Helper functions
def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def create_jwt_token(data: dict) -> str:
    return jwt.encode(data, JWT_SECRET, algorithm=JWT_ALGORITHM)

def verify_jwt_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Auth dependency
async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = verify_jwt_token(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(status_code=401, detail="Invalid authentication")
    
    user = await db.users.find_one({"id": user_id})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return user

# Pydantic Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: EmailStr
    name: str
    role: str  # admin, teacher, student
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Student(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    student_id: str
    name: str
    email: EmailStr
    phone: str
    address: str
    date_of_birth: str
    class_id: Optional[str] = None
    guardian_name: str
    guardian_phone: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StudentCreate(BaseModel):
    student_id: str
    name: str
    email: EmailStr
    phone: str
    address: str
    date_of_birth: str
    class_id: Optional[str] = None
    guardian_name: str
    guardian_phone: str

class Teacher(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    teacher_id: str
    name: str
    email: EmailStr
    phone: str
    address: str
    subject_specialization: str
    qualifications: str
    hire_date: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class TeacherCreate(BaseModel):
    teacher_id: str
    name: str
    email: EmailStr
    phone: str
    address: str
    subject_specialization: str
    qualifications: str
    hire_date: str

class Subject(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    code: str
    description: str
    teacher_id: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class SubjectCreate(BaseModel):
    name: str
    code: str
    description: str
    teacher_id: Optional[str] = None

class Class(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    grade: str
    teacher_id: Optional[str] = None
    capacity: int
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ClassCreate(BaseModel):
    name: str
    grade: str
    teacher_id: Optional[str] = None
    capacity: int

# Auth Routes
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Hash password and create user
    hashed_password = hash_password(user_data.password)
    user = User(**user_data.dict(exclude={"password"}))
    user_dict = user.dict()
    user_dict["password"] = hashed_password
    
    await db.users.insert_one(user_dict)
    return {"message": "User created successfully", "user_id": user.id}

@api_router.post("/auth/login")
async def login(credentials: UserLogin):
    user = await db.users.find_one({"email": credentials.email})
    if not user or not verify_password(credentials.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_jwt_token({"user_id": user["id"], "role": user["role"]})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        }
    }

@api_router.get("/auth/me")
async def get_current_user_info(current_user = Depends(get_current_user)):
    return {
        "id": current_user["id"],
        "name": current_user["name"],
        "email": current_user["email"],
        "role": current_user["role"]
    }

# Student Routes
@api_router.post("/students", response_model=Student)
async def create_student(student_data: StudentCreate, current_user = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    student = Student(**student_data.dict())
    await db.students.insert_one(student.dict())
    return student

@api_router.get("/students", response_model=List[Student])
async def get_students(current_user = Depends(get_current_user)):
    students = await db.students.find().to_list(length=None)
    return [Student(**student) for student in students]

@api_router.get("/students/{student_id}", response_model=Student)
async def get_student(student_id: str, current_user = Depends(get_current_user)):
    student = await db.students.find_one({"id": student_id})
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")
    return Student(**student)

@api_router.put("/students/{student_id}", response_model=Student)
async def update_student(student_id: str, student_data: StudentCreate, current_user = Depends(get_current_user)):
    if current_user["role"] not in ["admin", "teacher"]:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.students.update_one({"id": student_id}, {"$set": student_data.dict()})
    updated_student = await db.students.find_one({"id": student_id})
    if not updated_student:
        raise HTTPException(status_code=404, detail="Student not found")
    return Student(**updated_student)

@api_router.delete("/students/{student_id}")
async def delete_student(student_id: str, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.students.delete_one({"id": student_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")
    return {"message": "Student deleted successfully"}

# Teacher Routes
@api_router.post("/teachers", response_model=Teacher)
async def create_teacher(teacher_data: TeacherCreate, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    teacher = Teacher(**teacher_data.dict())
    await db.teachers.insert_one(teacher.dict())
    return teacher

@api_router.get("/teachers", response_model=List[Teacher])
async def get_teachers(current_user = Depends(get_current_user)):
    teachers = await db.teachers.find().to_list(length=None)
    return [Teacher(**teacher) for teacher in teachers]

@api_router.get("/teachers/{teacher_id}", response_model=Teacher)
async def get_teacher(teacher_id: str, current_user = Depends(get_current_user)):
    teacher = await db.teachers.find_one({"id": teacher_id})
    if not teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return Teacher(**teacher)

@api_router.put("/teachers/{teacher_id}", response_model=Teacher)
async def update_teacher(teacher_id: str, teacher_data: TeacherCreate, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await db.teachers.update_one({"id": teacher_id}, {"$set": teacher_data.dict()})
    updated_teacher = await db.teachers.find_one({"id": teacher_id})
    if not updated_teacher:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return Teacher(**updated_teacher)

@api_router.delete("/teachers/{teacher_id}")
async def delete_teacher(teacher_id: str, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    result = await db.teachers.delete_one({"id": teacher_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return {"message": "Teacher deleted successfully"}

# Subject Routes
@api_router.post("/subjects", response_model=Subject)
async def create_subject(subject_data: SubjectCreate, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    subject = Subject(**subject_data.dict())
    await db.subjects.insert_one(subject.dict())
    return subject

@api_router.get("/subjects", response_model=List[Subject])
async def get_subjects(current_user = Depends(get_current_user)):
    subjects = await db.subjects.find().to_list(length=None)
    return [Subject(**subject) for subject in subjects]

# Class Routes
@api_router.post("/classes", response_model=Class)
async def create_class(class_data: ClassCreate, current_user = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not authorized")
    
    class_obj = Class(**class_data.dict())
    await db.classes.insert_one(class_obj.dict())
    return class_obj

@api_router.get("/classes", response_model=List[Class])
async def get_classes(current_user = Depends(get_current_user)):
    classes = await db.classes.find().to_list(length=None)
    return [Class(**class_data) for class_data in classes]

# Dashboard Stats
@api_router.get("/dashboard/stats")
async def get_dashboard_stats(current_user = Depends(get_current_user)):
    total_students = await db.students.count_documents({})
    total_teachers = await db.teachers.count_documents({})
    total_classes = await db.classes.count_documents({})
    total_subjects = await db.subjects.count_documents({})
    
    return {
        "total_students": total_students,
        "total_teachers": total_teachers,
        "total_classes": total_classes,
        "total_subjects": total_subjects
    }

# Initialize sample data
@api_router.post("/init-sample-data")
async def init_sample_data():
    # Check if data already exists
    existing_users = await db.users.count_documents({})
    if existing_users > 0:
        return {"message": "Sample data already exists"}
    
    # Create sample admin user
    admin_user = {
        "id": str(uuid.uuid4()),
        "email": "admin@school.com",
        "password": hash_password("admin123"),
        "name": "Administrator",
        "role": "admin",
        "created_at": datetime.now(timezone.utc)
    }
    await db.users.insert_one(admin_user)
    
    # Create sample teachers
    teachers = [
        {
            "id": str(uuid.uuid4()),
            "teacher_id": "TCH001",
            "name": "Sarah Johnson",
            "email": "sarah.johnson@school.com",
            "phone": "+62-812-3456-7890",
            "address": "Jl. Merdeka No. 123, Jakarta",
            "subject_specialization": "Mathematics",
            "qualifications": "S.Pd Mathematics, M.Ed",
            "hire_date": "2020-08-15",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "teacher_id": "TCH002",
            "name": "Ahmad Rahman",
            "email": "ahmad.rahman@school.com",
            "phone": "+62-813-9876-5432",
            "address": "Jl. Sudirman No. 456, Jakarta",
            "subject_specialization": "English Literature",
            "qualifications": "S.S English, M.A Literature",
            "hire_date": "2019-01-20",
            "created_at": datetime.now(timezone.utc)
        }
    ]
    await db.teachers.insert_many(teachers)
    
    # Create sample students
    students = [
        {
            "id": str(uuid.uuid4()),
            "student_id": "STD001",
            "name": "Andi Pratama",
            "email": "andi.pratama@student.com",
            "phone": "+62-856-1234-5678",
            "address": "Jl. Kebon Jeruk No. 789, Jakarta",
            "date_of_birth": "2008-03-15",
            "guardian_name": "Budi Pratama",
            "guardian_phone": "+62-821-1111-2222",
            "created_at": datetime.now(timezone.utc)
        },
        {
            "id": str(uuid.uuid4()),
            "student_id": "STD002",
            "name": "Sari Dewi",
            "email": "sari.dewi@student.com",
            "phone": "+62-857-8765-4321",
            "address": "Jl. Menteng No. 321, Jakarta",
            "date_of_birth": "2008-07-22",
            "guardian_name": "Indra Dewi",
            "guardian_phone": "+62-822-3333-4444",
            "created_at": datetime.now(timezone.utc)
        }
    ]
    await db.students.insert_many(students)
    
    return {"message": "Sample data initialized successfully"}

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()