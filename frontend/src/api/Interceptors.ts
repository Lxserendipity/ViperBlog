import axios, { type AxiosError, type AxiosInstance, type InternalAxiosRequestConfig } from "axios";
import http, { httpFormat } from "./Index";
import { useStores } from "../pinia/Stores";
import { getDeviceId } from "../service/getDeviceId";

type SessionRequest = InternalAxiosRequestConfig & { sessionRetry?: boolean; refreshVersion?: number };
const sessionHttp = axios.create({ ...http.defaults });
let refreshInFlight: Promise<void> | undefined;
let refreshVersion = 0;

async function renewSession() {
	const renew = async () => {
		// A different tab may already have set the replacement cookies.
		const status = await sessionHttp.get("/api/verification/login-status/self", { validateStatus: () => true });
		if (status.data?.code === 400203) return;
		const deviceId = await getDeviceId();
		try {
			await sessionHttp.post("/authorization/refresh", { deviceId });
		} catch (error) {
			if ((error as AxiosError).response?.status !== 409) throw error;
		}
	};
	if (navigator.locks) {
		await navigator.locks.request("lxsbbs-session-refresh", renew);
	} else {
		await renew();
	}
}

function installInterceptors(client: AxiosInstance) {
	client.interceptors.request.use((request: SessionRequest) => {
		request.refreshVersion = refreshVersion;
		return request;
	});
	client.interceptors.response.use(undefined, async (error) => {
		const request = error.config as SessionRequest | undefined;
		const code = error.response?.data?.code;
		if (code === 100111 && request && !request.sessionRetry && !request.signal?.aborted) {
			request.sessionRetry = true;
			try {
				if (request.refreshVersion === refreshVersion) {
					refreshInFlight ??= renewSession().then(() => { refreshVersion++; }).finally(() => {
						refreshInFlight = undefined;
					});
					await refreshInFlight;
				}
				return client(request);
			} catch (refreshError) {
				if ((refreshError as AxiosError).response?.status !== 401) throw refreshError;
				useStores().GUInfo.resetGUInfo();
				// Public reads and login-status can recover after the expired cookies are cleared.
				if (request.method === "get" || request.method === "head") return client(request);
				throw refreshError;
			}
		}
		if (code === 100111 || code === 100104) useStores().GUInfo.resetGUInfo();
		if (code === 100106 || code === 200100 || code === 200101 || code === 400101) {
			const { MBox } = useStores();
			if (code === 100106) MBox.useMsgBox("Error", "用户不存在", "未找到此用户");
			if (code === 200100) MBox.useMsgBox("Error", "文章不存在", "文章已删除或不存在");
			if (code === 200101) MBox.useMsgBox("Error", "系统错误", "请联系管理员");
			if (code === 400101) MBox.useMsgBox("Error", "权限不足", "请检查权限后重试");
		}
		throw error;
	});
}

installInterceptors(http);
installInterceptors(httpFormat);

export default http;
