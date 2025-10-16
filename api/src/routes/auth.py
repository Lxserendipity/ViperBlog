from flask import Blueprint
from services.authorise_services.account_operations.login import login_handler
from services.authorise_services.account_operations.register import register_handler



Auth_bp = Blueprint('Auth', __name__)

@Auth_bp.route('account/login', methods=['POST'])
def login():
    return login_handler()

@Auth_bp.route("account/register",methods =['POST'])
def register():
    return register_handler()