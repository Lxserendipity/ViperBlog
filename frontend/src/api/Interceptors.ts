import http from "./Index";
import { useStores } from "../pinia/Stores";
import { useRouter } from "vue-router";

//响应拦截器
http.interceptors.response.use(
	(response) => {
		// 可统一处理状态码、错误提示
		return response;
	},
	(error) => {
		if (error.response) {
			const { MBox } = useStores();
			const code = error.response.data.code;
			if (code == 100104 || code == 100105) {
				MBox.useMsgBox("Error", "用户登录态失效", "请重新登录");
				const router = useRouter();
				router.go(0);
			}
			if (code == 100106) {
				MBox.useMsgBox("Error", "用户不存在", "未找到此用户");
			}
			if (code == 200100){
				MBox.useMsgBox("Error", "文章不存在", "文章已删除或不存在");
			}
			if (code == 200101){
				MBox.useMsgBox("Error", "系统错误", "请联系管理员");
			}
			if (code == 200100){
				MBox.useMsgBox("Error", "文章不存在", "文章已删除或不存在");
			}
			if (code == 400101){
				MBox.useMsgBox("Error", "权限不足", "请确保你有足够的权限进行此操作");
			}
		}
		return Promise.reject(error);
	}
);
http.interceptors.request.use(
	
);
export default http;
