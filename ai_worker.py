import os
import sys
import json
import urllib.request
import urllib.parse
import urllib.error


def get_available_models(api_key: str) -> list[str]:
    list_url = (
        "https://generativelanguage.googleapis.com/v1beta/models"
        f"?key={urllib.parse.quote(api_key)}"
    )
    req = urllib.request.Request(list_url, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    models = []
    for m in data.get("models", []):
        methods = m.get("supportedGenerationMethods", [])
        if "generateContent" in methods:
            name = m.get("name", "")
            if name.startswith("models/"):
                name = name[len("models/"):]
            if name:
                models.append(name)

    # ترتيب النماذج المفضلة أولاً إن وُجدت
    preferred = [
        "gemini-2.5-flash",
        "gemini-2.0-flash",
        "gemini-flash-latest",
        "gemini-2.5-pro",
    ]
    ordered = [p for p in preferred if p in models]
    for m in models:
        if m not in ordered:
            ordered.append(m)
    return ordered


def ask_gemini(prompt: str) -> str:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("مفتاح GEMINI_API_KEY غير موجود في Secrets")

    candidates = get_available_models(api_key)
    print("النماذج المتاحة للمفتاح:", candidates)

    if not candidates:
        raise RuntimeError("لا توجد نماذج تدعم generateContent لهذا المفتاح.")

    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    data = json.dumps(payload).encode("utf-8")

    last_err = None
    for model in candidates:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={urllib.parse.quote(api_key)}"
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
                print("النموذج المستخدم:", model)
                return result["candidates"][0]["content"]["parts"][0]["text"]
        except urllib.error.HTTPError as e:
            err_body = e.read().decode("utf-8", errors="ignore")
            last_err = f"HTTP {e.code} مع {model}: {err_body}"
            continue

    raise RuntimeError(last_err or "فشل الاتصال بجميع النماذج المتاحة.")


if __name__ == "__main__":
    user_prompt = (
        sys.argv[1]
        if len(sys.argv) > 1
        else "مرحباً، اختبر عمل البيئة السحابية على Linux."
    )
    reply = ask_gemini(user_prompt)
    print("=== رد الذكاء الاصطناعي ===")
    print(reply)
    with open("output.txt", "w", encoding="utf-8") as f:
        f.write(reply)
