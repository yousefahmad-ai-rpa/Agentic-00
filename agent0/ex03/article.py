"""
article.py
----------
التمرين 03 — الصفحة الأولى

يقوم هذا البرنامج بما يلي:
  1. تحميل مفتاح API الخاص بك من ملف .env
  2. إرسال طلبين إلى API، أحدهما للنسخة الجادة والآخر للنسخة الساخرة
  3. إدراج النتيجتين في index.html لعرضهما جنبًا إلى جنب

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
# القيمة أكبر من التمرين ex02 لأننا نحتاج إلى مقالات كاملة.
MAX_TOKENS = 1200

# إعدادات إخراج HTML
HTML_OUTPUT_FILE      = "index.html"
PLACEHOLDER_SERIOUS   = "<!-- AI_OUTPUT_SERIOUS -->"
PLACEHOLDER_SATIRICAL = "<!-- AI_OUTPUT_SATIRICAL -->"

# يعرض هذا القالب نسختي المقال جنبًا إلى جنب.
# عدّل هذا القسم فقط إذا أردت تغيير تخطيط الصفحة.
HTML_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
    <!-- تحديد ترميز الصفحة لدعم الأحرف العربية وغيرها. -->
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Newsroom — Front Page</title>
    <!-- ربط الصفحة بملف التنسيقات. -->
    <link rel="stylesheet" href="style.css">
    <!-- تنسيقات عرض المقالين على الشاشات المختلفة. -->
    <style>
        .editions-grid {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 2rem;
            max-width: 1200px;
            margin: 2rem auto;
            padding: 0 1rem;
        }
        .edition-label {
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            color: #888;
            margin-bottom: 0.5rem;
        }
        @media (max-width: 768px) {
            .editions-grid { grid-template-columns: 1fr; }
        }
    </style>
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

    <!-- عرض نسختي الخبر جنبًا إلى جنب على الشاشات الكبيرة. -->
    <div class="editions-grid">

        <!-- النسخة الجادة من الخبر. -->
        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">Breaking News</span>
                <span class="article-date" id="article-date-serious"></span>
            </div>
            <p class="edition-label">Serious Edition</p>
            <div class="article-body">
                <!-- AI_OUTPUT_SERIOUS -->
            </div>
        </article>

        <!-- النسخة الساخرة من الخبر. -->
        <article class="article-card">
            <div class="article-meta">
                <span class="article-section">Satirical Section</span>
                <span class="article-date" id="article-date-satirical"></span>
            </div>
            <p class="edition-label">Satirical Edition</p>
            <div class="article-body">
                <!-- AI_OUTPUT_SATIRICAL -->
            </div>
        </article>

    </div>

    <!-- تذييل الصفحة ومعلومات التمرين. -->
    <footer class="site-footer">
        <p>Agentic 0x0 &mdash; Hello, World! &mdash; Discovery Piscine AI</p>
    </footer>

    <!-- عرض تاريخ اليوم تلقائيًا باستخدام JavaScript. -->
    <script>
        const opts = { weekday: "long", year: "numeric", month: "long", day: "numeric" };
        const dateStr = new Date().toLocaleDateString("en-GB", opts);
        document.getElementById("article-date-serious").textContent   = dateStr;
        document.getElementById("article-date-satirical").textContent = dateStr;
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

def inject_into_html(content: str, placeholder: str, html_file: str = HTML_OUTPUT_FILE) -> None:
    """
    استبدال العلامة المحددة في html_file بالمحتوى المنسق.
    تحويل كل سطر غير فارغ إلى عنصر <p>، والأسطر الفارغة إلى عناصر <br>.
    قراءة الملف الموجود في كل مرة لاستبدال العلامتين بالتتابع.
    """
    with open(html_file, "r", encoding="utf-8") as f:
        html = f.read()

    formatted = "\n".join(
        f"            <p>{escape(line.strip())}</p>" if line.strip() else "            <br>"
        for line in content.split("\n")
    )

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(html.replace(placeholder, formatted))

    print(f"  Result injected into '{html_file}'.")
    print()


# قسم التعليمات المخصص للتمرين

# حدّد شخصية الصحفية وأسلوب الكتابة.
SYSTEM_PROMPT = 'You are Lina Haddad, a technology journalist covering practical coding and digital skills for Amman Code Desk. Write in a clear, precise, curious and grounded style. You explain how learners troubleshoot everyday software problems. Write for beginner programmers. Attribute quotations accurately and use only the facts supplied.'

# أرسل تفاصيل الحدث واطلب النسخة الجدية الكاملة.
USER_PROMPT_SERIOUS = 'Write a straight English news article for Amman Code Desk. Use a concrete headline, a factual lead, and a clear explanation of the two errors. Use only these facts. A learner preparing a 42 Amman Python submission asked for one Windows command to create five annotated scripts. They pasted a CMD command into PowerShell, which did not recognize the py launcher and rejected the caret continuation marker. A PowerShell-only file-creation block was provided afterward. The learner later requested a GitHub README and individual run commands. Put a title on the first line, then a two- or three-sentence introduction and three or four short body paragraphs. Close with this quotation exactly, introduced naturally as an English translation of the learner’s remark: "I don’t want to download build.py. I just want a CMD command." Preserve the sequence and avoid assumptions about whether the follow-up command ran successfully. Return plain text with blank lines between sections. Do not add Markdown, HTML, JSON, labels, or commentary.'

# أرسل نفس الحقائق واطلب نسخة بسخرية هادئة.
USER_PROMPT_SATIRICAL = 'Write a dry, deadpan satirical English article for Amman Code Desk. Aim the irony at Windows shell syntax and the failed launcher. Treat the learner respectfully and preserve the facts. Use only these facts. A learner preparing a 42 Amman Python submission asked for one Windows command to create five annotated scripts. They pasted a CMD command into PowerShell, which did not recognize the py launcher and rejected the caret continuation marker. A PowerShell-only file-creation block was provided afterward. The learner later requested a GitHub README and individual run commands. Put a title on the first line, then a two- or three-sentence introduction and three or four short body paragraphs. Close with this quotation exactly, introduced naturally as an English translation of the learner’s remark: "I don’t want to download build.py. I just want a CMD command." Preserve the sequence and avoid assumptions about whether the follow-up command ran successfully. Return plain text with blank lines between sections. Do not add Markdown, HTML, JSON, labels, or commentary.'


# ============================================================
# تشغيل البرنامج
# ============================================================

if __name__ == "__main__":
    load_env()
    get_api_key()

    # إعادة إنشاء index.html من القالب دائمًا قبل إدراج المحتوى.
    # يضمن ذلك وجود العلامتين حتى عند إعادة تشغيل البرنامج.
    with open(HTML_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(HTML_TEMPLATE)

    print()
    print("  === Generating serious version (call 1 of 2) ===")
    serious_result = call_ai(SYSTEM_PROMPT, USER_PROMPT_SERIOUS)
    inject_into_html(serious_result, PLACEHOLDER_SERIOUS)

    print()
    print("  === Generating satirical version (call 2 of 2) ===")
    satirical_result = call_ai(SYSTEM_PROMPT, USER_PROMPT_SATIRICAL)
    inject_into_html(satirical_result, PLACEHOLDER_SATIRICAL)

    print()
    print(f"  Both versions injected. Open '{HTML_OUTPUT_FILE}' in your browser.")
    print()
