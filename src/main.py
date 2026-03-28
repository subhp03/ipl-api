from fastapi import FastAPI
from scraper import fetch_ipl_score

app = FastAPI()

@app.get("/live")
def live_score():
    return fetch_ipl_score()