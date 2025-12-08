import { createFollow, getFollowList, isFollowing } from "../api/User";
import { useStores } from "../pinia/Stores";
export interface Follow {
	username: string;
	nickname: string;
}
export interface DataFormat {
	followersList: Array<Follow>;
	followersNumber: number;
	followingList: Array<Follow>;
	followingNumber: number;
	followingStatus: boolean;
}
export async function get_follow(targetUsername: string) {
	const { MBox, GUInfo } = useStores();
	let followersNumber = 0;
	let followingNumber = 0;
	let followingList: Array<Follow> = [];
	let followersList: Array<Follow> = [];
	let followingStatus = false;
	await getFollowList(targetUsername)
		.then((response) => {
			followersList = response.data.data.followers;
			followersNumber = followersList.length;
			followingList = response.data.data.following;
			followingNumber = followingList.length;
			if (followersList.some((user: any) => user.username == GUInfo.username)) {
				followingStatus = true;
			}
		})
		.catch((error) => {
			if (error.response.data.code == 100106) {
				MBox.useMsgBox("Error", "用户不存在", "请联系管理员100106");
			}
			if (error.response.data.code == 100104 || error.response.data.code == 100105) {
				MBox.useMsgBox("Error", "用户登录态失效", "请重新登陆");
			}
		});
	const data: DataFormat = {
		followersList: followersList,
		followersNumber: followersNumber,
		followingList: followingList,
		followingNumber: followingNumber,
		followingStatus: followingStatus,
	};
	return data;
}
export async function followingUser(aimUsername: string): Promise<boolean> {
	const { MBox } = useStores();
	try {
		await createFollow(aimUsername);
		MBox.useMsgBox("Accept", "关注成功", `已关注 @${aimUsername}`);
		return true;
	} catch (error: any) {
		const code = error?.response?.data?.code;
		if (code === 100106) {
			MBox.useMsgBox("Error", "用户不存在", "请联系管理员100106");
		} else if (code === 500103) {
			MBox.useMsgBox("Error", "数据库未知错误", "联系管理员500103");
		} else if (code === 400102) {
			MBox.useMsgBox("Error", "操作无效", "您已经关注过该用户");
		} else if (code === 100109) {
			MBox.useMsgBox("Error", "操作无效", "您不能关注自己");
		} else {
			MBox.useMsgBox("Error", "未知错误", "请联系管理员");
		}
		return false;
	}
}
export async function isFollowingUser(targetUsername:string){
	const { MBox } = useStores();
	try{
		const response = await isFollowing(targetUsername);
		console.log(response)
		return response.data.data.result
	}
	catch (error:any){
		console.log(error)
		const code = error?.response?.data?.code;
		if (code === 100106) {
			MBox.useMsgBox("Error", "用户不存在", "请联系管理员100106");
		} else if (code === 500103) {
			MBox.useMsgBox("Error", "数据库未知错误", "联系管理员500103");
		} else if (code === 100104) {
			MBox.useMsgBox("Error", "操作无效", "您还未登录");
		} else {
			MBox.useMsgBox("Error", "未知错误", "请联系管理员");
		}
		return false
	}
	
}
