"""INR Wallet & Transactions routes (Razorpay-ready with built-in instant recharge mode)."""
import secrets

from flask import Blueprint, g, jsonify, request

from config import Config
from db import _gen_id, _now_iso, execute, query_all, query_one
from middleware.auth_guard import require_auth

wallet_bp = Blueprint("wallet", __name__, url_prefix="/api/wallet")

RECHARGE_PACKS = [
    {"id": "pack-200", "amount": 200, "bonus": 0, "label": "Starter Pack", "tag": ""},
    {"id": "pack-500", "amount": 500, "bonus": 50, "label": "Popular", "tag": "+₹50 Bonus"},
    {"id": "pack-1000", "amount": 1000, "bonus": 150, "label": "Interview Ready", "tag": "+₹150 Bonus"},
    {"id": "pack-2500", "amount": 2500, "bonus": 450, "label": "Placement Pro", "tag": "+₹450 Bonus"},
]


@wallet_bp.get("")
@require_auth
def get_wallet():
    w = query_one("SELECT * FROM wallets WHERE user_id = ?", (g.user_id,))
    if not w:
        execute("INSERT INTO wallets (user_id, balance, currency, updated_at) VALUES (?, 0, 'INR', ?)", (g.user_id, _now_iso()))
        w = {"user_id": g.user_id, "balance": 0, "currency": "INR"}
    txs = query_all("SELECT * FROM wallet_transactions WHERE user_id = ? ORDER BY created_at DESC LIMIT 40", (g.user_id,))
    return jsonify({
        "wallet": w,
        "transactions": txs,
        "packs": RECHARGE_PACKS,
        "razorpay_enabled": bool(Config.RAZORPAY_KEY_ID),
    })


@wallet_bp.post("/recharge")
@require_auth
def recharge_wallet():
    data = request.get_json(silent=True) or {}
    try:
        amount = int(data.get("amount") or 0)
    except (TypeError, ValueError):
        return jsonify({"error": "Amount must be a number."}), 400
    if Config.ENV != "development" or Config.RAZORPAY_KEY_ID:
        return jsonify({"error": "Online payment is not set up yet."}), 503
    today = query_one("SELECT COALESCE(SUM(amount),0) AS s FROM wallet_transactions WHERE user_id = ? AND payment_gateway = 'wallet_sim' AND created_at >= ?", (g.user_id, _now_iso()[:10]))
    if amount + int(today["s"]) > 5000:
        return jsonify({"error": "Demo top-up limit is ₹5,000 per day."}), 429
    if amount < 50 or amount > 50000:
        return jsonify({"error": "Please enter an amount between ₹50 and ₹50,000."}), 400
    bonus = next((p["bonus"] for p in RECHARGE_PACKS if p["amount"] == amount), 0)
    total_credit = amount + bonus
    now = _now_iso()
    ref = f"PAY-{secrets.token_hex(4).upper()}"
    execute("INSERT OR IGNORE INTO wallets (user_id, balance, currency, updated_at) VALUES (?, 0, 'INR', ?)", (g.user_id, now))
    execute("UPDATE wallets SET balance = balance + ?, updated_at = ? WHERE user_id = ?", (total_credit, now, g.user_id))
    execute(
        "INSERT INTO wallet_transactions (id, user_id, type, amount, description, reference_id, payment_gateway, created_at) VALUES (?, ?, 'credit', ?, ?, ?, 'wallet_sim', ?)",
        (_gen_id(), g.user_id, total_credit, f"Wallet Recharge ₹{amount}" + (f" (+₹{bonus} bonus)" if bonus else ""), ref, now),
    )
    w = query_one("SELECT balance, currency FROM wallets WHERE user_id = ?", (g.user_id,))
    return jsonify({"ok": True, "credited": total_credit, "bonus": bonus, "reference": ref, "wallet": w})
