from flask import Flask, render_template, request
import json
import os

app = Flask(__name__)

# -----------------------------
# Load disease_medicines.json
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "disease_medicines.json")

with open(JSON_PATH, "r", encoding="utf-8") as f:
    DISEASE_DATA = json.load(f)


# -----------------------------
# Same logic, JSON-backed
# -----------------------------
def get_medicines(disease, fever=None, bp=None, sugar=None):
    disease_key = disease.strip()
    medicines = []

    # ---- Your existing conditional logic (unchanged) ----
    if disease_key.lower() == "fever":
        if fever and fever >= 38:
            medicines.append("paracetamol")
        medicines.append("oral rehydration salts")
        return medicines

    if disease_key.lower() == "hypertension":
        if bp and bp[0] >= 140:
            medicines.append("amlodipine")
        medicines.append("lifestyle measures")
        return medicines

    if disease_key.lower() == "diabetes":
        if sugar and sugar >= 140:
            medicines.append("metformin")
        medicines.append("diet & exercise")
        return medicines

    # ---- JSON lookup (main change) ----
    if disease_key in DISEASE_DATA:
        return DISEASE_DATA[disease_key]

    # ---- Fallback partial match ----
    for key in DISEASE_DATA:
        if disease_key.lower() in key.lower():
            return DISEASE_DATA[key]

    return ["⚠️ Condition not found – consult a doctor"]


# -----------------------------
# Health Status Checker (NEW)
# -----------------------------
def check_levels(fever=None, bp=None, sugar=None):
    status = {}

    # Fever check
    if fever is not None:
        if fever >= 38:
            status["fever"] = "🔥 High Fever"
        elif fever < 36:
            status["fever"] = "❄️ Low Body Temperature"
        else:
            status["fever"] = "✅ Normal Temperature"

    # BP check
    if bp is not None:
        sys, dia = bp
        if sys >= 140 or dia >= 90:
            status["bp"] = "🔴 High Blood Pressure"
        elif sys < 90 or dia < 60:
            status["bp"] = "🟡 Low Blood Pressure"
        else:
            status["bp"] = "✅ Normal BP"

    # Sugar check
    if sugar is not None:
        if sugar >= 140:
            status["sugar"] = "🔴 High Sugar"
        elif sugar < 70:
            status["sugar"] = "🟡 Low Sugar"
        else:
            status["sugar"] = "✅ Normal Sugar"

    return status


# -----------------------------
# Flask Route
# -----------------------------
@app.route("/", methods=["GET", "POST"])
def prescription():
    medicines = []
    data = {}
    health_status = {}

    if request.method == "POST":
        disease = request.form.get("disease")
        fever = request.form.get("fever")
        bp_sys = request.form.get("bp_sys")
        bp_dia = request.form.get("bp_dia")
        sugar = request.form.get("sugar")

        fever = float(fever) if fever else None
        sugar = float(sugar) if sugar else None
        bp = (int(bp_sys), int(bp_dia)) if bp_sys and bp_dia else None

        # get medicines (original logic)
        medicines = get_medicines(disease, fever, bp, sugar)

        # NEW: check health levels
        health_status = check_levels(fever, bp, sugar)

        data = {
            "disease": disease,
            "fever": fever,
            "bp": bp,
            "sugar": sugar
        }

    return render_template(
        "prescription.html",
        medicines=medicines,
        data=data,
        health_status=health_status
    )


if __name__ == "__main__":
    app.run(debug=True)
