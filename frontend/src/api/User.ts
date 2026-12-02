import http from "./Interceptors";
import { invalidateFeedOnSuccess } from "./FeedMutation";
//POST 登录
export const loginUser = (data: any) => http.post(`/api/auth/account/login`, data);
//POST 注册
export const registerUser = (data: any) => http.post(`/api/auth/account/register`, data);
//POST 二次验证
export const twoFactorAuth = (data: any) => http.post(`/api/security/two-factor-auth`, data);
//PATCH 修改密码
export const modifyPassword = (data: any) => http.patch(`/api/security/password/self`, data);
//POST 登出
export const logoutUser = () => http.post(`/api/user/logout/self`);

export const closeOwnAccount = (password: string) => http.delete("/api/user/self/account", { data: { password } });

//GET　获取用户状态
export const getLoginStatus = () => http.get(`/api/verification/login-status/self`);

//GET 获取用户详细信息
export const getUserDetails = (targetUsername: string) => http.get(`/api/user/details/${targetUsername}`);

//PATCH 修改用户信息; data:合法的修改内容
export const updateUserDetails = (username: string, data: any) => invalidateFeedOnSuccess(http.patch(`/api/user/details/${username}`, data), 400203);

export type EmailCodePurpose = "login" | "register" | "reset";
type EmailCode = { email: string; code: string };
export const sendAuthCode = (email: string, purpose: EmailCodePurpose) =>
	http.post<{ data: { expiresIn: number; resendAfter: number } }>("/api/verification/email-code/send", { email, purpose }, { timeout: 25000 });
export const loginWithEmail = (data: EmailCode & { deviceId: string; rememberMe: boolean; password?: string }) =>
	http.post("/api/verification/email-code/login", data);
export const resetWithEmail = (data: EmailCode & { password: string }) =>
	http.post("/api/verification/email-code/reset", data);

//GET 查询用户是否存在
export const checkUserExists = (targetUsername: string) => http.get(`/api/user/${targetUsername}/exists`);

//POST 创建用户关注关系
export const createFollow = (targetUsername: string) => invalidateFeedOnSuccess(http.post(`/api/user/follow/${targetUsername}`), 400202);

//GET 查询用户关注列表和粉丝列表
export const getFollowList = (targetUsername: string) => http.get(`/api/user/follow/list/${targetUsername}`);

//GET 查询用户是否关注某人
export const isFollowing = (targetUsername: string) => http.get(`/api/user/following/${targetUsername}`);
