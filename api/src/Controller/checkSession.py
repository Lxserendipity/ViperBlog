# from flask import Flask, Blueprint
#
# CheckSession_bp = Blueprint("checkSession",__name__)
#
#
for i in range(100,1000):
    x = (i % 10)
    x1 = int(i / 10) % 10
    x2 = int(i / 100) % 10
    # print(x, x1,x2)
    if pow(x, 3)+pow(x1,3)+pow(x2,3) == i:
        print(i)