import { ref } from "vue";
import { http, httpFormat } from "./Index";

export const filing = ref("");
export const homeTitle = ref("记录每一次思考，遇见更多可能");
export const defaultFavicon = "/lxsbbs.png";

export interface SiteAppearance {
	homeTitle: string;
	browserTitle: string;
	filing: string;
	faviconUrl: string;
}

export function applySiteAppearance(settings: SiteAppearance) {
	filing.value = settings.filing;
	if (settings.homeTitle) homeTitle.value = settings.homeTitle;
	if (settings.browserTitle) document.title = settings.browserTitle;
	const icon = document.querySelector<HTMLLinkElement>('link[rel="icon"]');
	if (icon) {
		icon.type = "image/png";
		icon.href = settings.faviconUrl || defaultFavicon;
	}
}

export async function loadSiteAppearance() {
	const { data } = await http.get<{ data: SiteAppearance }>("/api/site/settings");
	applySiteAppearance(data.data);
}

export interface HostedImage {
	url: string;
	uploadedAt: string;
	expiresAt: string | null;
}

export async function loadImageHistory(page = 1) {
	const { data } = await http.get('/api/site/images/self', { params: { page } });
	return data.data as { items: HostedImage[]; hasMore: boolean; canHostPermanent: boolean };
}

export async function uploadHostedImage(image: File, permanent: boolean) {
	const form = new FormData();
	form.set("image", image);
	if (permanent) form.set("permanent", "true");
	const { data } = await httpFormat.post("/api/site/images", form);
	return data.data as HostedImage;
}
