import http from "./Interceptors";
//POST 登录
export const loginUser = (data: any) => http.post(`/api/auth/account/login`, data);
//POST 注册
export const registerUser = (data: any) => http.post(`/api/auth/account/register`, data); //最后改一下验证邮箱注册，提权后才能注册
//POST 二次验证
export const twoFactorAuth = (data: any) => http.post(`/api/security/two-factor-auth`, data);
//PATCH 修改密码
export const modifyPassword = (data: any) => http.patch(`/api/security/password/self`, data);
//POST 登出
export const logoutUser = () => http.post(`/api/user/logout/self`);

//GET　获取用户状态
export const getLoginStatus = () => http.get(`/api/verification/login-status/self`);

//GET 获取用户详细信息
export const getUserDetails = (targetUsername: string) => http.get(`/api/user/details/${targetUsername}`);

//PATCH 修改用户信息; data:合法的修改内容
export const updateUserDetails = (username: string, data: any) =>http.patch(`/api/user/details/${username}`, data);

//POST 验证验证码; 负载:email,验证码,提权
export const verifyAuthCode = (data: any) => http.post(`/api/verification/email-code/verify`, data);

//POST  请求发送验证码，负载email,无响应
export const sendAuthCode = (data: any) => http.post(`/api/verification/email-code/send`, data); //最后连一下云端发送验证码，验证码请求次数

//GET 查询用户是否存在
export const checkUserExists = (targetUsername: string) => http.get(`/api/user/${targetUsername}/exists`);

//POST 创建用户关注关系
export const createFollow = (targetUsername: string) => http.post(`/api/user/follow/${targetUsername}`);

//GET 查询用户关注列表和粉丝列表
export const getFollowList = (targetUsername: string) => http.get(`/api/user/follow/list/${targetUsername}`);

//GET 查询用户是否关注某人
export const isFollowing = (targetUsername: string) => http.get(`/api/user/following/${targetUsername}`);