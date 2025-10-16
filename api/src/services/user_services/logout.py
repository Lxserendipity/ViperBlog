from utils.response import response as res

def logout_handler():
    print("logout_handler")
    Res = res(100202,200,'User already logout')
    Res.delete_cookie('Token')
    Res.delete_cookie('TempToken')
    return Res