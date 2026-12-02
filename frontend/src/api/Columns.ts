import http from "./Interceptors";
import { invalidateFeedOnSuccess } from "./FeedMutation";

export interface ArticleColumn { id: number; name: string; articleCount: number }
export interface ColumnArticle {
	articleId: number;
	title: string;
	summary: string;
	coverLink: string;
	readingTime: number;
	publishedAt: string;
	tags: string[];
	nickname: string;
	username: string;
	canManage?: boolean;
	inColumn?: boolean;
	isAnnouncement: boolean;
}
interface ArticlePage { items: ColumnArticle[]; total: number; page: number; limit: number }
type Data<T> = { data: T };

export const getColumns = (signal: AbortSignal) => http.get<Data<ArticleColumn[]>>("/api/columns", { signal });
export const getColumnArticles = (id: number, page: number, signal: AbortSignal) =>
	http.get<Data<ArticlePage>>(`/api/columns/${id}/articles`, { params: { page, limit: 12 }, signal });
export const searchManagedArticles = (params: {
	page: number; q: string; field?: string; limit?: number; columnId?: number; members?: number; official?: number;
}, signal: AbortSignal) => http.get<Data<ArticlePage>>("/api/admin/articles", { params, signal });

export const createColumn = (name: string) => http.post<Data<ArticleColumn>>("/api/admin/columns", { name });
export const deleteColumn = (id: number) => http.delete(`/api/admin/columns/${id}`);
export function setMembership(columnId: number, articleId: number, include: boolean) {
	const url = `/api/admin/columns/${columnId}/articles/${articleId}`;
	return include ? http.put(url) : http.delete(url);
}
export const setAnnouncement = (articleId: number, isAnnouncement: boolean) =>
	invalidateFeedOnSuccess(http.patch(`/api/admin/articles/${articleId}/announcement`, { isAnnouncement }), 400203);
