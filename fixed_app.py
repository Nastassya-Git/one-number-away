"""Fixed invoice API: every invoice route checks ownership."""
import secrets

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

app = FastAPI(title="One Number Away (fixed)")
oauth2 = OAuth2PasswordBearer(tokenUrl="login")

# Fake demo data. A real app would hash passwords and use a database.
USERS = {"alice": "alice-demo", "bob": "bob-demo"}
INVOICES = {
    1: {"id": 1, "owner": "alice", "item": "Laptop", "amount": 4200},
    2: {"id": 2, "owner": "alice", "item": "Office chair", "amount": 850},
    3: {"id": 3, "owner": "alice", "item": "Legal advice", "amount": 6000},
    4: {"id": 4, "owner": "bob", "item": "Headphones", "amount": 300},
    5: {"id": 5, "owner": "bob", "item": "Desk lamp", "amount": 120},
    6: {"id": 6, "owner": "bob", "item": "Keyboard", "amount": 450},
}
SESSIONS = {}  # token -> username


def current_user(token: str = Depends(oauth2)):
    """Answers: who is logged in?"""
    if token not in SESSIONS:
        raise HTTPException(status_code=401, detail="Please log in")
    return SESSIONS[token]


def get_own_invoice(invoice_id: int, user: str = Depends(current_user)):
    """Answers: does this invoice belong to the person logged in?"""
    invoice = INVOICES.get(invoice_id)
    if invoice is None or invoice["owner"] != user:  # <-- THE FIX
        raise HTTPException(status_code=404, detail="Invoice not found")
    return invoice


@app.get("/")
def home():
    return {"message": "Invoice app is running"}


@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):
    if USERS.get(form.username) != form.password:
        raise HTTPException(status_code=401, detail="Wrong username or password")
    token = secrets.token_urlsafe(32)
    SESSIONS[token] = form.username
    return {"access_token": token, "token_type": "bearer"}


@app.get("/invoices")
def list_invoices(user: str = Depends(current_user)):
    return [inv for inv in INVOICES.values() if inv["owner"] == user]


@app.get("/invoices/{invoice_id}")
def view_invoice(invoice: dict = Depends(get_own_invoice)):
    return invoice


@app.put("/invoices/{invoice_id}")
def edit_invoice(amount: int, invoice: dict = Depends(get_own_invoice)):
    invoice["amount"] = amount
    return invoice


@app.delete("/invoices/{invoice_id}")
def delete_invoice(invoice: dict = Depends(get_own_invoice)):
    del INVOICES[invoice["id"]]
    return {"message": f"Invoice {invoice['id']} deleted"}