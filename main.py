from fastapi import FastAPI, Request, Query
from fastapi.middleware.cors import CORSMiddleware
import uuid
import time

app = FastAPI()

# ---- CHANGE THIS to your logged-in email address ----
MY_EMAIL = "24f1002607@ds.study.iitm.ac.in"

# The ONE website allowed to call this API from a browser page.
ALLOWED_ORIGIN = "https://dash-izjr2i.example.com"

# --- CORS bouncer ---
# Because we pass an exact origin (not "*"), FastAPI only sends the
# Access-Control-Allow-Origin header back when the request's Origin
# matches EXACTLY. Any other website gets no header = rejected.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[ALLOWED_ORIGIN],   # the guest list (exactly one name)
    allow_methods=["*"],              # methods are allowed to be open
    allow_headers=["*"],              # request headers can be open
)

# --- The "stamp every response" middleware ---
# This is added AFTER CORS, which makes it the OUTERMOST layer, so it
# runs on every single response (including the preflight OPTIONS ones).
@app.middleware("http")
async def add_stamps(request: Request, call_next):
    start = time.perf_counter()          # start the stopwatch
    response = await call_next(request)  # let the rest of the app do its thing
    duration = time.perf_counter() - start  # stop the stopwatch
    response.headers["X-Request-ID"] = str(uuid.uuid4())   # unique id
    response.headers["X-Process-Time"] = f"{duration:.6f}"  # e.g. 0.001234
    return response


# --- The actual endpoint ---
@app.get("/stats")
def stats(values: str = Query(...)):
    # "1,2,3" -> [1, 2, 3]  (also survives stray spaces)
    nums = [int(x) for x in values.split(",") if x.strip() != ""]
    count = len(nums)
    total = sum(nums)
    return {
        "email": MY_EMAIL,
        "count": count,
        "sum": total,
        "min": min(nums),
        "max": max(nums),
        "mean": total / count,   # true average; grader allows +/- 0.01
    }
