import type { AxiosError } from "axios";
import { checkUserExists, getLoginStatus } from "../api/User";
import { useStores } from "../pinia/Stores";
import { type NavigationGuardNext, type RouteLocationNormalized } from "vue-router";

async function beforeEachConfiguration(
    to: RouteLocationNormalized,
    from: RouteLocationNormalized,
    next: NavigationGuardNext
) {
    const { MBox, GUInfo,AppFlow } = useStores();
    console.log("from:", from.path, "to:", to.path)
    //只做验证失败，next交给最后
    //跳转首页
    if (to.path == '/') {
        return next('/Home')
    }
    // 登录状态查询
    try {
        const response = await getLoginStatus();
        console.log(response)
        if (response.data.code == 400203)
        {
            GUInfo.Login(response.data.data);
            AppFlow.isReady = true;
        }
        else
        {
            GUInfo.resetGUInfo();
            AppFlow.isReady = true;
        }
    } catch (error) {
        //
        const err = error as AxiosError
        const errData = err.response?.data as any
        console.log(errData.code || "登录状态查询失败");
        //
        MBox.useMsgBox('Error','服务器错误','人删除Token还在')
        GUInfo.resetGUInfo();
        AppFlow.isReady = true;
    }
    console.log (GUInfo.isLogin)
    //登录拦截
    if (to.meta.requiresLogin) {
        if (!GUInfo.isLogin) {
            console.log(GUInfo.username);
            console.log(from.path, to.path);
            return next(from.path);
        }
    }
    //用户存在性验证
    const username = Array.isArray(to.params.username) ? to.params.username[0] : to.params.username
    if (username) {
        await checkUserExists(username)
            .catch(() => {
                MBox.useMsgBox('Error', '该用户不存在', '请检查用户名')
                return next(from.path);
            })
    }


    return next();
}

export default beforeEachConfiguration