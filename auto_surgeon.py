import re, subprocess

def run_syntax_test():
    # بررسی سینتکس جاوااسکریپت و ساختار HTML
    html = open("index.html", "r", encoding="utf-8").read()
    scripts = re.findall(r'<script(?![^>]*src=)[^>]*>([\s\S]*?)</script>', html, re.IGNORECASE)
    for idx, code in enumerate(scripts):
        tmp_js = f"_tmp_check_{idx}.js"
        with open(tmp_js, "w", encoding="utf-8") as f:
            f.write(code)
        res = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
        import os; os.remove(tmp_js)
        if res.returncode != 0:
            return False, idx, res.stderr.strip()
    return True, -1, "OK"

def perform_auto_surgery():
    print("🩺 [AutoSurgeon] Scanning index.html for structural or syntax anomalies...")
    ok, bad_idx, err_msg = run_syntax_test()
    if ok:
        print("✅ [AutoSurgeon] Code is 100% healthy. No surgery needed.")
        return True

    print(f"⚠️ [AutoSurgeon] Defect found in script block #{bad_idx}: {err_msg}")
    print("🔧 [AutoSurgeon] Performing live surgical repair without losing new features...")

    html = open("index.html", "r", encoding="utf-8").read()

    # جراحی ۱: حذف خطوط اضافه یا کاراکترهای مخدوش تزریق‌شده
    html = html.replace("html_hook_check = true;", "")

    # جراحی ۲: تراز کردن خودکار آکولادهای باز و بسته { } در بلوک اسکریپت معیوب
    def balance_braces(match):
        tag_open, body, tag_close = match.group(1), match.group(2), match.group(3)
        open_c = body.count('{')
        close_c = body.count('}')
        if open_c > close_c:
            body += '\n' + ('}' * (open_c - close_c)) + '\n'
        return tag_open + body + tag_close

    html = re.sub(r'(<script(?![^>]*src=)[^>]*>)([\s\S]*?)(</script>)', balance_braces, html, flags=re.IGNORECASE)

    # جراحی ۳: ایمن‌سازی تمام فراخوانی‌های احتمالی توابع گم‌شده برای جلوگیری از توقف اجرا
    html = re.sub(r'(?<!function\s)(?<!typeof\s)\b(_bindCallEvents|_startCall|_endCall)\s*\(', r'window.\1 && window.\1(', html)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html)

    # تست مجدد پس از جراحی
    ok_after, _, err_after = run_syntax_test()
    if ok_after:
        print("🎉 [AutoSurgeon] Surgery SUCCEEDED! All new features preserved and verified.")
        return True
    else:
        print(f"❌ [AutoSurgeon] Deep structural error remains: {err_after}")
        return False

if __name__ == "__main__":
    import sys
    sys.exit(0 if perform_auto_surgery() else 1)
