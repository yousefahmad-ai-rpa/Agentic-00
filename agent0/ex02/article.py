"""
article.py
----------
التمرين 02 — شريط الأخبار

يقوم هذا البرنامج بما يلي:
  1. تحميل مفتاح API الخاص بك من ملف .env
  2. إرسال التعليمات إلى نموذج الذكاء الاصطناعي عبر Groq
  3. إدراج النتيجة في index.html لعرضها في المتصفح

مهمتك هي كتابة التعليمات في الأقسام المحددة أدناه.
لا تعدّل أي جزء آخر إلا إذا كنت تعرف أثر التعديل.

طريقة التشغيل:
    python3 article.py
"""

import os
import sys
from html import escape

import json
import urllib.request
import urllib.error


# ============================================================
# الإعدادات
# ============================================================

GROQ_URL   = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "openai/gpt-oss-120b"

# التحكم في درجة إبداع استجابة الذكاء الاصطناعي.
# القيمة 0.0 لاستجابة متوقعة جدًا، و1.0 لاستجابة أكثر إبداعًا. القيمة 0.7 مناسبة افتراضيًا.
TEMPERATURE = 0.7

# الحد الأقصى لعدد وحدات النص (tokens) في الاستجابة.
# اختر قيمة مناسبة، فالقيم الأعلى تستهلك حصة أكبر من API في كل طلب.
MAX_TOKENS = 800

# إعدادات إخراج HTML
HTML_OUTPUT_FILE = "index.html"
HTML_PLACEHOLDER = "<!-- AI_OUTPUT -->"

# يعيد البرنامج إنشاء index.html من هذا القالب دائمًا، مما يحقق ما يلي:
#   - لا حاجة إلى وجود ملف مسبقًا، فالبرنامج مستقل.
#   - يمكن تشغيل البرنامج عدة مرات مع الحفاظ على العلامة المخصصة للاستبدال.
HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <!-- تحديد ترميز الصفحة لدعم الأحرف العربية وغيرها. -->
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Newsroom</title>
    <!-- ربط الصفحة بملف التنسيقات. -->
    <link rel="stylesheet" href="style.css">
</head>
<body>

    <!-- رأس الصفحة الذي يحتوي على اسم الصحيفة وشعارها. -->
    <header class="site-header">
        <div class="header-inner">
            <p class="publication-label">AI-Generated Press</p>
            <h1 class="publication-name">The Newsroom</h1>
            <p class="publication-tagline">Powered by prompts. Written by you.</p>
        </div>
    </header>

    <!-- القسم الرئيسي لعرض المقال. -->
    <main class="container">
        <article class="article-card">

            <div class="article-meta">
                <span class="article-section">Breaking News</span>
                <span class="article-date" id="article-date"></span>
            </div>

            <!-- مكان عرض محتوى المقال الناتج من برنامج Python. -->
            <div class="article-body">
                <!-- AI_OUTPUT -->
            </div>

        </article>
    </main>

    <!-- تذييل الصفحة ومعلومات التمرين. -->
    <footer class="site-footer">
        <p>Agentic 0x0 &mdash; Hello, World! &mdash; Discovery Piscine AI</p>
    </footer>

    <!-- عرض تاريخ اليوم تلقائيًا باستخدام JavaScript. -->
    <script>
        const dateEl = document.getElementById("article-date");
        if (dateEl) {
            const now = new Date();
            dateEl.textContent = now.toLocaleDateString("en-GB", {
                weekday: "long",
                year: "numeric",
                month: "long",
                day: "numeric"
            });
        }
    </script>

</body>
</html>
"""


# ============================================================
# تحميل ملف .env
# ============================================================

def load_env() -> None:
    """
    قراءة أزواج المفتاح والقيمة من ملف .env وإضافتها إلى متغيرات البيئة os.environ.
    البحث عن ملف .env أولًا في مجلد البرنامج، ثم في المجلد الأب.
    تجاهل الأسطر الفارغة والأسطر التي تبدأ بعلامة #.
    """
    script_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(script_dir)
    candidates = [
        os.path.join(script_dir, ".env"),
        os.path.join(parent_dir, ".env"),
    ]

    filepath = None
    for candidate in candidates:
        if os.path.exists(candidate):
            filepath = candidate
            break

    if filepath is None:
        print()
        print("  [ERROR] .env file not found.")
        print()
        print("  Create a file named '.env' in one of these folders:")
        print(f"    - {script_dir}/")
        print(f"    - {parent_dir}/")
        print()
        print("  Add this line inside it:")
        print()
        print("         GROQ_API_KEY=your_key_here")
        print()
        print("  If you need help setting this up, ask a member of the organisation.")
        print()
        sys.exit(1)

    with open(filepath, "r", encoding="utf-8") as f:
        for line_number, line in enumerate(f, start=1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" not in line:
                print(f"  [WARNING] .env line {line_number} is not a valid key=value pair. Skipping.")
                continue
            key, value = line.split("=", 1)
            os.environ[key.strip()] = value.strip()


# ============================================================
# التحقق من مفتاح API
# ============================================================

def get_api_key() -> str:
    """
    قراءة مفتاح Groq API من متغيرات البيئة والتحقق منه.
    إيقاف البرنامج مع عرض رسالة إرشادية إذا كان المفتاح مفقودًا أو ما زال قيمة مؤقتة.
    """
    key = os.environ.get("GROQ_API_KEY", "").strip()

    if not key:
        print()
        print("  [ERROR] GROQ_API_KEY is not set.")
        print()
        print("  Open the .env file and make sure it contains:")
        print("    GROQ_API_KEY=your_actual_key")
        print()
        print("  Need help? Ask a member of the organisation.")
        print()
        sys.exit(1)

    if key == "your_key_here":
        print()
        print("  [ERROR] You are still using the placeholder API key.")
        print()
        print("  Open the .env file and replace 'your_key_here' with your real key.")
        print()
        print("  To get a free key:")
        print("    1. Go to https://console.groq.com")
        print("    2. Create a free account (no credit card needed).")
        print("    3. Go to 'API Keys' and generate a new key.")
        print()
        sys.exit(1)

    return key


# ============================================================
# إرسال طلب إلى Groq API
# ============================================================

def call_ai(system_prompt: str, user_prompt: str) -> str:
    """
    إرسال التعليمات إلى نموذج الذكاء الاصطناعي عبر Groq وإرجاع الاستجابة كنص.

    المعاملات:
        system_prompt  يحدد دور الذكاء الاصطناعي والقواعد التي يجب أن يتبعها.
                       يُرسل مرة واحدة قبل المحادثة ولا يظهر للمستخدم.
        user_prompt    الطلب الفعلي الذي يحدد ما تريد من الذكاء الاصطناعي كتابته أو تنفيذه.

    القيمة المعادة:
        استجابة الذكاء الاصطناعي كنص عادي.
    """
    api_key = get_api_key()

    payload = json.dumps({
        "model":    GROQ_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt.strip()},
            {"role": "user",   "content": user_prompt.strip()},
        ],
        "temperature": TEMPERATURE,
        "max_completion_tokens": MAX_TOKENS,
        "reasoning_effort": "low",
    }).encode("utf-8")

    req = urllib.request.Request(
        GROQ_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type":  "application/json",
            "User-Agent":    "python-urllib/3",
        },
    )

    print()
    print("  Sending your prompt to the AI...")

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data    = json.loads(resp.read().decode("utf-8"))
            content = data["choices"][0]["message"]["content"].strip()
    except urllib.error.HTTPError as e:
        status = e.code
        body   = e.read().decode("utf-8")

        if status == 401:
            print()
            print("  [ERROR] Authentication failed (HTTP 401).")
            print("  Your API key is invalid or has been revoked.")
            print("  Go to https://console.groq.com and check your key.")
            print()
        elif status == 429:
            print()
            print("  [ERROR] Too many requests too quickly (HTTP 429).")
            print("  Wait 60 seconds and try again.")
            print()
        else:
            print()
            print(f"  [ERROR] Unexpected API response (HTTP {status}).")
            print(f"  Details: {body}")
            print()
            print("  If this keeps happening, ask a member of the organisation for help.")
            print()
        sys.exit(1)
    except OSError:
        print()
        print("  [ERROR] Could not connect to api.groq.com.")
        print("  Check your internet connection and try again.")
        print()
        sys.exit(1)

    print("  Response received.")
    print()

    return content


# ============================================================
# إدراج النتيجة في index.html
# ============================================================

def inject_into_html(content: str, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    إعادة إنشاء index.html من القالب HTML_TEMPLATE وإدراج محتوى الذكاء الاصطناعي.
    تحويل كل سطر غير فارغ إلى عنصر <p>، والأسطر الفارغة إلى عناصر <br>.
    إعادة إنشاء الصفحة من القالب دائمًا للسماح بتشغيل البرنامج عدة مرات.
    """
    formatted = "\n".join(
        f"        <p>{escape(line.strip())}</p>" if line.strip() else "        <br>"
        for line in content.split("\n")
    )

    updated_html = HTML_TEMPLATE.replace(HTML_PLACEHOLDER, formatted)

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(updated_html)

    print(f"  Result injected into '{html_file}'.")
    print(f"  Open '{html_file}' in your browser to see your article.")
    print()


# قسم التعليمات المخصص للتمرين

# حدّد شخصية الصحفية وأسلوب الكتابة.
SYSTEM_PROMPT = 'You are Lina Haddad, a technology journalist covering practical coding and digital skills for Amman Code Desk. Write in a clear, precise, curious and grounded style. You explain how learners troubleshoot everyday software problems. Write for beginner programmers. Attribute quotations accurately and use only the facts supplied.'

# أرسل تفاصيل الحدث واطلب العنوان والمقدمة.
USER_PROMPT = 'Write a specific English news headline and a three-sentence introduction about this event. A learner preparing a 42 Amman Python submission asked for one Windows command to create five annotated scripts. They pasted a CMD command into PowerShell, which did not recognize the py launcher and rejected the caret continuation marker. A PowerShell-only file-creation block was provided afterward. The learner later requested a GitHub README and individual run commands. Put the headline on the first line and the introduction in one paragraph. Use only the supplied facts. Return plain text without Markdown, HTML, JSON, labels, or commentary.'


# ============================================================
# تشغيل البرنامج
# ============================================================

if __name__ == "__main__":
    load_env()
    result = call_ai(SYSTEM_PROMPT, USER_PROMPT)
    inject_into_html(result)
