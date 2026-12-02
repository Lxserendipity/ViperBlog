import { updateUserDetails } from "../api/User";
import { useStores } from "../pinia/Stores";
import { validateInput } from "./UserAuthorization";

export interface UserDetails {
	nickname?: string;
	bio?: string;
	// 与后端 DetailsInputCheck / modify_user_details 保持一致：
	// 实际发送与读取的都是 camelCase，原来这里声明的 avatar_link /
	// banner_link 两个键从未被真正使用
	avatarLink?: string;
	bannerLink?: string;
	birthday?: string;
	locality?: string;
}

export async function updateUserInfo(targetUsername: string, data: UserDetails) {
	const { MBox } = useStores();
	const inputCheck = validateInput(data);
	if (!inputCheck) {
		try {
			await updateUserDetails(targetUsername, data);
			MBox.useMsgBox("Accept", "更新成功", "用户信息更新成功");
			return true;
		} catch (error: any) {
			const code = error?.response?.data?.code;
			if (code == 100102) {
				MBox.useMsgBox("Error", "输入错误", "非法输入");
			}
			if (code == 400101) {
				MBox.useMsgBox("Error", "权限不足", "您无权进行此操作");
			}
			return false;
		}
	} else {
		MBox.useMsgBox(inputCheck.msgType, inputCheck.Title, inputCheck.Text);
		return false;
	}
}
