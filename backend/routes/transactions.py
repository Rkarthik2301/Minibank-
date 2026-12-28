from flask import Blueprint, request, session
from backend.services.banking import transfer_money as transfer_money_service,get_user_transaction_history,BankingError
from backend.routes.decorators import login_required
import psycopg

transaction_bp = Blueprint("transactions",__name__)

@transaction_bp.route("/api/transfers", methods=["POST"])
@login_required
def transfer_money():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Valid JSON object required"}, 400

    recipient = data.get("recipient")
    raw_amount = data.get("amount")

    if not isinstance(recipient, str) or not recipient.strip():
        return {"message": "Recipient account is required"}, 400

    if isinstance(raw_amount, bool) or raw_amount is None:
        return {"message": "Valid amount is required"}, 400

    user_id = session.get("user_id")

    try:
        result = transfer_money_service(
            user_id,
            recipient,
            raw_amount
        )

        return {
            "message": "Transfer successful",
            "balance": result["balance"]
        }, 200

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Transfer failed due to a server error"}, 500
        
@transaction_bp.route("/api/transactions", methods=["GET"])
@login_required
def get_transactions():

    user_id = session.get("user_id")

    try:
        result = get_user_transaction_history(user_id)

        return {"transactions": result["transactions"]}, 200

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Unable to retrieve transaction history"}, 500
