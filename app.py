import os
import joblib
from flask import Flask, render_template, request, jsonify
from preprocess import clean, decode

app = Flask(__name__)
BUNDLE = joblib.load(os.path.join(os.path.dirname(__file__), "model.joblib"))
BIN, CAT = BUNDLE["binary"], BUNDLE["category"]
THRESHOLD = 0.5
MAX_CHARS = 1000

def analyse(text):
    cleaned = clean(text)
    if not cleaned:
        raise ValueError("Text khaali hai (sirf @mention/link/emoji se kuch samajh nahi aaya).")
    decoded = decode(cleaned)                       # leet / spacing obfuscation decode
    p_bully = float(BIN.predict_proba([decoded])[0][1])
    is_bully = p_bully >= THRESHOLD
    out = {"input": text, "processed": decoded, "decoded_changed": decoded != cleaned,
           "is_bullying": is_bully, "bullying_probability": round(p_bully, 4)}
    if is_bully:
        probs = CAT.predict_proba([decoded])[0]
        top = sorted(zip(CAT.classes_, probs), key=lambda x: -x[1])[:3]
        out["category"] = top[0][0]
        out["category_top3"] = [{"category": c, "probability": round(float(p), 4)} for c, p in top]
    return out

@app.get("/")
def index():
    return render_template("index.html", report=BUNDLE["report"])

@app.post("/api/predict")
def predict():
    text = (request.get_json(silent=True) or {}).get("text", "")
    if not isinstance(text, str) or not text.strip():
        return jsonify(error="Pehle koi comment likho."), 400
    try:
        return jsonify(analyse(text[:MAX_CHARS]))
    except ValueError as e:
        return jsonify(error=str(e)), 400

@app.get("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 7860)), debug=False)
