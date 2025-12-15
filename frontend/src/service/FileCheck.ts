import { useStores } from "../pinia/Stores";

export function checkImg(file: File): boolean {
	const { MBox } = useStores();
	const allowedTypes = ["image/png", "image/jpeg"];
	if (!allowedTypes.includes(file.type)) {
		MBox.useMsgBox("Error", "图片格式错误", "只能上传.png和.jpg格式的图片");
		return false;
	}

	const sizeInBytes = file.size;
	if (sizeInBytes > 1024 * 1024 * 10) {
		MBox.useMsgBox("Error", "图片大小超过限制", "只能上传10MB以内大小的图片");
		return false;
	}
	return true;
}
