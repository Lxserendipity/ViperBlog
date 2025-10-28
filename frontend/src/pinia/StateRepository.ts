import { defineStore } from 'pinia'
import { Names } from './NameStore.ts'
import { createFollow, logoutUser } from '../api/User.ts';
import get_follow from '../service/UserFollowHandler.ts';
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
        }
    },
    //computed 修饰一些值
    getters: {

    },
    //methods 同步异步操作 提交state
    actions: {
        useMsgBox(msgType: string, Title: string, Text: string, msgBoxButton1Content: string = "", msgBoxButton2Content: string = "") {
            this.closeMsgBox();
            this.msgBoxTitle = Title;
            this.msgBoxText = Text;
            this.msgBoxButton1Content = msgBoxButton1Content;
            this.msgBoxButton2Content = msgBoxButton2Content;
            setTimeout(() => {
                if (msgType == 'Accept')
                    this.isAcceptBox = true;
                else if (msgType == 'Error')
                    this.isErrorBox = true;
                else if (msgType == 'Warning')
                    this.isWarningBox = true;
                else if (msgType == 'Info')
                    this.isInfoBox = true;
            }, 100)
        },
        closeMsgBox() {
            this.isErrorBox = false;
            this.isAcceptBox = false;
            this.isWarningBox = false;
            this.isInfoBox = false;
            this.isMsgBoxButton1Click = false;
            this.isMsgBoxButton2Click = false;
            this.msgBoxButton2Content = "";
            this.msgBoxButton1Content = "";
        },

    },
})

export const useGlobalUserInfoStore = defineStore(Names.user_info, {
    state: () => {
        return {
            username: "",
            email: "",
            role: "",
            UUID: "",
            nickname: "",
            lastLoginAt: "",
            isUserRecoveringPassword: false,
            isLogin: false,
        }

    },
    actions: {
        Login(userData: any) {
            this.username = userData.username
            this.email = userData.email
            this.role = userData.role
            this.UUID = userData.UUID
            this.nickname = userData.nickname
            this.lastLoginAt = userData.last_login_at
            this.isLogin = true
        },
        async Logout() {
            await logoutUser();
            this.$reset();
        },
        resetGUInfo() {
            this.$reset();
        },
        async followingUser(aimUsername: string): Promise<boolean> {
            const MBox = useMsgBoxStore()
            try {
                await createFollow(aimUsername)
                MBox.useMsgBox('Accept', '关注成功', `已关注 @${aimUsername}`)
                return true
            } catch (error: any) {
                const code = error?.response?.data?.code
                if (code === 100106) {
                    MBox.useMsgBox('Error', '用户不存在', '请联系管理员100106')
                } else if (code === 500103) {
                    MBox.useMsgBox('Error', '数据库未知错误', '联系管理员500103')
                } else if (code === 400102) {
                    MBox.useMsgBox('Error', '操作无效', '您已经关注过该用户')
                } else if (code === 100109) {
                    MBox.useMsgBox('Error', '操作无效', '您不能关注自己')
                } else {
                    MBox.useMsgBox('Error', '未知错误', '请联系管理员')
                }
                return false
            }
        },
        get_follow,

    },

})
export const useAppFlowStore = defineStore(Names.app_flow, {
    state: () => {
        return {
            whichUserOp: '',
            afterAuthPage: '',
            isHbg: true,
            isReady: false,

        }
    },
    actions: {
        toPage(Page: string, nextPage: string = '') {
            this.$patch((state) => {
                const MBox = useMsgBoxStore();
                state.whichUserOp = Page;
                MBox.isErrorBox = false;
                MBox.isWarningBox = false;
                state.afterAuthPage = nextPage;
            })

        }
    },

})