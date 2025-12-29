from fastapi import FastAPI
from app.services.supabase import supabase

app = FastAPI(title="NBA Stats API")


@app.get("/")
def root():
    return {"message": "NBA Stats API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# Test Supabase connection
@app.get("/teams")
def get_teams():
    response = supabase.table("teams").select("*").execute()
    return response.data


@app.get("/live-games")
def get_live_games():
    response = supabase.table("live_games").select("*").execute()
    return response.data