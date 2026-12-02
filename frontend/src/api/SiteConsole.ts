import http from "./Interceptors";
import { httpFormat } from "./Index";
import { applySiteAppearance, type SiteAppearance } from "./Site";

export const SUPER_ADMIN_LEVEL = 100;

export interface ConsoleSettings extends SiteAppearance {
	smtp: {
		host: string;
		port: number;
		security: "ssl" | "starttls";
		sender: string;
		username: string;
		configured: boolean;
		source: "managed" | "environment" | "none";
	};
}

const endpoint = "/api/admin/console";
export const saveConsoleRole = (username: string, permissionLevel: number) =>
	http.patch(`${endpoint}/users/${encodeURIComponent(username)}/role`, { permissionLevel });
export const deleteConsoleUser = (username: string) => http.delete(`${endpoint}/users/${encodeURIComponent(username)}`);
type SettingsResponse = { data: { data: ConsoleSettings } };

async function readSettings(request: Promise<SettingsResponse>) {
	const { data } = await request;
	applySiteAppearance(data.data);
	return data.data;
}

export const getConsoleSettings = () => readSettings(http.get(endpoint));
export const saveConsoleFiling = (filing: string) => readSettings(http.patch(`${endpoint}/site`, { filing }));
export const saveConsoleTitles = (homeTitle: string, browserTitle: string) =>
	readSettings(http.patch(`${endpoint}/site`, { homeTitle, browserTitle }));
export const saveConsoleSmtp = (connection: Pick<ConsoleSettings["smtp"], "username" | "host" | "port" | "security">, password?: string) =>
	readSettings(http.patch(`${endpoint}/smtp`, { ...connection, password }));
export const sendSmtpTest = () => http.post(`${endpoint}/smtp/test`, undefined, { timeout: 25000 });
export const removeConsoleFavicon = () => readSettings(http.delete(`${endpoint}/favicon`));

export function saveConsoleFavicon(icon: File) {
	const form = new FormData();
	form.set("icon", icon);
	return readSettings(httpFormat.put(`${endpoint}/favicon`, form));
}
