import { getFollowList } from "../api/User";
import { useStores } from "../pinia/Stores";
export interface Follow {
    username: string
    nickname: string
}
export interface DataFormat{
    followersList:Array<Follow>,
    followersNumber:number,
    followingList:Array<Follow>,
    followingNumber:number,
    followingStatus:boolean,
}
async function get_follow(targetUsername:string){
    
    let {MBox,GUInfo} = useStores();
    let followersNumber = 0;
    let followingNumber = 0;
    let followingList:Array<Follow> = [];
    let followersList:Array<Follow> = [];
    let followingStatus = false;
    await getFollowList(targetUsername)
        .then(response => {
            followersList = response.data.data.followers;
            followersNumber = followersList.length;
            followingList = response.data.data.following;
            followingNumber = followingList.length;
            if (followersList.some((user: any) => user.username == GUInfo.username)) {
                followingStatus = true
            }
        })
        .catch(error => {
            if (error.response.data.code == 100106) {
                MBox.useMsgBox('Error', '用户不存在', "请联系管理员100106")
            }
            if (error.response.data.code == 100104 || error.response.data.code == 100105) {
                MBox.useMsgBox('Error', '用户登录态失效', "请重新登陆")
            }
        })
    const data:DataFormat = {
        followersList:followersList,
        followersNumber:followersNumber,
        followingList:followingList,
        followingNumber:followingNumber,
        followingStatus:followingStatus,
    }
    return data
}
export default get_follow