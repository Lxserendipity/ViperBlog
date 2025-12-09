
import { checkUserExists, getLoginStatus } from "../api/User";
import { useStores } from "../pinia/Stores";
import { type NavigationGuardNext, type RouteLocationNormalized } from "vue-router";
import { checkArticleExist } from "../api/Article";

async function beforeEachConfiguration(
	to: RouteLocationNormalized,
	from: RouteLocationNormalized,
	next: NavigationGuardNext
) {
	const { MBox, GUInfo, AppFlow } = useStores();
	//只做验证失败，next交给最后
	//跳转首页
	AppFlow.closeTopBar = false;
	AppFlow.switchTopBar = false;
	if (to.path == "/") {
		next("/Home");
		return;
	}
	// 登录状态查询
	try {
		const response = await getLoginStatus();
		if (response.data.code == 400203) {
			GUInfo.Login(response.data.data);
			AppFlow.isReady = true;
		} else {
			GUInfo.resetGUInfo();
			AppFlow.isReady = true;
			if (response.data.code != 100104 && response.data.code!=100105) {
				MBox.useMsgBox("Error", "用户登录态失效", "请重新登录");
				next("/Home");
				return;
			}
		}
	} catch (error:any) {
		const code = error.response.data.code;
		if(code == 100105){
			MBox.useMsgBox("Error", "用户登录态过期", "请重新登录");
			next("/Home");
			return;
		}
		MBox.useMsgBox("Error", "服务器错误", "请联系管理员");
		GUInfo.resetGUInfo();
		AppFlow.isReady = true;
	}
	//登录拦截
	if (to.meta.requiresLogin) {
		if (!GUInfo.isLogin) {
			MBox.useMsgBox("Error", "用户未登录", "请登录后访问此页面");
			next(from.path);
			return;
		}
	}
	//用户存在性验证
	const username = Array.isArray(to.params.username) ? to.params.username[0] : to.params.username;
	if (username) {
		try {
			await checkUserExists(username);
		} catch {
			next(from.path);
			return;
		}
	}
	//文章存在性验证
	const articleID = Array.isArray(to.params.articleID) ? to.params.articleID[0] : to.params.articleID;
	if (articleID) {
		try {
			await checkArticleExist(articleID);
		} catch {
			next(from.path);
			return;
		}
	}
	next();
	return;
}

export default beforeEachConfiguration;
