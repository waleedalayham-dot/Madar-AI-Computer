import os
import sys
import json
import urllib.request
import urllib.parse
import urllib.error

MODELS = ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]

def ask_gemini(prompt: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("مفتاح GEMINI_API_KEY غير موجود في Secrets")

    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    data = json.dumps(payload).encode("utf-8")

    for model in MODELS:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.0-flash:generateContent?key={urllib.parse.quote(api_key)}"
        )
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            err_body = e.read().decode("utf-8", errors="ignore")
            raise RuntimeError(f"HTTP {e.code} مع {model}: {err_body}")

    raise RuntimeError("لم يتم العثور على نموذج متاح (404) لجميع الأسماء المجربة.")

if __name__ == "__main__":
    user_prompt = sys.argv[1] if len(sys.argv) > 1 else "مرحباً، اختبر عمل البيئة السحابية على Linux."
    reply = ask_gemini(user_prompt)
    print("=== رد الذكاء الاصطناعي ===")
    print(reply)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(reply)
