from fastapi import FastAPI, HTTPException

from monitor import request_checker
from database import save_result, get_history


app = FastAPI(title="CloudPulse")


@app.get("/")
def root():
    return {
        "message": "Welcome to CloudPulse"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


@app.get("/monitor")
def monitor(url: str):

    url = url.strip()

    if not url:
        raise HTTPException(
            status_code=400,
            detail="Please provide a valid URL"
        )

    if "://" not in url:
        url = "https://" + url

    result = request_checker(url)

    if result["message"] == "Invalid or prohibited URL":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    save_result(result)

    return result


@app.get("/history")
def history():
    return get_history()