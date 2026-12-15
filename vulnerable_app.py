from fastapi import FastAPI

app = FastAPI(title="One Number Away")

@app.get("/")
def home():
    return {"message": "Invoice app is running"}

