from flask import Blueprint

from Response import response_token as res_t

Logout_bp = Blueprint("Logout", __name__)
@Logout_bp.route('/Logout',methods=['POST'])
def Logout():
    return res_t('',100102,'User already logout')