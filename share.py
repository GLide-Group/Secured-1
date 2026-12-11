import json
import zlib
import base64


def encode_exam(title, description, duration, questions):
    """
    ساخت کد اشتراک‌گذاری از یک آزمون.
    questions: لیست دیکشنری‌ها با کلیدهای text, a, b, c, d, correct
    """
    payload = {
        "v": 1,
        "title": title,
        "desc": description,
        "dur": duration,
        "qs": questions,
    }
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    packed = zlib.compress(raw, 9)
    token = base64.urlsafe_b64encode(packed).decode("ascii")
    return "FM1." + token   # پیشوند شناسه نسخه برای اعتبارسنجی


def decode_exam(code: str):
    """
    کد را به دیکشنری آزمون برمی‌گرداند.
    در صورت خرابی ValueError می‌دهد.
    """
    code = code.strip()
    if not code.startswith("FM1."):
        raise ValueError("Invalid code prefix (expected 'FM1.')")
    try:
        packed = base64.urlsafe_b64decode(code[4:].encode("ascii"))
        raw = zlib.decompress(packed)
        payload = json.loads(raw.decode("utf-8"))
    except Exception as e:
        raise ValueError(f"Cannot decode: {e}")

    required = {"title", "dur", "qs"}
    if not required.issubset(payload):
        raise ValueError("Missing fields in payload")
    return payload