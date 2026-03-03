import requests
import base64
import json
import sys


# ==============================
# CONFIG
# ==============================
BASE_URL = "http://localhost:8080"   # change to Render URL when deployed
SECRET_KEY = "DEMO_XOR_SECRET_1337"  # must match AndroidManifest
ENDPOINT = "/flag"
# ==============================


def xor_bytes(data: bytes, key: bytes) -> bytes:
    out = bytearray(len(data))
    klen = len(key)
    for i in range(len(data)):
        out[i] = data[i] ^ key[i % klen]
    return bytes(out)


def decrypt_payload(payload_b64: str, secret_key: str) -> str:
    cipher = base64.b64decode(payload_b64)
    plain = xor_bytes(cipher, secret_key.encode())
    return plain.decode("utf-8")


def main():
    try:
        url = BASE_URL.rstrip("/") + ENDPOINT
        print(f"[+] Requesting: {url}")

        r = requests.get(url)
        r.raise_for_status()

        data = r.json()

        if "payload" not in data:
            print("[-] No payload field found!")
            sys.exit(1)

        print("[+] Encrypted payload received.")
        decrypted_json = decrypt_payload(data["payload"], SECRET_KEY)

        print("\n[+] Decrypted JSON:")
        print(decrypted_json)

        parsed = json.loads(decrypted_json)

        flag2 = parsed.get("result", {}).get("flag2")
        if flag2:
            print(f"\n🚩 FLAG2: {flag2}")
        else:
            print("[-] flag2 not found in response.")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
