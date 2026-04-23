import http from "./Index";
import { useStores } from "../pinia/Stores";
import { useRouter } from "vue-router";
import { getDeviceId } from "../service/getDeviceId";
import { refreshToken } from "./OtherServer.ts";
//响应拦截器
http.interceptors.response.use(
	async (response) => {
		// 可统一处理状态码、错误提示

		// const { MBox } = useStores();
		const originalRequest = response.config as any;
		if (response.data?.code == 100105 && !originalRequest._retry) {
			originalRequest._retry = true;
			const deviceId = await getDeviceId();
			console.log("interceptor");
			await refreshToken({ deviceId: deviceId });
			// MBox.useMsgBox("Accept","refresh","");
			return http(originalRequest);
		}
		return response;
	},
	(error) => {
		const router = useRouter();
		if (error.response) {
			console.log("响应错误信息：", error.response);
			const { MBox } = useStores();
			const code = error.response.data.code;

			if (code == 100104) {
				MBox.useMsgBox("Error", "用户登录态失效", "请重新登录100104");
				const router = useRouter();
				router.replace("/Home");
			}
			if (code == 100106) {
				MBox.useMsgBox("Error", "用户不存在", "未找到此用户");
			}
			if (code == 200100) {
				MBox.useMsgBox("Error", "文章不存在", "文章已删除或不存在");
			}
			if (code == 200101) {
				MBox.useMsgBox("Error", "系统错误", "请联系管理员");
			}
			if (code == 200100) {
				MBox.useMsgBox("Error", "文章不存在", "文章已删除或不存在");
			}
			if (code == 400101) {
				MBox.useMsgBox("Error", "权限不足", "请确保你有足够的权限进行此操作");
			}
			if (code == 100105) {
				MBox.useMsgBox("Error", "用户登录态失效", "请重新登录100105");
				router.replace("/Home");
				return;
			}
		}
		return Promise.reject(error);
	}
);
export default http;
