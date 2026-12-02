<template>
	<div class="home-page flex w-full flex-1 flex-col bg-gray-900">
		<div class="home-tabs grid min-h-[25svh] items-end justify-start px-65 pt-20">
			<nav aria-label="首页文章" class="grid w-83 grid-cols-4 gap-1 rounded-2xl border-2 border-gray-500 p-1 text-xl text-white">
				<button
					v-for="entry in tabs" :key="entry.key" type="button" :aria-pressed="feed === entry.key"
					class="w-full cursor-pointer rounded-xl px-1 py-2 text-center hover:bg-gray-600"
					:class="{ 'bg-gray-700': feed === entry.key }" @click="selectFeed(entry.key)"
				>{{ entry.label }}</button>
			</nav>
		</div>
		<nav v-if="feed === 'recommendations'" aria-label="首页专栏" class="home-columns">
			<RouterLink to="/columns" class="column-index">专栏</RouterLink>
			<div class="column-links">
				<RouterLink v-for="column in columns" :key="column.id" :to="{ path: '/columns', query: { column: column.id } }">
					{{ column.name }}
				</RouterLink>
			</div>
		</nav>
		<main class="feed-panel" :aria-busy="loading" :class="{ 'feed-secondary': feed !== 'recommendations' }">
			<div v-if="feed === 'search'" class="mx-auto max-w-5xl px-4 pb-6 text-white">
				<label class="block pb-2" for="article-search">搜索标题、摘要或标签</label>
				<input id="article-search" v-model="searchText" type="search" maxlength="80"
					placeholder="输入关键词，多词以空格分隔"
					class="w-full max-w-xl rounded-xl border border-gray-500 bg-gray-800 px-4 py-2"/>
			</div>
			<RecommendationsArticlesView
				v-if="feed === 'recommendations' && articles.length"
				:articles="articles" :list-articles="articles"
			>
				<FeedPagination :page="page" :pages="pages" @select="selectPage"/>
			</RecommendationsArticlesView>
			<section v-else class="feed-results px-4 py-7 sm:py-10" :class="{
				'recommendation-status': feed === 'recommendations',
				'feed-empty': !articles.length,
			}">
				<div class="mx-auto max-w-[60rem]">
					<p v-if="feed === 'followings' && !GUInfo.isLogin" class="feed-status">
						<button class="underline" @click="AppFlow.toPage('Login')">登录</button>后查看关注的作者发布的文章。
					</p>
					<p v-else-if="failure" role="alert" class="feed-status">文章加载失败。<button class="underline" @click="loadPage">重试</button></p>
					<div v-else-if="loading" class="feed-placeholder">
						<p v-if="slowRequest" role="status" class="feed-status">正在加载文章…</p>
					</div>
					<p v-else-if="!articles.length" class="feed-status">
						{{ feed === "search" && !searchText.trim() ? "输入关键词以搜索文章。" : feed === "official" ? "暂无官方公告。" : "暂无文章。" }}
					</p>
					<div v-else-if="feed === 'followings'" class="feed-content grid gap-9">
						<section v-for="group in authorGroups" :key="group.author.articleId">
							<h2 class="mb-3 text-lg font-semibold text-gray-800">
								<RouterLink class="inline-flex max-w-full items-center gap-2 hover:underline" :to="`/profile/${encodeURIComponent(group.author.authorUsername)}`">
									<img :src="`${resourcesURL}${group.author.authorAvatarLink || defaultAvatar}`" @error="useDefaultAvatar"
										class="size-9 shrink-0 rounded-full bg-gray-200 object-cover" alt="" />
									<span class="min-w-0">
										<span class="block truncate leading-tight">{{ group.author.authorNickname }}</span>
										<small class="block truncate font-normal text-gray-500">@{{ group.author.authorUsername }}</small>
									</span>
									<UserTitle :title="group.author.authorTitle" :title-type="group.author.authorTitleType" />
								</RouterLink>
							</h2>
							<div class="grid gap-3">
								<ArticleListCard v-for="item in group.items" :key="item.articleId" :item="item" horizontal grouped />
							</div>
						</section>
					</div>
					<div v-else class="feed-content grid gap-5">
						<ArticleListCard v-for="item in articles" :key="item.articleId" :item="item" horizontal />
					</div>
					<FeedPagination v-if="articles.length" :page="page" :pages="pages" @select="selectPage"/>
				</div>
			</section>
		</main>
		<div class="footer-space" :class="{ 'after-results': feed !== 'recommendations' && articles.length }">
			<footer class="grid w-full justify-center gap-2 py-4 text-center text-white">
				<div>© LxsBBS</div>
				<a v-if="filing" href="https://beian.miit.gov.cn/" class="text-center">{{ filing }}</a>
			</footer>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { feedPageSize, getArticleFeed, type ArticleFeed, type ArticleListItem } from "../api/Article";
import UserTitle from "../components/profile/UserTitle.vue";
import { filing } from "../api/Site";
import { getColumns, type ArticleColumn } from "../api/Columns";
import ArticleListCard from "../components/home-view/ArticleListCard.vue";
import FeedPagination from "../components/home-view/FeedPagination.vue";
import RecommendationsArticlesView from "../components/home-view/RecommendationsArticlesView.vue";
import { useStores } from "../pinia/Stores";

defineOptions({ name: "HomePage" });

const tabs: { key: ArticleFeed; label: string }[] = [
	{ key: "recommendations", label: "推荐" },
	{ key: "followings", label: "关注" },
	{ key: "search", label: "搜索" },
	{ key: "official", label: "公告" },
];
const route = useRoute();
const router = useRouter();
const { GUInfo, AppFlow } = useStores();
const feed = ref<ArticleFeed>("recommendations");
const columns = ref<ArticleColumn[]>([]);
watch(() => route.name === "home" && feed.value === "recommendations", (visible, _, onCleanup) => {
	if (!visible) return;
	const request = new AbortController();
	onCleanup(() => request.abort());
	getColumns(request.signal).then(({ data }) => {
		if (!request.signal.aborted) columns.value = data.data;
	}).catch(() => { /* The directory link remains available if this preview cannot load. */ });
}, { immediate: true });
const searchText = ref("");
const articles = ref<ArticleListItem[]>([]);
const loading = ref(false);
const failure = ref(false);
const slowRequest = ref(false);
const resourcesURL = import.meta.env.VITE_RESOURCES_URL ?? "";
const defaultAvatar = "/Resources/user/default/avatar/DefaultUserAvatar.png";
function useDefaultAvatar(event: Event) {
	const image = event.target as HTMLImageElement;
	if (!image.src.endsWith(defaultAvatar)) image.src = resourcesURL + defaultAvatar;
}
const total = ref(0);
const pages = computed(() => Math.ceil(total.value / feedPageSize));
const page = ref(1);
const authorGroups = computed(() => {
	const groups: { author: ArticleListItem; items: ArticleListItem[] }[] = [];
	for (const article of articles.value) {
		const last = groups[groups.length - 1];
		if (last?.author.authorUsername === article.authorUsername) last.items.push(article);
		else groups.push({ author: article, items: [article] });
	}
	return groups;
});
let controller: AbortController | undefined;
let timer: number | undefined;
let loadingTimer: number | undefined;
let activeKey = "";
let pageDestination = "";

function selectFeed(next: ArticleFeed) {
	if (next !== feed.value) void router.push({ name: "home", query: next === "recommendations" ? {} : { tab: next } });
}

function pageLocation(next: number) {
	return { name: "home", query: { ...route.query, page: next > 1 ? String(next) : undefined } };
}

function selectPage(next: number) {
	if (next < 1 || next > pages.value) return;
	const location = pageLocation(next);
	pageDestination = router.resolve(location).fullPath;
	void router.push(location);
}

watch([() => route.fullPath, () => GUInfo.username, () => GUInfo.isLogin, () => AppFlow.feedRevision], () => {
	window.clearTimeout(timer);
	if (route.name !== "home") {
		pageDestination = "";
		return;
	}
	const nextFeed = tabs.find(entry => entry.key === route.query.tab)?.key ?? "recommendations";
	const nextSearch = nextFeed === "search" && typeof route.query.q === "string" ? route.query.q : "";
	const rawPage = route.query.page;
	if (rawPage !== undefined && (typeof rawPage !== "string" || !/^[1-9]\d{0,5}$/.test(rawPage))) {
		void router.replace(pageLocation(1));
		return;
	}
	const nextPage = Number(rawPage ?? 1);
	const key = JSON.stringify([nextFeed, nextSearch, nextPage, GUInfo.isLogin ? GUInfo.username : "", AppFlow.feedRevision]);
	searchText.value = nextSearch;
	if (key === activeKey) return;
	activeKey = key;
	feed.value = nextFeed;
	if (nextFeed !== "recommendations") {
		AppFlow.switchTopBar = false;
		AppFlow.closeTopBar = false;
	}
	page.value = nextPage;
	controller?.abort();
	window.clearTimeout(loadingTimer);
	slowRequest.value = false;
	controller = undefined;
	articles.value = [];
	total.value = 0;
	loading.value = false;
	failure.value = false;
	if ((nextFeed !== "search" || nextSearch.trim()) && (nextFeed !== "followings" || GUInfo.isLogin)) void loadPage();
}, { immediate: true });

watch(searchText, text => {
	window.clearTimeout(timer);
	if (route.name !== "home" || feed.value !== "search" || text.trim() === (route.query.q ?? "")) return;
	timer = window.setTimeout(() => {
		void router.replace({ name: "home", query: { tab: "search", ...(text.trim() ? { q: text.trim() } : {}) } });
	}, 300);
});

onBeforeUnmount(() => {
	controller?.abort();
	window.clearTimeout(loadingTimer);
	window.clearTimeout(timer);
});

async function loadPage() {
	const request = new AbortController();
	controller = request;
	slowRequest.value = false;
	loadingTimer = window.setTimeout(() => { slowRequest.value = true; }, 250);
	loading.value = true;
	failure.value = false;
	const location = route.fullPath;
	try {
		const result = await getArticleFeed(feed.value, page.value, searchText.value.trim(), request.signal);
		if (controller !== request) return;
		total.value = result.total;
		if (page.value > Math.max(1, pages.value)) {
			if (route.fullPath === location) void router.replace(pageLocation(Math.max(1, pages.value)));
			else activeKey = "";
			return;
		}
		articles.value = result.items;
		if (pageDestination === location && feed.value === "recommendations") {
			await nextTick();
			if (route.fullPath === location) {
				document.querySelector(".more-grid")?.scrollIntoView({ block: "start", behavior: "instant" });
			}
		}
	} catch {
		if (controller === request) failure.value = true;
	} finally {
		if (controller === request) {
			window.clearTimeout(loadingTimer);
			loading.value = false;
			pageDestination = "";
		}
	}
}
</script>

<style scoped>
@media (prefers-reduced-motion: no-preference) {
	.feed-content { animation: feed-enter 150ms ease-out; }
	@keyframes feed-enter { from { opacity: .8; } }
}
.footer-space { position: relative; flex: 1 0 7rem; min-height: 7rem; }
.footer-space footer { position: absolute; bottom: 0; background: var(--color-gray-900); padding-bottom: 1.25rem; }
.after-results { container: footer-space / size; }
@container footer-space (height > 7rem) {
	footer::before { content: ""; position: absolute; inset: auto 0 100%; height: calc(100cqh - 100%); background: #fbfbf2; }
}
.feed-placeholder { min-height: 12rem; }
.home-columns { display: flex; align-items: center; gap: 1rem; padding: 1rem 4vw 0 16.25rem; color: #d1d5db; }
.column-index { flex: none; color: white; font-weight: 600; }
.column-links { display: flex; min-width: 0; gap: .5rem; overflow-x: auto; }
.column-links a { flex: none; max-width: min(20rem, 65vw); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; padding: .45rem .8rem; border-radius: .65rem; background: #253042; }
.home-columns a:hover { color: white; text-decoration: underline; }
.feed-results { background: #fbfbf2; }
.feed-results.feed-empty { background: transparent; }
.feed-empty .feed-status { color: #d1d5db; }
.recommendation-status { min-height: 72vh; background: var(--color-gray-900); }
.recommendation-status .feed-status { color: #d1d5db; }
.feed-results:not(.feed-empty) { min-height: 0; }
.feed-secondary { padding-top: clamp(1.5rem, 3vw, 3rem); }
.feed-status { padding-block: 1rem; text-align: center; color: #4b5563; }
@media (max-width: 1199px), (pointer: coarse) {
	.home-columns { padding: .75rem 1rem 0; gap: .65rem; font-size: .9rem; }
	.home-tabs { padding: 5rem 1rem 0; }
	.home-tabs nav { width: min(100%, 20.75rem); }
}
</style>
