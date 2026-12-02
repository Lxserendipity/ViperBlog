import http from "./Interceptors";
import { httpFormat } from "./Index";
import { invalidateFeedOnSuccess } from "./FeedMutation";

export type ArticleFeed = "recommendations" | "followings" | "search" | "official";

export const feedPageSize = 8;

export interface ArticleListItem {
	authorUsername: string;
	authorNickname: string;
	authorAvatarLink: string | null;
	authorTitle: string | null;
	authorTitleType: "normal" | "official";
	publishedAt: string;
	articleId: number;
	title: string;
	publishedDate: string;
	category: string;
	tags: string[];
	summary: string;
	coverLink: string;
	readingTime: number;
}

export async function getArticleFeed(feed: ArticleFeed, page: number, query: string, signal: AbortSignal) {
	const endpoint = feed === "recommendations" || feed === "followings" ? "list" : "feed";
	const response = await http.get(`/api/article/${endpoint}/${feed}`, {
		params: { page, limit: feedPageSize, ...(feed === "search" ? { q: query } : {}) }, signal,
	});
	const items: ArticleListItem[] = feed === "recommendations" ? response.data : response.data.data;
	return { items, total: Number(response.headers["x-total-count"]) };
}

//GET 获取推荐文章列表
export const getRecommendedArticles = (data: any) => http.get(`/api/article/list/recommendations`, data);

//GET 获取关注者及推荐文章列表
export const getFollowingArticles = () => http.get(`/api/article/list/followings`);

//GET 获取某个用户的文章列表
export const getUserArticles = (targetUsername:string) => http.get(`/api/article/list/${targetUsername}`);

//GET 获取文章详情
export const getArticleDetails = (articleID:string) => http.get(`/api/article/${articleID}`);

//GET 获取文章是否存在
export const checkArticleExist = (articleID:string) => http.get(`/api/article/${articleID}/exist`);

//POST 创建文章
export const createArticle = (data:any) => invalidateFeedOnSuccess(http.post(`/api/article`, data), 200201);

export const publishAnnouncement = (data: FormData) => invalidateFeedOnSuccess(httpFormat.post("/api/admin/announcements", data, { timeout: 60000 }), 200201);

//PATCH 修改文章
export const updateArticle = (articleID:string, data:any) => invalidateFeedOnSuccess(http.patch(`/api/article/${articleID}`,data), 200202);

//DELETE 删除文章 
export const deleteArticle = (articleID:string) => invalidateFeedOnSuccess(http.delete(`/api/article/${articleID}`), 200203);
