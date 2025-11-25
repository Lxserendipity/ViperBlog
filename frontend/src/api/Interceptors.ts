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
		const { MBox } = useStores();
		const code = error.response.data.code;
		if (code == 100104 || code == 100105 || code == 100106) {
			MBox.useMsgBox("Error", "用户登录态失效", "请重新登录");
			const router = useRouter();
			router.go(0);
		}
		return Promise.reject(error);
	}
);
export default http;
