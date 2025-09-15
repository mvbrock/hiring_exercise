import math
import string
import random

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.responses import RedirectResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Behold, the database!
db = {}
reverse_lookup = {}

origins = ["http://localhost:3000"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"], 
    allow_headers=["*"],
)

class URLRequest(BaseModel):
    url: str

URL_BASE = 'http://localhost:5000'
CODE_CHARACTERS = ['a', 'b', 'c', 'd'] #string.ascii_letters + string.digits
INITIAL_CODE_LEN = 1
MAX_GENERATOR_TRIES = 3

def generate_code(length: int) -> (str, bool):
    random_string = ''.join(random.choice(CODE_CHARACTERS) for _ in range(length))
    generator_tries = 0
    code_len_inc = False
    while random_string in db:
        if len(db) > math.pow(length, len(CODE_CHARACTERS)):
            code_len_inc = True
        if generator_tries >= MAX_GENERATOR_TRIES:
            length += 1
        random_string = ''.join(random.choice(CODE_CHARACTERS) for _ in range(length))
        generator_tries += 1
    return random_string, code_len_inc

@app.post("/api/shorten")
def shorten_url(request: URLRequest):
    global INITIAL_CODE_LEN
    if request.url not in reverse_lookup:
        code, inc = generate_code(INITIAL_CODE_LEN)
        if inc:
            INITIAL_CODE_LEN += 1
        reverse_lookup[request.url] = code
        db[code] = request.url
    else:
        code = reverse_lookup[request.url]
    return {"short_code": code, "short_url": f"{URL_BASE}/{code}", "original_url": request.url }

@app.get("/{short_code}")
def redirect(short_code: str):
    if short_code in db:
        return RedirectResponse(url=db[short_code])
    raise HTTPException(status_code=404, detail="Short code not found")
