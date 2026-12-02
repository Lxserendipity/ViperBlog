<template>
	<div class="min-h-full w-full min-w-0 overflow-x-hidden px-3 sm:px-8 xl:px-30">
		<div class="mb-10 pt-20 text-2xl xl:pt-15">
			<svg
				xmlns="http://www.w3.org/2000/svg"
				width="30"
				height="30"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2"
				stroke-linecap="round"
				stroke-linejoin="round"
				class="mr-2 inline-block cursor-pointer align-middle transition-all duration-500 hover:scale-110"
				@click="router.back()"
			>
				<polyline points="15 18 9 12 15 6" />
			</svg>
			页面编辑
		</div>
		<div class="grid min-w-0 gap-5 px-0 sm:px-5">
			<div>
				<label
					for="account"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					标题
				</label>
				<input
					v-model="articleData.articleInfo.title"
					placeholder="标题 30字以内"
					type="text"
					maxlength="30"
					required
					id="title"
					class="w-full max-w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>

			<div>
				<label
					for="tags"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					标签
					<span class="m-5"></span>
					<span class="text-sm text-gray-500"
						>*标签以英文标点 <span class="text-2xl text-amber-700">，</span>分割</span
					>
				</label>
				<input
					v-model="tagsString"
					placeholder="标签 不超过10个标签，每个标签不超过10字符"
					maxlength="109"
					type="text"
					id="tags"
					required
					class="w-full max-w-100 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
				/>
			</div>

			<div>
				<label
					for="readingTime"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					建议阅读时间 (分钟)
				</label>
				<div class="relative">
					<input
						v-model="articleData.articleInfo.readingTime"
						placeholder="不超过750"
						type="number"
						min="1"
						max="750"
						id="readingTime"
						required
						class="relative w-35 rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
					/>
					<span class="pointer-events-none absolute top-[10.1px] left-24 text-gray-600"
						>分钟</span
					>
				</div>
			</div>
			<div>
				<label
					for="summary"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					简介
				</label>
				<div class="relative">
					<textarea
						v-model="articleData.articleInfo.summary"
						placeholder="简介 200字以内,必填项"
						type="text"
						id="summary"
						required
						maxlength="200"
						class="h-auto w-full resize-none overflow-hidden rounded-xl border border-gray-400 bg-white/80 px-3.5 py-2.5 pb-8 text-gray-900 transition focus:border-gray-900 focus:ring-2 focus:ring-gray-900/10 focus:outline-none"
					/>
					<span
						class="pointer-events-none absolute right-3 bottom-3 text-gray-600"
						:class="textLength"
					>
						{{ articleData.articleInfo.summary.length }} / 200
					</span>
				</div>
			</div>
			<div>
				<label
					for="cover"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					封面图片
					<button
						type="submit"
						class="focus:shadow:xl ml-5 h-8 w-20 transform cursor-pointer rounded-lg bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-md focus:bg-gray-900 focus:ring-1 focus:ring-gray-900 focus:ring-offset-1 active:scale-95"
						@click="displayUploadImg = true"
					>
						上传图片
					</button>
				</label>
				<div class = "w-90 h-auto mt-1">
					<img 
						v-show = "coverIsValid"
						@load="coverIsValid = true"
						@error="coverIsValid = false"
						:src = "`${nowTempCoverUrl}`" class ="rounded-xl mt-1"></img>
					<div v-show="!coverIsValid" class = "text-lg mt-10 underline">
						图片无效或未添加
					</div>
				</div>
			
			</div>
			<div class = ' border-b-2 border-gray-200/90 my-3 mt-9'></div>
			<div class = "h-full w-full ">
				<div
					for="summary"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					正文
			</div>
				<div class="h-[90vh] mt-3">
					<MdEditor
						:style="{ height: '100%', flex: 1, minHeight: '0', width: '100%' }"
						v-model="state.content"
						:theme="state.theme"
						:previewTheme="state.preview"
						@onUploadImg="onUploadImg"
					/>
				</div>
			</div>
			<div class="grid h-20 w-full justify-end items-center mb-5">
				<button
				@click = "updateArticleData()"
				class="text-xl focus:shadow:lg h-11 w-30 transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
			>
				保存
			</button>
			</div>
		</div>
	</div>
	<div v-if = "displayUploadImg">
		<UploadImg :is-fixed="true" :width-rate="3" :height-rate="2" @accept="gotCover" @close = "displayUploadImg = false"></UploadImg>
	</div>
	
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getArticleDetails, updateArticle } from "../api/Article";
import { useStores } from "../pinia/Stores";
import { MdEditor, type Themes } from "md-editor-v3";
import "md-editor-v3/lib/style.css";
import UploadImg from "../components/pop-up/UploadImg.vue";
import { blobToUniquePng } from "../service/FileSave";
import { uploadFile } from "../api/OtherServer.ts";
import { validateArticleInput, validateCoverLink, validateURL } from "../service/ArticleAuthorization";
import { checkImg } from "../service/FileCheck.ts";
const displayUploadImg = ref(false)
const isUploadNewImg = ref(false);
const textLength = computed(() => {
	if (articleData.value.articleInfo.summary.length >= 190) {
		return "text-red-900";
	}
});
const tagsString = computed({
  get() {
    return articleData.value.articleInfo.tags.join(",")
  },
  set(val) {
    articleData.value.articleInfo.tags = val.split(",").map(t => t.trim()).filter(Boolean)
  }
})
const router = useRouter();
const { MBox, AppFlow } = useStores();
const route = useRoute();
const targetArticleID = ref<string>(
	Array.isArray(route.params.articleID) ? route.params.articleID[0] : route.params.articleID
);
const coverIsValid = ref(true);
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const nowTempCoverUrl = ref("")
const imgFile = ref<Blob>()
const articleData = ref({
	authorInfo: {
		authorNickname: "",
		authorUsername: "",
		authorAvatarLink: "",
		is_following: false,
	},
	articleInfo: {
		articleId: 0,
		title: "",
		publishedDateTime: "YY-MM-DD HH:MM:SS",
		category: "",
		tags: ["",""],
		summary: "",
		URL: "",
		updateDataTime: "YY-MM-DD HH:MM:SS",
		coverLink: "",
		readingTime: 20,
	},
});

const state = reactive({
	content: "",
	theme: "light" as Themes,
	preview: "vuepress" as Themes,
});

const mdResources = ref<{
	files : Array<File>,
	urls : Array<string>
}>({
	files :[],
	urls:[]
})


const onUploadImg = async (files:Array<File>, callback:any) => {
	let tempUrls:Array<String> = []
	for (const file of files){
		if(!checkImg(file)){
			continue;
		}
		const url = URL.createObjectURL(file);
		mdResources.value.files.push(file);
		mdResources.value.urls.push(url);
		tempUrls.push(url);
	}
	callback(tempUrls.map((item) => item));
}

function gotCover(img:Blob){
	nowTempCoverUrl.value = URL.createObjectURL(img);
	imgFile.value = img;
	displayUploadImg.value = false;
	isUploadNewImg.value = true;
}
async function uploadCover() {
	const pngFile = blobToUniquePng(imgFile.value as Blob)
	const coverData = new FormData()
	coverData.append("files", pngFile) // 文件
	coverData.append("resource", "article")
	coverData.append("objectId", targetArticleID.value)
	coverData.append("subType", "cover")
	const response = await uploadFile(coverData)
	console.log(response)
	const urls = response.data.data.urls
	if(urls)
		articleData.value.articleInfo.coverLink = urls[0];
}
async function uploadMarkdown() {
	//先传资源
	if(mdResources.value.files.length){
		const mdResData = new FormData();
		mdResData.append("resource", "article");
		mdResData.append("objectId", articleData.value.articleInfo.articleId.toString());
		mdResData.append("subType", "resources");
		mdResData.append("clearFolder", "false");
		mdResources.value.files.forEach((file) => {
			const pngFile = blobToUniquePng(file);
			mdResData.append("files", pngFile); // 多次 append 同一个 key
		});
		const resResponse = await uploadFile(mdResData);
		const newUrls = resResponse.data.data.urls;
		newUrls.forEach((newUrl:string, index:number) => {
			let oldUrl = mdResources.value.urls[index];
			oldUrl = oldUrl.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
			const regex = new RegExp(oldUrl, "g");
			const fullNewUrl = `${resourcesURL}${newUrl}`;
			console.log(fullNewUrl,oldUrl)
			state.content = state.content.replace(regex, fullNewUrl);
		});
	}
	
	const uuid = crypto.randomUUID();
	const file = new File([state.content], `${uuid}.md`, { type: "text/markdown" });
	const mdData = new FormData()
	mdData.append("files", file) // 文件
	mdData.append("resource", "article")
	mdData.append("objectId", targetArticleID.value)
	mdData.append("subType", "markdown")
	const response = await uploadFile(mdData)
	console.log(response)
	const urls:string = response.data.data.urls 
	console.log('urls:',urls)
	if(urls)
		articleData.value.articleInfo.URL = urls[0];
}
async function updateArticleData(){
	try{
		const checkInfo = validateArticleInput(articleData.value.articleInfo);
		if (checkInfo) {
			MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
			return;
		} 
		if(imgFile.value){
			await uploadCover();
			const checkCover = validateCoverLink(articleData.value.articleInfo.coverLink)
			if(checkCover){
				MBox.useMsgBox('Warning', '封面图片错误', checkCover);
				return;
			}
		}
		await uploadMarkdown();
		const checkMarkdown = validateURL(articleData.value.articleInfo.URL)
		if(checkMarkdown){
			MBox.useMsgBox('Warning', '创建文章链接错误', checkMarkdown);
			return;
		}
		console.log("数据",articleData.value.articleInfo)
		await updateArticle(targetArticleID.value,articleData.value.articleInfo)
		MBox.useMsgBox("Accept", "更新成功", "文章更新成功");
		router.replace(`/article/${targetArticleID.value}`)
	}
	catch (error: any) {
		const code = error?.response?.data?.code;

		switch (code) {
		case 100102: {
			MBox.useMsgBox("Error", "输入格式错误", '请检查您的输入');
			break;
		}
		case 700100:{
			MBox.useMsgBox("Error", "上传失败", "上传参数缺失");
			break;
		}
		case 700101:{
			MBox.useMsgBox("Error", "上传失败", "未知错误，请联系管理员");
			break;
		}
		case 100106:{
			MBox.useMsgBox("Error", "用户登录态失效", "请刷新重试");
			break;
		}
		case 500103:{
			MBox.useMsgBox("Error", "数据库未知错误", "未知错误，请联系管理员");
			break;
		}
		case 200101:{
			MBox.useMsgBox("Error", "系统错误", "未知错误，请联系管理员");
			break;
		}
		case 200100:{
			MBox.useMsgBox("Error", "文章不存在", "请检查文章是否已被删除或联系管理员");
			break;
		}
		default:
			MBox.useMsgBox("Error", "更新失败", "发生未知错误，请联系管理员");
			break;
		}
	}
}

async function getArticleData(ID: string) {
	try {
		const response = await getArticleDetails(ID);
		articleData.value = response.data.data;
		// 同 ArticleCreate.vue：URL 已含前导斜杠，不要重复添加
		state.content = await fetch(`${resourcesURL}${articleData.value.articleInfo.URL}`).then((res) =>
			res.text()
		);
		nowTempCoverUrl.value = `${resourcesURL}${articleData.value.articleInfo.coverLink}`;
	} catch (error: any) {
		const code = error.response.data.code;
		if (code == 500103) {
			MBox.useMsgBox("Error", "数据库错误", "请联系管理员");
		}
	}
}

onMounted(() => {
	getArticleData(targetArticleID.value);
	AppFlow.closeTopBar = true;
	// window.addEventListener("resize", handleResize);
});
</script>

<style scoped lang="scss">
input[type="number"]::-webkit-inner-spin-button,
input[type="number"]::-webkit-outer-spin-button {
	-webkit-appearance: none;
	margin: 0;
}
</style>

