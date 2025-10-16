import re

from pydantic import BaseModel, Field, EmailStr, field_validator, model_validator


class LoginInputCheck(BaseModel):
    password : str = Field(min_length=6,max_length=25)
    email : EmailStr|None = None
    username : str|None = Field(default=None,min_length=3,max_length=15)
    @model_validator(mode='after')
    def check_exist(self):
        if not self.email and not self.username:
            raise ValueError("缺少参数")
        return self

    @field_validator("username")
    def validate_username(cls, username):
        if username is None:
            return username
        pattern = r"^[a-zA-Z0-9_]+$"
        if not re.match(pattern, username):
            raise ValueError("用户名只能包含字母、数字和下划线，不能包含特殊字符或空格")
        return username
    @field_validator("password")
    def validate_password(cls, password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).+$"
        if not re.match(pattern, password):
            raise ValueError("密码必须包含大小写字母和数字")
        return password

class RegisterInputCheck(BaseModel):
    username:str=Field(min_length=3,max_length=15)
    email:EmailStr
    password:str=Field(min_length=6,max_length=25)
    @field_validator("password")
    def validate_username(cls, username):
        pattern = r"^[a-zA-Z0-9_]+$"
        if not re.match(pattern, username):
            raise ValueError("用户名只能包含字母、数字和下划线，不能包含特殊字符或空格")
        return username
    def validate_password(cls, password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).+$"
        if not re.match(pattern, password):
            raise ValueError("密码必须包含大小写字母和数字")
        return password

class EmailInputCheck(BaseModel):
    email:EmailStr

class PasswordInputCheck(BaseModel):
    password : str = Field(min_length=6,max_length=25)
    @field_validator("password")
    def validate_password(cls, password):
        pattern = r"^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).+$"
        if not re.match(pattern, password):
            raise ValueError("密码必须包含大小写字母和数字")
        return password