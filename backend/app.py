
import os
import requests

from flask import Flask, jsonify, render_template, request

from database import (
    initialize_database,
    get_all_banks,
    get_all_deposits
)

from ai_engine import compare_fd_options
from rd_calculator import calculate_rd_maturity


# Project paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

TEMPLATE_DIR = os.path.join(BASE_DIR, "frontend", "templates")
STATIC_DIR = os.path.join(BASE_DIR, "frontend", "static")


# Flask configuration
app = Flask(
    __name__,
    template_folder=TEMPLATE_DIR,
    static_folder=STATIC_DIR,
    static_url_path="/static"
)

initialize_database()


# HOME PAGE
@app.route("/")
def home():
    return render_template("index.html")


# API STATUS
@app.route("/api/status")
def status():
    return jsonify({
        "project": "FINOVA",
        "status": "running",
        "message": "Welcome to FINOVA!"
    })


# GET ALL BANKS
@app.route("/api/banks")
def banks():
    return jsonify(get_all_banks())


# GET ALL DEPOSITS
@app.route("/api/deposits")
def deposits():
    return jsonify(get_all_deposits())


# DATABASE CHECK
@app.route("/api/db-check")
def db_check():
    from database import get_connection, using_postgres

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) AS total FROM banks")
    total = cursor.fetchone()["total"]

    conn.close()

    return jsonify({
        "database_type": "PostgreSQL" if using_postgres() else "SQLite",
        "total_banks": total
    })


# FD AND RD RECOMMENDATION
@app.route("/api/recommend", methods=["POST"])
def recommend():
    try:
        data = request.get_json(silent=True) or {}

        deposit_type = str(
            data.get("deposit_type", "")
        ).upper()

        amount = float(data.get("amount", 0))
        tenure = int(data.get("tenure_months", 0))

        if deposit_type not in ["FD", "RD"]:
            return jsonify({"error": "Choose FD or RD"}), 400

        if amount <= 0 or tenure <= 0:
            return jsonify({"error": "Invalid amount or tenure"}), 400

        if deposit_type == "FD":
            results = compare_fd_options(amount, tenure)

            return jsonify({
                "deposit_type": "FD",
                "results": results
            })

        results = []

        for deposit in get_all_deposits():
            if (
                deposit["deposit_type"].upper() == "RD"
                and amount >= (deposit["minimum_amount"] or 0)
                and deposit["tenure_months"] == tenure
            ):
                calculation = calculate_rd_maturity(
                    amount,
                    deposit["interest_rate"],
                    tenure
                )

                results.append({
                    "bank_name": deposit["bank_name"],
                    "interest_rate": deposit["interest_rate"],
                    "verification": deposit["dicgc_status"],
                    **calculation
                })

        results.sort(
            key=lambda item: item["maturity_amount"],
            reverse=True
        )

        return jsonify({
            "deposit_type": "RD",
            "results": results
        })

    except (ValueError, TypeError) as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        app.logger.exception("Recommendation API failed")
        return jsonify({"error": "Internal server error"}), 500


# FINOVA MULTILINGUAL ASSISTANT
@app.route("/api/chat", methods=["POST"])
def chat():

    data = request.get_json(silent=True) or {}

    message = str(data.get("message", "")).strip()
    language = str(data.get("language", "auto")).lower()

    if not message:
        return jsonify({"reply": "Please type a question."}), 400

    # Automatic language detection
    if language == "auto":
        if any('\u0C80' <= char <= '\u0CFF' for char in message):
            language = "kn"
        elif any('\u0900' <= char <= '\u097F' for char in message):
            language = "hi"
        else:
            language = "en"

    text = message.lower()

    # English responses
    if language == "en":

        if any(word in text for word in ["hello", "hi", "hey"]):
            reply = "Hello! Welcome to Finova. How can I help you today?"

        elif "difference" in text and "fd" in text and "rd" in text:
            reply = (
                "FD means Fixed Deposit. You deposit a lump sum once. "
                "RD means Recurring Deposit. You deposit money regularly, "
                "usually every month."
            )

        elif "fd" in text or "fixed deposit" in text:
            reply = (
                "A Fixed Deposit (FD) lets you deposit a lump sum "
                "for a fixed period and earn interest according to "
                "the bank's terms."
            )

        elif "rd" in text or "recurring deposit" in text:
            reply = (
                "A Recurring Deposit (RD) lets you deposit a fixed "
                "amount regularly, usually every month."
            )

        elif "interest" in text or "compound" in text:
            reply = (
                "Compound interest means earning interest on your "
                "original deposit as well as accumulated interest."
            )

        elif "save" in text or "saving" in text:
            reply = (
                "Start by tracking expenses, setting a realistic goal "
                "and saving regularly. Even small amounts can help "
                "build a savings habit."
            )

        else:
            reply = (
                "I can currently explain FD, RD, savings and interest. "
                "Try asking me about one of these topics."
            )

    # Hindi responses
    elif language == "hi":

        if "fd" in text or "फिक्स्ड डिपॉजिट" in text:
            reply = (
                "फिक्स्ड डिपॉजिट (FD) में आप एक निश्चित राशि "
                "को तय समय के लिए बैंक में जमा करते हैं। "
                "इस पर बैंक की शर्तों के अनुसार ब्याज मिलता है।"
            )

        elif "rd" in text or "रेकरिंग डिपॉजिट" in text:
            reply = (
                "रेकरिंग डिपॉजिट (RD) में आप हर महीने "
                "एक निश्चित राशि जमा करते हैं और उस पर "
                "बैंक की शर्तों के अनुसार ब्याज मिलता है।"
            )

        elif "बचत" in text or "पैसे बचाना" in text:
            reply = (
                "पैसे बचाने के लिए अपने खर्चों को लिखें, "
                "एक छोटा लक्ष्य बनाएं और नियमित रूप से "
                "बचत करने की आदत डालें।"
            )

        else:
            reply = (
                "नमस्ते! मैं FD, RD, बचत और ब्याज के बारे में "
                "समझाने में मदद कर सकता हूँ।"
            )

    # Kannada responses
    elif language == "kn":

        if "ಎಫ್‌ಡಿ" in text or "ನಿಶ್ಚಿತ ಠೇವಣಿ" in text:
            reply = (
                "ನಿಶ್ಚಿತ ಠೇವಣಿ (FD) ಎಂದರೆ ನೀವು ಒಂದು ನಿರ್ದಿಷ್ಟ "
                "ಮೊತ್ತವನ್ನು ನಿಗದಿತ ಅವಧಿಗೆ ಬ್ಯಾಂಕಿನಲ್ಲಿ ಠೇವಣಿ "
                "ಮಾಡುವುದು. ಬ್ಯಾಂಕಿನ ನಿಯಮಗಳ ಪ್ರಕಾರ ಬಡ್ಡಿ ಸಿಗುತ್ತದೆ."
            )

        elif "ಆರ್‌ಡಿ" in text or "ಆವರ್ತಕ ಠೇವಣಿ" in text:
            reply = (
                "ಆವರ್ತಕ ಠೇವಣಿ (RD) ಎಂದರೆ ನೀವು ಪ್ರತಿ ತಿಂಗಳು "
                "ನಿಗದಿತ ಮೊತ್ತವನ್ನು ಠೇವಣಿ ಮಾಡುವುದು. "
                "ಬ್ಯಾಂಕಿನ ನಿಯಮಗಳ ಪ್ರಕಾರ ಬಡ್ಡಿ ಸಿಗುತ್ತದೆ."
            )

        elif "ಉಳಿತಾಯ" in text or "ಹಣ ಉಳಿಸು" in text:
            reply = (
                "ಹಣ ಉಳಿಸಲು ನಿಮ್ಮ ಖರ್ಚುಗಳನ್ನು ಗಮನಿಸಿ, "
                "ಒಂದು ಗುರಿಯನ್ನು ನಿಗದಿಪಡಿಸಿ ಮತ್ತು "
                "ನಿಯಮಿತವಾಗಿ ಉಳಿತಾಯ ಮಾಡುವ ಅಭ್ಯಾಸ ಬೆಳೆಸಿಕೊಳ್ಳಿ."
            )

        else:
            reply = (
                "ನಮಸ್ಕಾರ! ನಾನು FD, RD, ಉಳಿತಾಯ ಮತ್ತು "
                "ಬಡ್ಡಿಯ ಬಗ್ಗೆ ಸರಳವಾಗಿ ವಿವರಿಸಬಹುದು."
            )

    else:
        reply = "Please select English, Hindi or Kannada."

    return jsonify({
        "reply": reply,
        "assistant": "Finova",
        "language": language,
        "version": "2.1"
    })


# GOLD RATE API
@app.route("/api/gold-rates")
def gold_rates():
    try:
        response = requests.get(
            "https://api.dharun.dev/v1/bullion",
            timeout=10
        )

        response.raise_for_status()
        body = response.json()

        return jsonify({
            "success": True,
            "data": body.get("data"),
            "source": "IBJA",
            "source_url": "https://ibjarates.com/"
        })

    except requests.RequestException:
        app.logger.exception("Gold rate API unavailable")

        return jsonify({
            "success": False,
            "error": "Gold rates are temporarily unavailable."
        }), 503

    except ValueError:
        app.logger.exception("Invalid gold rate API response")

        return jsonify({
            "success": False,
            "error": "Gold rate service returned invalid data."
        }), 502
@app.route("/api/gold-history")
def gold_history():
    try:
        def fetch_history(purity):
            url = "https://api.dharun.dev/v1/bullion/history"

            response = requests.get(
                url,
                params={
                    "metal": "gold",
                    "purity": purity,
                    "days": 30
                },
                timeout=15
            )

            response.raise_for_status()
            body = response.json()

            rates = body.get("data", {}).get("rates", [])

            # Use the PM session for one consistent daily price.
            daily_rates = {}

            for item in rates:
                if item.get("session") == "PM":
                    daily_rates[item["date"]] = item["perGram"]

            return daily_rates

        history_22 = fetch_history("916")
        history_24 = fetch_history("999")

        # Keep only dates available in both datasets.
        dates = sorted(set(history_22) & set(history_24))

        return jsonify({
            "success": True,
            "dates": dates,
            "22k": [history_22[date] for date in dates],
            "24k": [history_24[date] for date in dates],
            "unit": "INR per gram",
            "source": "IBJA",
            "source_url": "https://ibjarates.com/"
        })

    except (requests.RequestException, ValueError, KeyError) as error:
        app.logger.exception("Gold history unavailable")

        return jsonify({
            "success": False,
            "error": "Historical gold prices are temporarily unavailable."
        }), 503    


# START FLASK SERVER
if __name__ == "__main__":

    print("Template folder:", TEMPLATE_DIR)
    print("Static folder:", STATIC_DIR)

    print(
        "Templates exist:",
        os.path.isdir(TEMPLATE_DIR)
    )

    print(
        "Static folder exists:",
        os.path.isdir(STATIC_DIR)
    )

    app.run(debug=True)
