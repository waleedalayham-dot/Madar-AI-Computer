import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-flash-latest",
    "gemini-2.5-pro",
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
        raise RuntimeError("مفتاح GEMINI_API_KEY فارغ أو غير موجود في Secrets")

    encoded_key = urllib.parse.quote(api_key)
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    errors = []

    for model in MODELS:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={encoded_key}"
        )
        try:
            result = post_json(url, payload)
            print(f"تم الرد بنجاح عبر النموذج: {model}")
            return result["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            errors.append(f"[{model}] HTTP {e.code}: {body}")
            if e.code == 404:
                continue
            raise RuntimeError("\n".join(errors))

    raise RuntimeError("فشلت كل النماذج (404):\n" + "\n".join(errors))


def main() -> None:
    prompt = sys.argv[1] if len(sys.argv) > 1 else "من أنت؟"
    reply = ask_gemini(prompt)
    print("=== رد الذكاء الاصطناعي ===")
    print(reply)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(reply)


if __name__ == "__main__":
    main()
