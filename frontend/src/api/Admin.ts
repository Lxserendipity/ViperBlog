import http from "./Interceptors";
import { invalidateFeedOnSuccess } from "./FeedMutation";

export interface UserTitle {
	title: string | null;
	titleType: "normal" | "official";
}

export interface ManagedUser extends UserTitle {
	username: string;
	nickname: string;
	bio: string | null;
	homepage: string | null;
	canHostPermanent: boolean;
	permissionLevel: number;
}

export const getManagedUsers = (q: string, page: number, signal: AbortSignal) =>
	http.get<{ data: { items: ManagedUser[]; hasMore: boolean } }>("/api/admin/users", { params: { q, page }, signal });

export const updateManagedProfile = (username: string, profile: Pick<ManagedUser, 'nickname' | 'bio' | 'homepage' | 'canHostPermanent'>) =>
	invalidateFeedOnSuccess(http.patch<{ code: number; data: ManagedUser }>(`/api/admin/users/${encodeURIComponent(username)}/profile`, profile), 400203);

export const setUserTitle = (username: string, title: UserTitle) =>
	invalidateFeedOnSuccess(http.patch<{ code: number; data: ManagedUser }>(`/api/admin/users/${encodeURIComponent(username)}/title`, title), 400203);

export const removeUserTitle = (username: string) =>
	invalidateFeedOnSuccess(http.delete<{ code: number; data: ManagedUser }>(`/api/admin/users/${encodeURIComponent(username)}/title`), 400203);
