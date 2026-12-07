import os
import urllib.request
import urllib.parse
import json
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Cloud AI Web Server")

class ChatRequest(BaseModel):
    prompt: str

HTML_PAGE = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>سيرفر الذكاء الاصطناعي السحابي</title>
  <style>
    body {
      font-family: system-ui, -apple-system, sans-serif;
      background: #0b1120;
      color: #f8fafc;
      margin: 0;
      padding: 20px;
      display: flex;
      justify-content: center;
    }
    .container {
      width: 100%;
      max-width: 740px;
      background: #1e293b;
      border-radius: 14px;
      padding: 20px;
      box-shadow: 0 12px 32px rgba(0,0,0,0.4);
    }
    h1 {
      margin: 0 0 14px 0;
      font-size: 1.3rem;
    }
    #chat {
      height: 360px;
      overflow-y: auto;
      background: #0b1120;
      border-radius: 10px;
      padding: 14px;
      margin-bottom: 14px;
      white-space: pre-wrap;
      line-height: 1.65;
    }
    .user { color: #38bdf8; font-weight: 600; margin-bottom: 8px; }
    .ai { color: #e2e8f0; margin-bottom: 14px; border-bottom: 1px solid #1e293b; padding-bottom: 10px; }
    form { display: flex; gap: 10px; }
    input {
      flex: 1;
      padding: 12px;
      border-radius: 8px;
      border: 1px solid #334155;
      background: #0b1120;
      color: #fff;
      font-size: 1rem;
    }
    button {
      padding: 12px 22px;
      border: none;
      border-radius: 8px;
      background: #2563eb;
      color: #fff;
      font-size: 1rem;
      cursor: pointer;
    }
    button:disabled { opacity: 0.6; cursor: not-allowed; }
  </style>
</head>
<body>
  <div class="container">
    <h1>موقعي السحابي مع Gemini</h1>
    <div id="chat">جاهز! اكتب رسالتك بالأسفل للتحدث مع الذكاء الاصطناعي.</div>
    <form id="form">
      <input id="input" type="text" placeholder="اكتب سؤالك هنا..." required />
      <button id="btn" type="submit">إرسال</button>
    </form>
  </div>

  <script>
    const form = document.getElementById("form");
    const input = document.getElementById("input");
    const btn = document.getElementById("btn");
    const chat = document.getElementById("chat");

    function addMsg(cls, text) {
      const el = document.createElement("div");
      el.className = cls;
      el.textContent = text;
      chat.appendChild(el);
      chat.scrollTop = chat.scrollHeight;
    }

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const prompt = input.value.trim();
      if (!prompt) return;

      addMsg("user", "أنت: " + prompt);
      input.value = "";
      btn.disabled = true;
      btn.textContent = "جاري التفكير...";

      try {
        const res = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ prompt })
        });
        const data = await res.json();
        if (!res.ok) {
          addMsg("ai", "خطأ: " + (data.detail || "فشل الطلب"));
        } else {
          addMsg("ai", "الذكاء الاصطناعي:\\n" + data.reply);
        }
      } catch (err) {
        addMsg("ai", "خطأ في الاتصال: " + err.message);
      } finally {
        btn.disabled = false;
        btn.textContent = "إرسال";
      }
    });
  </script>
</body>
</html>
"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.post("/api/chat")
def chat_with_gemini(req: ChatRequest):
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=500, detail="مفتاح GEMINI_API_KEY غير مضبوط في متغيرات البيئة.")

    url = (
        "https://generativelanguage.googleapis.com/v1beta/models/"
        f"gemini-2.5-flash:generateContent?key={urllib.parse.quote(api_key)}"
    )

    payload = {
        "contents": [
            {
                "parts": [{"text": req.prompt}]
            }
        ]
    }

    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.loads(response.read().decode("utf-8"))
            candidates = result.get("candidates", [])
            parts = candidates[0].get("content", {}).get("parts", []) if candidates else []
            reply = parts[0].get("text", "لم يتم استلام رد.") if parts else "لم يتم استلام رد."
            return {"reply": reply}
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        raise HTTPException(status_code=e.code, detail=f"خطأ من Gemini API: {err_body}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"خطأ في الخادم: {str(e)}")
