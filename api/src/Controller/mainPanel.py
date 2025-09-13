from flask import Flask,session,Blueprint

import Response as Res

mainPanel_bp = Blueprint("mainPanel",__name__)

@mainPanel_bp.route('/mainPanel',methods=['GET', 'POST'])
def index():
    print(session)
    print (session.get("username"))
    session['new'] = False
    return Res.response(200,"Success",None)
