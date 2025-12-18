from fastapi import FastAPI

app = FastAPI(title="NutriAI API")

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.get("/")
def read_root():
    return {"message": "Welcome to NutriAI API"}
