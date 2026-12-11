import json
import zlib
import base64
import hashlib
from cryptography.fernet import Fernet, InvalidToken


# کلید ثابت پروژه (برای اشتراک‌گذاری بین کاربران)
# در نسخه واقعی باید از سرور یا کلید کاربر باشد
_APP_SECRET = b"FastMoon-Exam-Sharing-Key-v1-2024"


def _derive_key():
    """کلید Fernet از secret ثابت می‌سازد"""
    digest = hashlib.sha256(_APP_SECRET).digest()
    return base64.urlsafe_b64encode(digest)


def encode_exam(title, description, duration, questions, encrypt=True):
    """کد اشتراک‌گذاری می‌سازد؛ در حالت encrypt پاسخ‌ها رمز می‌شوند"""
    if encrypt:
        # جدا کردن پاسخ‌های صحیح
        clean_qs = []
        answers = []
        for q in questions:
            clean_qs.append({
                "text": q["text"], "a": q["a"], "b": q["b"],
                "c": q["c"], "d": q["d"],
            })
            answers.append(q["correct"])
        ans_blob = json.dumps(answers, separators=(",", ":")).encode()
        enc_ans = Fernet(_derive_key()).encrypt(ans_blob)
        payload = {
            "v": 2, "enc": True,
            "title": title, "desc": description, "dur": duration,
            "qs": clean_qs,
            "ans": base64.urlsafe_b64encode(enc_ans).decode(),
        }
    else:
        payload = {"v": 2, "enc": False, "title": title,
                   "desc": description, "dur": duration, "qs": questions}

    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    packed = zlib.compress(raw, 9)
    token = base64.urlsafe_b64encode(packed).decode("ascii")
    return "FM2." + token


def decode_exam(code: str):
    """کد را برمی‌گرداند؛ اگر رمزنگاری شده، پاسخ‌ها را هم باز می‌کند"""
    code = code.strip()
    if code.startswith("FM1."):
        # سازگاری با نسخه قدیمی
        packed = base64.urlsafe_b64decode(code[4:].encode("ascii"))
        payload = json.loads(zlib.decompress(packed).decode())
        return payload

    if not code.startswith("FM2."):
        raise ValueError("Invalid code prefix (expected 'FM2.')")
    try:
        packed = base64.urlsafe_b64decode(code[4:].encode("ascii"))
        raw = zlib.decompress(packed)
        payload = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise ValueError(f"Cannot decode: {e}")

    if payload.get("enc"):
        try:
            enc = base64.urlsafe_b64decode(payload["ans"].encode())
            ans_blob = Fernet(_derive_key()).decrypt(enc)
            answers = json.loads(ans_blob.decode())
        except (InvalidToken, Exception) as e:
            raise ValueError(f"Cannot decrypt answers: {e}")
        qs = []
        for q, ans in zip(payload["qs"], answers):
            qs.append({**q, "correct": ans})
        payload["qs"] = qs

    return payload