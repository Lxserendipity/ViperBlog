import http from "./Interceptors";

//GET 获取推荐文章列表
export const getRecommendedArticles = (data: any) => http.get(`/article/list/recommendations`, data);

//GET 获取关注者及推荐文章列表
export const getFollowingArticles = () => http.get(`/article/list/followings`);

//GET 获取某个用户的文章列表
export const getUserArticles = (targetUsername:string) => http.get(`/article/list/${targetUsername}`);

//GET 获取文章详情
export const getArticleDetails = (articleID:string) => http.get(`/article/${articleID}`);

//GET 获取文章是否存在
export const checkArticleExist = (articleID:string) => http.get(`/article/${articleID}/exist`);

//POST 创建文章
export const createArticle = (data:any) => http.post(`/article`, data);

//PATCH 修改文章
export const updateArticle = (articleID:string, data:any) => http.patch(`/article/${articleID}`,data);

//DELETE 删除文章 
export const deleteArticle = (articleID:string) => http.delete(`/article/${articleID}`);
