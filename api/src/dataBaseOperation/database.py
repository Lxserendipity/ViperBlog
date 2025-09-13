import uuid
from xmlrpc.client import Boolean

import pymysql
from dbutils.pooled_db import PooledDB

pool = PooledDB (
    blocking=True,
    mincached = 5,
    maxcached = 10,
    maxconnections = 15,
    host = "127.0.0.1",
    port = 3306,
    user = "root",
    password = "15935724685",
    database = "Blog",
    ping = 1,
    charset = 'utf8mb4',
    creator=pymysql
)
UserTable = {
    "tableName" : "user_info",
    "username" : "username",
    "password" : "password",
    "token" : "token"
}

def checkUser(username):
    conn = pool.connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM "+ UserTable["tableName"] +" WHERE "+UserTable["username"]+" = %s"
    cursor.execute(sql,[username])
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result

def Register(username, password):
    conn = pool.connection()
    cursor = conn.cursor()
    token = uuid.uuid4()
    sql = "INSERT INTO " + UserTable["tableName"] +" ("+UserTable["username"]+","+UserTable["password"]+","+UserTable["token"]+") VALUES (%s, %s, %s)"
    cursor.execute(sql,[username,password,token])
    conn.commit()
    cursor.close()
    conn.close()
    return token

def changeToken(username):
    conn = pool.connection()
    cursor = conn.cursor()
    token = uuid.uuid4()
    sql = "UPDATE " + UserTable["tableName"] + " SET "+UserTable["token"]+" = %s WHERE username = %s"
    cursor.execute(sql, [token,username])
    conn.commit()
    cursor.close()
    conn.close()
    return token

def checkToken(token):
    conn = pool.connection()
    cursor = conn.cursor()
    sql = "SELECT * FROM "+ UserTable["tableName"] +" WHERE "+UserTable["token"]+" = %s"
    cursor.execute(sql, [token])
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return result