<template>
	<div class="min-h-full w-full text-white">
		<!-- 上框架 -->
		<div class="article-hero h-auto w-full bg-gray-900 px-65 pt-30">
			<div class="grid grid-row-1 grid-cols-[auto_auto] w-full">
				<!-- tool -->
				<div
					class="grid w-34 cursor-pointer place-items-center overflow-hidden rounded-lg border border-gray-500 px-4 transition-all"
					@click="router.back()"
				>
					<div
						class="group grid h-9  grid-cols-[15px_80px_15px] place-items-center gap-5"
					>
						<span
							class="w-full h-7 text-xl transition-all duration-400 group-hover:-translate-x-10"
						>
							<
						</span>
						<span class="w-20 transition-all duration-800 group-hover:-translate-x-7">
							返回上页
						</span>
						<span
							class="h-7 text-xl text-[#FCA311] transition-all duration-1000 group-hover:-translate-x-11"
						>
							<
						</span>
					</div>
				</div>
				<div
					v-if="articleData.articleInfo.canManage"
					class="inline-flex h-9 items-center justify-end "
				>
					<button
						@click.stop="
							router.push(`/article/editor/${articleData.articleInfo.articleId}`)
						"
						class="focus:shadow:lg h-9 w-23 transform cursor-pointer rounded-lg border border-gray-500 text-white transition duration-250 ease-in-out hover:scale-105 hover:shadow-xl focus:ring-1 focus:ring-offset-2 active:scale-95"
					>
						修改文章
					</button>
				</div>
			</div>
			<!-- <div class="grid h-full w-full grid-cols-1 grid-rows-[auto_auto_auto]"> -->
			<div class="article-heading mb-10 pt-20 text-[70px] leading-tight break-words">
				{{ articleData.articleInfo.title }}
			</div>
			<div>
				<div
					v-for="(tag, index) in articleData.articleInfo.tags"
					:key="index"
					class="mr-2 mb-2 inline-block"
				>
					<span
						class="font-ellipsis text-md max-w-30 overflow-hidden rounded-md bg-blue-100 px-3 py-1 text-ellipsis whitespace-nowrap text-blue-800"
					>
						{{ tag }}
					</span>
				</div>
				<div class="article-meta mt-10 flex justify-between">
					<!-- 用户组件，要加关注按钮和点击跳转 -->
					<div>
						<div
							class="flex cursor-pointer items-center"
							@click="
								router.push(`/Profile/${articleData.authorInfo.authorUsername}`)
							"
						>
							<img
								:src="`${resourcesURL}${articleData.authorInfo.authorAvatarLink}`"
								alt="Author Avatar"
								class="h-10 w-10 rounded-full border-2 border-gray-300 bg-gray-300 object-cover"
							/>
							<div class="ml-3">
								<div class="text-md font-semibold">
									{{ articleData.authorInfo.authorNickname }}
									<UserTitle :title="articleData.authorInfo.title" :title-type="articleData.authorInfo.titleType" />
								</div>
								<div class="text-sm text-gray-500">
									@{{ articleData.authorInfo.authorUsername }}
								</div>
							</div>
							<button
								type="submit"
								class="focus:shadow:md ml-10 grid h-7 w-17 transform cursor-pointer place-items-center rounded-md bg-[#276FBF] text-[15px] text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-[#1e5390] hover:shadow-lg focus:bg-[#153a64] active:scale-95 disabled:bg-gray-300 disabled:text-gray-800 disabled:hover:scale-100 disabled:hover:shadow-none"
								@click.stop="followingTargetUser()"
								:disabled="isFollowingAuthor"
								v-if="
									GUInfo.isLogin &&
									articleData.authorInfo.authorUsername != GUInfo.username
								"
							>
								{{ targetFollowDesc }}
							</button>
						</div>
					</div>

					<div class="text-md mt-auto items-end">
						<div class="inline-block text-gray-500">
							{{ articleData.articleInfo.readingTime }}min
						</div>
						<div class="mx-5 inline-block text-gray-500/50">/</div>
						<div class="inline-block text-gray-500">
							{{ articleData.articleInfo.publishedDateTime }}
						</div>
					</div>
				</div>
				<div class="mt-10">
					{{ articleData.articleInfo.summary }}
				</div>
				<div class="grid h-30 place-items-center">
					<svg
						v-show="AppFlow.scrollTop <= 100"
						class="animate-bounce"
						xmlns="http://www.w3.org/2000/svg"
						width="30"
						height="30"
						viewBox="0 0 24 24"
						fill="none"
						stroke="currentColor"
						stroke-width="2"
						stroke-linecap="round"
						stroke-linejoin="round"
					>
						<polyline points="6 9 12 15 18 9" />
					</svg>
				</div>
			</div>
		</div>

		<div
			class="article-body mx-auto mt-20 grid min-h-100 grid-cols-[minmax(0,1fr)_260px] justify-between gap-15 overflow-hidden pb-30 text-black"
			id="article-content"
		>
			<!-- <div v-html="content" class="markdown-body"></div> -->
			<MdPreview
				v-model="content"
				previewTheme="cyanosis"
				class="markdown-body"
				codeTheme="stackoverflow"
			/>
			<div class="my-10 h-full" id="toc" v-if="toc.length > 0">
				<div
					class="h-auto w-65 rounded-xl bg-gray-200 p-3"
					:style="tocStyle() as CSSProperties"
				>
					<ScrollWrapper class="h-auto max-h-150 p-3">
						<nav>
							<ul>
								<li
									v-for="item in toc"
									:key="item.id"
									:style="{ marginLeft: (item.level - 1) * 12 + 'px' }"
								>
									<span
										@click="scrollTo(item.id)"
										:class="[
											'cursor-pointer hover:underline',
											activeId === item.id
												? 'font-bold text-orange-500'
												: 'text-blue-600',
										]"
									>
										{{ item.text }}
									</span>
								</li>
							</ul>
						</nav>
					</ScrollWrapper>
				</div>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch, type CSSProperties } from "vue";
import { useRoute, useRouter } from "vue-router";
import { getArticleDetails } from "../api/Article";
import { useStores } from "../pinia/Stores";
import UserTitle from "../components/profile/UserTitle.vue";
import type { UserTitle as TitleData } from "../api/Admin";
import ScrollWrapper from "../components/wrappers/ScrollWrapper.vue";
import { md } from "../service/MarkdownIt";
import { isFollowingUser } from "../service/UserFollowHandler";
import { MdPreview } from "md-editor-v3";
import "md-editor-v3/lib/style.css";
import "highlight.js/styles/stackoverflow-light.css";

const activeId = ref("");
let headingObserver: IntersectionObserver | undefined;
let mounted = true;

const tocTop = ref(0);
const tocLeft = ref(0);
const tocMove = ref(0);

const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const { MBox, AppFlow, GUInfo } = useStores();
const route = useRoute();
const router = useRouter();
const targetArticleID = ref<string>(
	Array.isArray(route.params.articleID) ? route.params.articleID[0] : route.params.articleID
);
const content = ref();
const toc = ref<{ id: string; text: string; level: number }[]>([]);
const isFollowingAuthor = ref(false);
const targetFollowDesc = computed(() => {
	if (isFollowingAuthor.value) {
		return "已关注";
	} else return "+ 关注";
});
const articleData = ref({
	authorInfo: {
		authorNickname: "",
		authorUsername: "",
		authorAvatarLink: "Recources",
		is_following: false,
		title: null as TitleData["title"],
		titleType: "normal" as TitleData["titleType"],
	},
	articleInfo: {
		articleId: 0,
		title: "",
		publishedDateTime: "YY-MM-DD HH:MM:SS",
		category: "",
		tags: ["", ""],
		summary: "",
		URL: "/Resources/article/default/markdown/Default.md",
		updateDataTime: "YY-MM-DD HH:MM:SS",
		coverLink: "",
		readingTime: 20,
		canManage: false,
	},
});

function scrollTo(id: string) {
	const el = document.getElementById(id);
	if (el) {
		el.scrollIntoView({ behavior: "smooth", block: "start" });
	}
}

function tocStyle() {
	const el = document.getElementById("toc");
	if (el && AppFlow.scrollTop > tocMove.value) {
		const rect = el.getBoundingClientRect();
		tocTop.value = Math.max(rect.top, 70);
	}
	if (AppFlow.scrollTop > tocMove.value) {
		return {
			position: "fixed",
			top: tocTop.value + "px",
			Left: tocLeft.value + "px",
		};
	} else {
		return {};
	}
}
async function followingTargetUser() {
	await GUInfo.followingUser(articleData.value.authorInfo.authorUsername);
	isFollowingAuthor.value = await isFollowingUser(articleData.value.authorInfo.authorUsername);
}
function ArticleDrawer(target: any) {
	const headingRegex = /^(#{1,6})\s+(.*)$/gm;
	const matches = [...content.value.matchAll(headingRegex)];
	toc.value = matches.map(([, hashes, title]) => {
		const id = title.replace(/\s+/g, "-").toLowerCase();
		return { id, text: title, level: hashes.length };
	});
	// 给标题加 id
	const rendered = md
		.render(target)
		.replace(/<h([1-6])>(.*?)<\/h\1>/g, (_match, level, inner) => {
			const id = inner.replace(/\s+/g, "-").toLowerCase();
			return `<h${level} id="${id}">${inner}</h${level}>`;
		});

	target = rendered;
	nextTick(() => {
		if (!mounted) return;
		headingObserver?.disconnect();
		const observer = headingObserver = new IntersectionObserver(
			(entries) => {
				entries.forEach((entry) => {
					if (entry.isIntersecting) {
						activeId.value = entry.target.id;
					}
				});
			},
			{ rootMargin: "0px 0px -70% 0px", threshold: 0 }
		);
		toc.value.forEach((item) => {
			const el = document.getElementById(item.id);
			if (el) observer.observe(el);
		});
		const el = document.getElementById("toc");
		if (el) {
			const rect = el.getBoundingClientRect();
			tocLeft.value = rect.left;
		}
		const el2 = document.getElementById("article-content");
		if (el2) {
			const rect = el2.getBoundingClientRect();
			tocMove.value = rect.top - 70;

		}
	});
	return target;
}
async function getArticleData(ID: string) {
	try {
		const response = await getArticleDetails(ID);
		articleData.value = response.data.data;
		if(GUInfo.isLogin){
			isFollowingAuthor.value = await isFollowingUser(
				articleData.value.authorInfo.authorUsername
			);
		}
		else{
			isFollowingAuthor.value = false;
		}
		content.value = await fetch(`${resourcesURL}${articleData.value.articleInfo.URL}`).then(
			(res) => res.text()
		);
		content.value = ArticleDrawer(content.value);
		md.render(content.value);
	} catch (error: any) {
		const code = error?.response?.data?.code;
		if (code == 500103) {
			MBox.useMsgBox("Error", "数据库错误", "请联系管理员");
		}
	}
}

onMounted(() => void getArticleData(targetArticleID.value));
onUnmounted(() => { mounted = false; headingObserver?.disconnect(); });
watch(
	() => AppFlow.scrollTop,
	(newVal: number) => {
		if (newVal > 650) {
			AppFlow.switchTopBar = true;
		} else {
			AppFlow.switchTopBar = false;
		}
	}
);
</script>

<style scoped lang="scss">
.article-body { width: min(calc(100% - 3rem), 68rem); }
.article-body .markdown-body { min-width: 0; width: min(100%, 44rem); margin-inline: auto; }

@media (max-width: 1199px) {
	.article-hero { padding-inline: clamp(1rem, 5vw, 8rem); }
	.article-heading { padding-top: 2rem; font-size: clamp(2rem, 7vw, 4.375rem); }
	.article-body { gap: 2rem; }
}
@media (max-width: 900px), (pointer: coarse) {
	.article-hero { padding-top: 5rem; }
	.article-meta { flex-wrap: wrap; align-items: center; gap: 0.75rem; }
	.article-meta button { margin-inline-start: 0.5rem; }
	.article-body { width: min(calc(100% - 2rem), 44rem); grid-template-columns: minmax(0, 1fr); margin-top: 2rem; }
	#toc { display: none; }
	.markdown-body { overflow-wrap: anywhere; }
}
</style>

<style lang="scss">
.markdown-body {
	background-color: transparent !important;
}
.md-editor-preview pre code,
.md-editor-preview-wrapper pre code,
.md-editor-content pre code {
	padding-left: 0 !important;
	margin-left: 0 !important;
	text-indent: 0 !important;
}
h1,
h2,
h3,
h4,
h5,
h6 {
	scroll-margin-top: 80px; /* 留出 100px 距离 */
}

pre {
	scrollbar-width: thin;
	overflow: auto;
	width: 100%;
	scrollbar-color: transparent transparent;
	transition: all 0.5s;
}
pre:hover {
	scrollbar-color: rgba(78, 78, 78, 0.271) transparent;
	transition: all 0.5s;
}

pre::-webkit-scrollbar {
	// width: 100px;
	width: 2px;
}
pre::-webkit-scrollbar-track {
	background: transparent; /* 滚动条轨道背景 */
}
</style>
