import { defineStore } from "pinia";
import { Names } from "./NameStore.ts";
import { logoutUser } from "../api/User.ts";
import { get_follow, followingUser } from "../service/UserFollowHandler.ts";
import { updateUserInfo } from "../service/UserOperationHandler.ts";
export const useMsgBoxStore = defineStore(Names.msg_box, {
	state: () => {
		return {
			isErrorBox: false,
			isAcceptBox: false,
			isWarningBox: false,
			isInfoBox: false,
			msgBoxButton1Content: "",
			isMsgBoxButton1Click: false,
			msgBoxButton2Content: "",
			isMsgBoxButton2Click: false,
			msgBoxTitle: "",
			msgBoxText: "",
		};
	},
	//computed 修饰一些值
	getters: {},
	//methods 同步异步操作 提交state
	actions: {
		useMsgBox(
			msgType: string,
			Title: string,
			Text: string,
			msgBoxButton1Content: string = "",
			msgBoxButton2Content: string = ""
		) {
			this.closeMsgBox();
			// console.log(this.isAcceptBox, this.isErrorBox, this.isInfoBox, this.isWarningBox);
			this.msgBoxTitle = Title;
			this.msgBoxText = Text;
			this.msgBoxButton1Content = msgBoxButton1Content;
			this.msgBoxButton2Content = msgBoxButton2Content;
			setTimeout(() => {
				if (msgType == "Accept") this.isAcceptBox = true;
				else if (msgType == "Error") this.isErrorBox = true;
				else if (msgType == "Warning") this.isWarningBox = true;
				else if (msgType == "Info") this.isInfoBox = true;
			}, 100);
		},
		closeMsgBox() {
			this.$reset();
		},
	},
});

export const useGlobalUserInfoStore = defineStore(Names.user_info, {
	state: () => {
		return {
			username: "",
			nickname: "",
			isUserRecoveringPassword: false,
			isLogin: false,
			permissionLevel: 0,
			avatarLink: "/Resources/user/default/avatar/DefaultUserAvatar.png",
		};
	},
	actions: {
		Login(userData: any) {
			this.$reset();
			this.username = userData.username;
			this.nickname = userData.nickname;
			this.permissionLevel = userData.permissionLevel;
			this.avatarLink = userData.avatarLink;
			this.isLogin = true;
		},
		async Logout() {
			await logoutUser();
			this.$reset();
		},
		resetGUInfo() {
			this.$reset();
		},
		followingUser,
		get_follow,
		updateUserInfo,
	},
});
export const useAppFlowStore = defineStore(Names.app_flow, {
	state: () => {
		return {
			whichUserOp: "",
			afterAuthPage: "",
			isHbg: true,
			isReady: false,
			scrollRate: 0,
			scrollTop: 0,
			backTop: false,
			switchTopBar: false,
			closeTopBar: false,
			feedRevision: 0,
		};
	},
	actions: {
		toPage(Page: string, nextPage: string = "") {
			this.$patch((state) => {
				const MBox = useMsgBoxStore();
				state.whichUserOp = Page;
				MBox.isErrorBox = false;
				MBox.isWarningBox = false;
				state.afterAuthPage = nextPage;
			});
		},
		invalidateFeed() {
			this.feedRevision += 1;
		},
	},
});
