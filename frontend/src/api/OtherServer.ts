import { httpFormat } from "./Index";
import http  from "./Interceptors"
export const uploadFile = (data:any) => httpFormat.post(`/file`,data);

export const refreshToken = (data:any) => http.post(`/authorization/refresh`, data);