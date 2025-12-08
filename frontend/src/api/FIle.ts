import { httpFormat } from "./Index";

export const uploadFile = (data:any) => httpFormat.post(`/file/`,data);
