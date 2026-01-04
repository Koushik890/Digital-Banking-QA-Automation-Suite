"""
MockBank API - Main Application

A simulated digital banking API for QA automation testing.
"""

from datetime import datetime, timedelta
from typing import Optional
import sqlite3
import os

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from jose import JWTError, jwt
from passlib.context import CryptContext

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "mockbank-secret-key-for-testing-only")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30
DATABASE_PATH = os.getenv("DATABASE_PATH", "mockbank/database/mockbank.db")

# Initialize FastAPI app
app = FastAPI(
    title="MockBank API",
    description="A simulated digital banking API for QA testing",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security
security = HTTPBearer()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ============== Pydantic Models ==============

class UserRegister(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=6)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')

class UserLogin(BaseModel):
    username: str
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserResponse(BaseModel):
    id: int
    username: str
    email: str
    balance: float
    created_at: str

class BeneficiaryCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    account_number: str = Field(..., min_length=10, max_length=20)
    bank_code: str = Field(..., min_length=4, max_length=11)

class BeneficiaryResponse(BaseModel):
    id: int
    user_id: int
    name: str
    account_number: str
    bank_code: str
    created_at: str

class TransferCreate(BaseModel):
    beneficiary_id: int
    amount: float = Field(..., gt=0, le=1000000)
    description: Optional[str] = None

class TransferResponse(BaseModel):
    id: int
    from_user_id: int
    beneficiary_id: int
    amount: float
    status: str
    description: Optional[str]
    created_at: str

class TransactionResponse(BaseModel):
    id: int
    user_id: int
    type: str
    amount: float
    description: str
    balance_after: float
    created_at: str

# ============== Database Helpers ==============

def get_db():
    """Get database connection."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initialize database with schema."""
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()
    
    # Create tables
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            balance REAL DEFAULT 10000.00,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        
        CREATE TABLE IF NOT EXISTS beneficiaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            account_number TEXT NOT NULL,
            bank_code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE(user_id, account_number)
        );
        
        CREATE TABLE IF NOT EXISTS transfers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user_id INTEGER NOT NULL,
            beneficiary_id INTEGER NOT NULL,
            amount REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (from_user_id) REFERENCES users(id),
            FOREIGN KEY (beneficiary_id) REFERENCES beneficiaries(id)
        );
        
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            type TEXT NOT NULL,
            amount REAL NOT NULL,
            description TEXT,
            balance_after REAL NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        );
        
        CREATE INDEX IF NOT EXISTS idx_beneficiaries_user_id ON beneficiaries(user_id);
        CREATE INDEX IF NOT EXISTS idx_transfers_user_id ON transfers(from_user_id);
        CREATE INDEX IF NOT EXISTS idx_transactions_user_id ON transactions(user_id);
    """)
    
    conn.commit()
    conn.close()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    init_db()

# ============== Auth Helpers ==============

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: sqlite3.Connection = Depends(get_db)
) -> dict:
    """Validate JWT token and return current user."""
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    
    return dict(user)

# ============== Auth Endpoints ==============

@app.post("/auth/register", response_model=UserResponse, status_code=201)
def register(user: UserRegister, db: sqlite3.Connection = Depends(get_db)):
    """Register a new user."""
    cursor = db.cursor()
    
    # Check if username exists
    cursor.execute("SELECT id FROM users WHERE username = ?", (user.username,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Username already registered")
    
    # Check if email exists
    cursor.execute("SELECT id FROM users WHERE email = ?", (user.email,))
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    password_hash = get_password_hash(user.password)
    cursor.execute(
        "INSERT INTO users (username, password_hash, email) VALUES (?, ?, ?)",
        (user.username, password_hash, user.email)
    )
    db.commit()
    
    cursor.execute("SELECT * FROM users WHERE id = ?", (cursor.lastrowid,))
    new_user = dict(cursor.fetchone())
    
    return UserResponse(
        id=new_user["id"],
        username=new_user["username"],
        email=new_user["email"],
        balance=new_user["balance"],
        created_at=str(new_user["created_at"])
    )

@app.post("/auth/login", response_model=Token)
def login(credentials: UserLogin, db: sqlite3.Connection = Depends(get_db)):
    """Authenticate user and return JWT token."""
    cursor = db.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (credentials.username,))
    user = cursor.fetchone()
    
    if not user or not verify_password(credentials.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    access_token = create_access_token(data={"sub": user["username"]})
    return Token(access_token=access_token)

@app.get("/auth/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    """Get current user profile."""
    return UserResponse(
        id=current_user["id"],
        username=current_user["username"],
        email=current_user["email"],
        balance=current_user["balance"],
        created_at=str(current_user["created_at"])
    )

# ============== Beneficiary Endpoints ==============

@app.post("/beneficiaries", response_model=BeneficiaryResponse, status_code=201)
def create_beneficiary(
    beneficiary: BeneficiaryCreate,
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """Add a new beneficiary."""
    cursor = db.cursor()
    
    # Check for duplicate
    cursor.execute(
        "SELECT id FROM beneficiaries WHERE user_id = ? AND account_number = ?",
        (current_user["id"], beneficiary.account_number)
    )
    if cursor.fetchone():
        raise HTTPException(status_code=400, detail="Beneficiary with this account already exists")
    
    cursor.execute(
        "INSERT INTO beneficiaries (user_id, name, account_number, bank_code) VALUES (?, ?, ?, ?)",
        (current_user["id"], beneficiary.name, beneficiary.account_number, beneficiary.bank_code)
    )
    db.commit()
    
    cursor.execute("SELECT * FROM beneficiaries WHERE id = ?", (cursor.lastrowid,))
    new_beneficiary = dict(cursor.fetchone())
    
    return BeneficiaryResponse(
        id=new_beneficiary["id"],
        user_id=new_beneficiary["user_id"],
        name=new_beneficiary["name"],
        account_number=new_beneficiary["account_number"],
        bank_code=new_beneficiary["bank_code"],
        created_at=str(new_beneficiary["created_at"])
    )

@app.get("/beneficiaries", response_model=list[BeneficiaryResponse])
def list_beneficiaries(
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """List all beneficiaries for current user."""
    cursor = db.cursor()
    cursor.execute("SELECT * FROM beneficiaries WHERE user_id = ?", (current_user["id"],))
    beneficiaries = cursor.fetchall()
    
    return [
        BeneficiaryResponse(
            id=b["id"],
            user_id=b["user_id"],
            name=b["name"],
            account_number=b["account_number"],
            bank_code=b["bank_code"],
            created_at=str(b["created_at"])
        )
        for b in beneficiaries
    ]

@app.delete("/beneficiaries/{beneficiary_id}", status_code=204)
def delete_beneficiary(
    beneficiary_id: int,
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """Delete a beneficiary."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT id FROM beneficiaries WHERE id = ? AND user_id = ?",
        (beneficiary_id, current_user["id"])
    )
    if not cursor.fetchone():
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    
    cursor.execute("DELETE FROM beneficiaries WHERE id = ?", (beneficiary_id,))
    db.commit()

# ============== Transfer Endpoints ==============

@app.post("/transfers", response_model=TransferResponse, status_code=201)
def create_transfer(
    transfer: TransferCreate,
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """Initiate a funds transfer."""
    cursor = db.cursor()
    
    # Validate beneficiary
    cursor.execute(
        "SELECT * FROM beneficiaries WHERE id = ? AND user_id = ?",
        (transfer.beneficiary_id, current_user["id"])
    )
    beneficiary = cursor.fetchone()
    if not beneficiary:
        raise HTTPException(status_code=404, detail="Beneficiary not found")
    
    # Check balance
    if current_user["balance"] < transfer.amount:
        raise HTTPException(status_code=400, detail="Insufficient balance")
    
    # Create transfer record
    description = transfer.description or f"Transfer to {beneficiary['name']}"
    cursor.execute(
        "INSERT INTO transfers (from_user_id, beneficiary_id, amount, status, description) VALUES (?, ?, ?, ?, ?)",
        (current_user["id"], transfer.beneficiary_id, transfer.amount, "completed", description)
    )
    transfer_id = cursor.lastrowid
    
    # Update user balance
    new_balance = current_user["balance"] - transfer.amount
    cursor.execute("UPDATE users SET balance = ? WHERE id = ?", (new_balance, current_user["id"]))
    
    # Create transaction record
    cursor.execute(
        "INSERT INTO transactions (user_id, type, amount, description, balance_after) VALUES (?, ?, ?, ?, ?)",
        (current_user["id"], "debit", transfer.amount, description, new_balance)
    )
    
    db.commit()
    
    # Update transfer status
    cursor.execute("UPDATE transfers SET status = 'completed' WHERE id = ?", (transfer_id,))
    db.commit()
    
    cursor.execute("SELECT * FROM transfers WHERE id = ?", (transfer_id,))
    new_transfer = dict(cursor.fetchone())
    
    return TransferResponse(
        id=new_transfer["id"],
        from_user_id=new_transfer["from_user_id"],
        beneficiary_id=new_transfer["beneficiary_id"],
        amount=new_transfer["amount"],
        status=new_transfer["status"],
        description=new_transfer["description"],
        created_at=str(new_transfer["created_at"])
    )

@app.get("/transfers", response_model=list[TransferResponse])
def list_transfers(
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db)
):
    """List all transfers for current user."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM transfers WHERE from_user_id = ? ORDER BY created_at DESC",
        (current_user["id"],)
    )
    transfers = cursor.fetchall()
    
    return [
        TransferResponse(
            id=t["id"],
            from_user_id=t["from_user_id"],
            beneficiary_id=t["beneficiary_id"],
            amount=t["amount"],
            status=t["status"],
            description=t["description"],
            created_at=str(t["created_at"])
        )
        for t in transfers
    ]

# ============== Transaction Endpoints ==============

@app.get("/transactions", response_model=list[TransactionResponse])
def list_transactions(
    current_user: dict = Depends(get_current_user),
    db: sqlite3.Connection = Depends(get_db),
    limit: int = 50
):
    """List transactions for current user."""
    cursor = db.cursor()
    cursor.execute(
        "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT ?",
        (current_user["id"], limit)
    )
    transactions = cursor.fetchall()
    
    return [
        TransactionResponse(
            id=t["id"],
            user_id=t["user_id"],
            type=t["type"],
            amount=t["amount"],
            description=t["description"],
            balance_after=t["balance_after"],
            created_at=str(t["created_at"])
        )
        for t in transactions
    ]

# ============== Health Check ==============

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "mockbank-api"}
