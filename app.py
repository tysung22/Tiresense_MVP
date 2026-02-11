from flask import Flask, request, jsonify
from flask_cors import CORS
import random

app = Flask(__name__)
CORS(app)

# ===== 멀티샷 판단 로직 (stub) =====
def fake_ocr_result(file, idx):
    """
    지금은 OCR 대신 가짜 결과를 만든다.
    나중에 이 함수만 OCR 결과로 교체하면 됨.
    """
    candidates = [
        {"size": "2454518", "confidence": 0.92},
        {"size": "24545R18", "confidence": 0.78},
        {"size": "", "confidence": 0.10},   # 실패 케이스
    ]
    # 슬롯마다 조금씩 다르게 나오게
    return candidates[idx % len(candidates)]

def normalize_size(raw):
    import re
    if not raw:
        return ""
    s = raw.upper().replace(" ", "").replace("-", "")
    m = re.search(r"(\d{3})\D*(\d{2})\D*(\d{2})", s)
    if m:
        return f"{m.group(1)}/{m.group(2)}R{m.group(3)}"
    return ""

def pick_best(results):
    valid = []
    for r in results:
        # ✅ 여기서 r["size"]가 아니라 r["raw"]를 써야 함
        norm = normalize_size(r["raw"])
        if norm:
            valid.append({**r, "normalized": norm})

    if not valid:
        return None

    valid.sort(key=lambda x: x["confidence"], reverse=True)
    return valid[0]


@app.post("/api/vision-size")
def vision_size():
    files = request.files.getlist("images")

    # 각 이미지별 "가짜 OCR 결과"
    per_image_results = []
    for idx, f in enumerate(files):
        r = fake_ocr_result(f, idx)
        per_image_results.append({
            "slot": idx + 1,
            "raw": r["size"],
            "confidence": r["confidence"]
        })

    picked = pick_best(per_image_results)

    if not picked:
        return jsonify({
            "ok": False,
            "reason": "no_confident_result",
            "received": len(files),
            "candidates": per_image_results
        })

    return jsonify({
        "ok": True,
        "received": len(files),
        "picked": {
            "slot": picked["slot"],
            "size": picked["normalized"],
            "confidence": picked["confidence"]
        },
        "candidates": per_image_results
    })

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
