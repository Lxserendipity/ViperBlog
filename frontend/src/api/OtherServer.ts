import "./Interceptors";
import { httpFormat } from "./Index";

export const uploadFile = (data: FormData) => httpFormat.post("/file", data);
