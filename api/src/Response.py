from flask import jsonify

responseText = {
        "code":400,
        "message" : "请求错误",
        "data" : None
}
def response(code, message, data):
    responseText["code"]= code
    responseText["message"] = message
    responseText["data"] = data
    return jsonify(responseText)
