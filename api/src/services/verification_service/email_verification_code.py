
from flask import request

from models.database.user_operation import get_user_info, get_UUID, UserNotFoundError
from schemas.user_input_schemas import EmailInputCheck
from utils.response import response as res, response_token as res_t
from utils.token import create_token

def get_rel_code(email):
    return '陶粤湘'
def send_email_code(email):
    pass
#POST
def verify_code_handler():
    verify_code = request.json.get("verify_code")
    email = request.json.get("email")
    rel_verify_code = get_rel_code(email)
    print(verify_code)
    if verify_code == rel_verify_code:
        UUID = get_UUID(email)
        #提权
        token = create_token({'UUID':UUID,"permission_level": 10},validityPeriod=80)
        #给下一步重置密码用
        data = {
            'nickname' : get_user_info(UUID)["nickname"]
        }
        return res_t(token,600201,200,'Verification code already sent',token_name = 'TempToken',data=data)
    return res(600101,400,'Verification code error')
#POST
def send_code_handler():
    #将id和code缓存
    #向某个邮箱发送
    email = request.json.get("email")
    try:
        get_UUID(email=email)
    except UserNotFoundError:
        print('email not registered')
        return res(100106,404,'Email not registered')
    print(email)
    try:
        EmailInputCheck(email=email)
    except ValueError:
        return res(600102,400, 'Email format error')
    send_email_code(email)
    return res(600201,200,'Success')