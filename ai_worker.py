import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-flash-latest",
]


def post_json(url: str, payload: dict) -> dict:
    data = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def ask_gemini(prompt: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("کلیلی GEMINI_API_KEY بوونی نییە یان بەتاڵە لە Secrets")

    encoded_key = urllib.parse.quote(api_key)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    errors = []

    for model in MODELS:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={encoded_key}"
        )
        for attempt in range(2):
            try:
                result = post_json(url, payload)
                print(f"وەڵام بە سەرکەوتوویی هات لە ڕێگەی مۆدێلی: {model}")
                return result["candidates"][0]["content"]["parts"][0]["text"]
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", errors="ignore")
                errors.append(f"[{model}] HTTP {e.code}: {body}")
                if e.code == 404:
                    break
                if e.code == 503 and attempt == 0:
                    time.sleep(2)
                    continue
                raise RuntimeError("\n".join(errors))

    raise RuntimeError("هەموو مۆدێلەکان سەرکەوتوو نەبوون:\n" + "\n".join(errors))


def main() -> None:
    prompt = sys.argv[1] if len(sys.argv) > 1 else "تۆ کێیت؟"
    reply = ask_gemini(prompt)
    print("=== وەڵامی زیرەکی دەستکرد ===")
    print(reply)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(reply)


if __name__ == "__main__":
    main()
