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
			{{ announcement ? "新建公告" : "创建新文章" }}
		</div>
		<div class="grid min-w-0 gap-5 px-0 sm:px-5">
			<div>
				<label
					for="title"
					class="text-md ml-3 flex h-10 items-center font-medium text-gray-700"
				>
					标题
				</label>
				<input
					v-model="articleData.title"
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
						v-model="articleData.readingTime"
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
						v-model="articleData.summary"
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
						{{ articleData.summary.length }} / 200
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
				:disabled="publishing" @click="announcement ? submitAnnouncement() : createArticleData()"
				class="text-xl focus:shadow:lg h-11 w-30 transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
			>
				{{ announcement ? (publishing ? "发布中…" : "发布公告") : "保存" }}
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
import { useRouter } from "vue-router";
import { createArticle, publishAnnouncement, updateArticle } from "../api/Article";
import { useStores } from "../pinia/Stores";
import { MdEditor, type Themes } from "md-editor-v3";
import "md-editor-v3/lib/style.css";
import UploadImg from "../components/pop-up/UploadImg.vue";
import { blobToUniquePng } from "../service/FileSave";
import { uploadFile } from "../api/OtherServer.ts";
import { validateArticleInput, validateCoverLink, validateURL } from "../service/ArticleAuthorization";
import { checkImg } from "../service/FileCheck.ts";
const props = defineProps<{ announcement?: boolean }>();
const publishing = ref(false);
const displayUploadImg = ref(false)
const isUploadNewImg = ref(false);
const textLength = computed(() => {
	if (articleData.value.summary.length >= 190) {
		return "text-red-900";
	}
});
const tagsString = computed({
  get() {
    return articleData.value.tags.join(",")
  },
  set(val) {
    articleData.value.tags = val.split(",").map(t => t.trim()).filter(Boolean)
  }
})
const router = useRouter();
const { MBox, AppFlow } = useStores();
const coverIsValid = ref(true);
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const nowTempCoverUrl = ref("")
const imgFile = ref<Blob>()
const articleData = ref({
		title: "",
		category: "未分类",
		tags: [""],
		summary: "",
		URL: "/Resources/article/default/markdown/Default.md",
		coverLink: "",
		readingTime: props.announcement ? 2 : undefined,
});
const state = reactive({
	content:"",
	theme: "light" as Themes,
	preview: "cyanosis" as Themes,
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
async function uploadCover(articleId:number) {
	if(!imgFile.value){
		return;
	}
	const pngFile = blobToUniquePng(imgFile.value as Blob)
		const coverData = new FormData()
		coverData.append("files", pngFile) // 文件
		coverData.append("resource", "article")
		coverData.append("objectId", articleId.toString())
		coverData.append("subType", "cover")
		const response = await uploadFile(coverData)
		const urls = response.data.data.urls
		if(urls)
			articleData.value.coverLink = urls[0];
}
async function uploadMarkdown(articleId:number) {
	//先传资源
	if(mdResources.value.files.length){
		const mdResData = new FormData();
		mdResData.append("resource", "article");
		mdResData.append("objectId", articleId.toString());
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
	
	//再传文件
	const uuid = crypto.randomUUID();
	const file = new File([state.content], `${uuid}.md`, { type: "text/markdown" });
	const mdData = new FormData()
	mdData.append("files", file) // 文件
	mdData.append("resource", "article")
	mdData.append("objectId", articleId.toString())
	mdData.append("subType", "markdown")
	const response = await uploadFile(mdData)
	const urls:string = response.data.data.urls
	if(urls)
		articleData.value.URL = urls[0];
}
async function submitAnnouncement() {
	if (publishing.value) return;
	const { title, summary, tags, readingTime } = articleData.value;
	const check = validateArticleInput({ title, summary, tags, readingTime });
	if (check) {
		MBox.useMsgBox(check.msgType, check.Title, check.Text);
		return;
	}
	if (!state.content.trim() || !readingTime) {
		MBox.useMsgBox("Warning", "请补全公告", "请填写正文和阅读时间");
		return;
	}
	publishing.value = true;
	try {
		const data = new FormData();
		data.append("article", JSON.stringify({ title, summary, tags, readingTime, URL: "", coverLink: "" }));

		mdResources.value.files.forEach((file, index) => {
			const url = mdResources.value.urls[index];
			if (state.content.includes(url)) {
				data.append("imageUrls", url);
				data.append("images", file);
			}
		});
		data.append("content", state.content);
		if (imgFile.value) data.append("cover", blobToUniquePng(imgFile.value));
		await publishAnnouncement(data);
		MBox.useMsgBox("Accept", "发布成功", "公告已发布到首页");
		await router.replace("/admin/announcements");
	} catch (error: any) {
		MBox.useMsgBox("Error", "公告发布失败", error.response?.data?.message || "请稍后重试");
	} finally {
		publishing.value = false;
	}
}

async function createArticleData(){
	try{
		if(articleData.value.coverLink == ""){
			articleData.value.coverLink = '/Resources/article/default/cover/Default.png'
		}//先传采用默认元素
		const checkInfo = validateArticleInput(articleData.value);
		if (checkInfo) {
			MBox.useMsgBox(checkInfo.msgType, checkInfo.Title, checkInfo.Text);
			return;
		} 
		const response = await createArticle(articleData.value)
		
		const articleId = response.data.data.articleId
		console.log('id',articleId);
		console.log('数据',articleData.value)
		try{
			await uploadMarkdown(articleId);
			const checkMarkdown = validateURL(articleData.value.URL)

			await uploadCover(articleId);
			const checkCover = validateCoverLink(articleData.value.coverLink)

			if(!checkCover&&!checkMarkdown&&imgFile.value != undefined){
					await updateArticle(articleId,articleData.value)
					MBox.useMsgBox("Accept", "创建成功", "文章创建成功");
					router.replace(`/article/${articleId}`)
			}
			else{
				if(checkCover){
				articleData.value.coverLink = '/Resources/article/default/cover/Default.png'
				MBox.useMsgBox('Warning', '封面图片错误', checkCover);
				}
				if(checkMarkdown){
					articleData.value.URL = '/Resources/article/default/markdown/Default.md'
					MBox.useMsgBox('Warning', '创建文章链接错误', checkMarkdown);
				}	
				if(imgFile.value == undefined){
					articleData.value.coverLink = '/Resources/article/default/cover/Default.png'
					MBox.useMsgBox('Warning', '封面图片不能为空', '请上传封面图片');				
				}
				router.replace(`/article/editor/${articleId}`)
				await updateArticle(articleId,articleData.value)
			}
			//大概逻辑是首先上传部分数据并验证格式并创建帖子以默认文件方式，随后传输文件，在传输文件的过程中，如果出现文件有但传不上去,会报错，验证没传的文件若发现链接有问题，对应参数使用默认值不更新
		}catch(error){
			router.replace(`/article/editor/${articleId}`)
			throw error
		}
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
		default:
			MBox.useMsgBox("Error", "更新失败", "发生未知错误，请联系管理员");
			break;
		}
	}
}


onMounted(async () => {
	// URL 本身已经以 /Resources/ 开头，这里再补一个斜杠会拼出
	// http://host//Resources/... 的双斜杠路径（其它地方都是直接拼接）
	if (!props.announcement) state.content = await fetch(`${resourcesURL}${articleData.value.URL}`).then((res) =>
			res.text()
		);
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

