from flask import Blueprint, request, session, g
from backend.services.banking import get_account_details,fund_account_services,BankingError
from backend.routes.decorators import login_required,admin_required
import psycopg

accounts_bp = Blueprint("accounts", __name__)

@accounts_bp.route("/api/account", methods=["GET"])
@login_required
def account():

    user_id = session.get("user_id")

    try:
        result = get_account_details(user_id)

        return {
            "accountNumber": result["accountNumber"],
            "balance": result["balance"]
        }, 200

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Unable to retrieve account details"}, 500
    
@accounts_bp.route("/api/admin/fund", methods=["POST"])
@admin_required
def fund_account():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Valid JSON object required"}, 400

    account_number = data.get("accountNumber")
    raw_amount = data.get("amount")

    if not isinstance(account_number, str) or not account_number.strip():
        return {"message": "Account number is required"}, 400

    if isinstance(raw_amount, bool) or raw_amount is None:
        return {"message": "Valid amount is required"}, 400

    try:
        result = fund_account_services(
            account_number,
            raw_amount,
            g.admin_user_id
        )

        return {
            "message": "Account funded successfully",
            "newBalance": result["newBalance"]
        }, 200

    except BankingError as error:
        return {"message": error.message}, error.status_code

    except psycopg.Error:
        return {"message": "Funding operation failed"}, 500
    
