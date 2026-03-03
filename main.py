import os
import base64
import json
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from typing import Dict, Any

app = FastAPI(title="CTF Quote Server (No Validation)")

# Set these on Render as Environment Variables
SECRET_KEY = os.environ.get("SECRET_KEY", "DEMO_XOR_SECRET_1337")
FLAG2 = os.environ.get("FLAG2", "DEMO{FLAG2_X0r_E2EE_1s_V3ry_3asy}")

QUOTES = [
    "Small steps every day.",
    "Make it work, then make it better.",
    "Focus on progress, not perfection.",
    "Simplicity is a superpower.",
]


def xor_bytes(data: bytes, key: bytes) -> bytes:
    out = bytearray(len(data))
    klen = len(key)
    for i in range(len(data)):
        out[i] = data[i] ^ key[i % klen]
    return bytes(out)


def encrypt_json_to_payload(obj: Dict[str, Any], secret_key: str) -> str:
    # Stable JSON makes it easier to reproduce during solves
    plain_json = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    cipher = xor_bytes(plain_json.encode("utf-8"), secret_key.encode("utf-8"))
    return base64.b64encode(cipher).decode("utf-8")


def encrypted_envelope(obj: Dict[str, Any]) -> JSONResponse:
    return JSONResponse(
        status_code=200,
        content={"payload": encrypt_json_to_payload(obj, SECRET_KEY)},
    )


@app.get("/health")
def health():
    # Keep health plaintext for Render checks
    return {"ok": True}


@app.get("/")
def root():
    # Optional: encrypted "welcome" message
    return encrypted_envelope(
        {
            "success": True,
            "message": "Quote of the Day API",
            "result": {"hint": "Try /quote and /flag"},
        }
    )


@app.get("/quote")
def quote():
    # Simple deterministic quote (or random if you want)
    idx = int(os.environ.get("QUOTE_IDX", "0")) % len(QUOTES)
    return encrypted_envelope(
        {
            "success": True,
            "message": "Enjoy your quote",
            "result": {"quote": QUOTES[idx]},
        }
    )


@app.get("/flag")
def flag():
    return encrypted_envelope(
        {
            "success": True,
            "message": "Access granted",
            "result": {"flag2": FLAG2},
        }
    )
