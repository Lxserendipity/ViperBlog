import http from "./Interceptors";
//GET 获取推荐文章
export const getRecommendedPost = (data: any) => http.get(`/post/recommendations`, data);
