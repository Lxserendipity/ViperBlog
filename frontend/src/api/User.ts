import http from './Index';

export const userLogin = (data: any) => http.post('/UserOp/LoginCheck',data);
export const userRegister = (data: any) => http.post('/UserOp/Register',data);
export const checkLoginStore = (data: any) => http.post('/CheckLoginStore',data);
export const userLogout = (data: any) => http.post('/Logout',data);