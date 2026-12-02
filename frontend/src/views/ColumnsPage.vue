<template>
	<main class="columns-page mx-auto w-full max-w-5xl px-4 pt-24 pb-24 sm:px-8" :class="{ administrative: mode !== 'browse' }">
		<AdminNav v-if="mode !== 'browse'" />
		<section class="min-w-0">
			<header class="mb-6 flex flex-wrap items-center justify-between gap-3">
				<h1 class="text-3xl font-semibold">{{ title }}</h1>
				<RouterLink v-if="mode === 'manage'" to="/columns" class="text-sm underline">浏览专栏</RouterLink>
				<RouterLink v-if="mode === 'announcements'" to="/admin/announcements/new" class="primary">新建公告</RouterLink>
				<RouterLink v-if="mode === 'articles'" to="/article/editor/new" class="primary">发布文章</RouterLink>
			</header>
			<form v-if="mode === 'manage'" class="toolbar" @submit.prevent="addColumn">
				<input v-model="name" required maxlength="255" aria-label="新专栏名称" placeholder="新专栏名称" />
				<button class="primary" :disabled="busy || !name.trim()">创建专栏</button>
			</form>
			<p v-if="indexError" role="alert">专栏加载失败。<button class="underline" @click="initialize">重试</button></p>
			<template v-if="usesColumns && columns.length">
				<nav class="mb-6 flex flex-wrap gap-2" aria-label="选择专栏">
					<button v-for="item in columns" :key="item.id" class="control column-choice"
						:aria-pressed="selected === item.id" :disabled="busy" @click="openColumn(item.id)">
						{{ item.name }} <span class="ml-1 text-xs opacity-75">{{ item.articleCount }} 篇</span>
					</button>
				</nav>
				<div class="mb-4 flex flex-wrap items-center justify-between gap-2">
					<h2 class="min-w-0 break-all text-xl font-semibold">{{ current?.name }}</h2>
					<button v-if="mode === 'manage'" class="text-sm text-red-700 underline" :disabled="busy" @click="removeColumn">删除专栏</button>
				</div>
			</template>
			<p v-if="usesColumns && !columns.length && !loading && !indexError">暂无专栏。</p>
			<template v-if="!usesColumns || current">
				<div v-if="mode === 'manage'" class="mb-4 flex flex-wrap gap-2">
					<button class="control" :aria-pressed="!adding" :disabled="busy" @click="showCandidates(false)">已收录</button>
					<button class="control" :aria-pressed="adding" :disabled="busy" @click="showCandidates(true)">添加文章</button>
				</div>
				<form v-if="mode !== 'browse'" class="toolbar" @submit.prevent="search">
					<select v-if="mode === 'articles'" v-model="draftField" class="control" aria-label="搜索范围">
						<option v-for="(label, value) in searchFields" :key="value" :value="value">{{ label }}</option>
					</select>
					<input v-model="draft" type="search" maxlength="80" aria-label="文章关键词" placeholder="输入关键词" />
					<button class="control" :disabled="busy">搜索</button>
				</form>
				<p v-if="mode === 'announcements'" class="mb-4 text-sm text-gray-600">发布的公告会显示在首页。也可以将官方作者的已有文章设为公告。</p>
				<p v-if="listError" role="alert">文章加载失败。<button class="underline" @click="load(page)">重试</button></p>
				<p v-else-if="loading" role="status">正在读取…</p>
				<p v-else-if="!articles.length" class="py-4 text-gray-600">{{ emptyText }}</p>
				<ul v-else class="grid gap-3">
					<li v-for="article in articles" :key="article.articleId">
						<ArticleListCard v-if="mode === 'browse'" :item="{ ...article, authorNickname: article.nickname || article.username }" horizontal />
						<div v-else class="article-line">
							<div class="min-w-0">
								<RouterLink :to="`/article/${article.articleId}`" class="font-medium break-words hover:underline">{{ article.title }}</RouterLink>
								<p class="mt-1 text-sm text-gray-600">{{ article.nickname || article.username }} · {{ article.publishedAt.slice(0, 10) }}</p>
							</div>
							<button v-if="mode === 'articles'" type="button" class="control shrink-0 text-red-700"
								:disabled="busy || !article.canManage" @click="removeArticle(article)">永久删除</button>
							<button v-else type="button" class="control shrink-0" :disabled="busy || !article.canManage"
								@click="editArticle(article)">{{ actionLabel(article) }}</button>
						</div>
					</li>
				</ul>
				<FeedPagination v-if="!loading && !listError" :page="page" :pages="pages" @select="load" />
			</template>
		</section>
	</main>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { isAxiosError } from "axios";
import AdminNav from "../components/layouts/AdminNav.vue";
import ArticleListCard from "../components/home-view/ArticleListCard.vue";
import FeedPagination from "../components/home-view/FeedPagination.vue";
import { useStores } from "../pinia/Stores";
import { deleteArticle } from "../api/Article";
import {
	createColumn, deleteColumn, getColumns, getColumnArticles, searchManagedArticles, setMembership,
	setAnnouncement, type ArticleColumn, type ColumnArticle,
} from "../api/Columns";

const props = defineProps<{ mode: "browse" | "manage" | "announcements" | "articles" }>();
const route = useRoute();
const router = useRouter();
const title = computed(() => ({ browse: "专栏", manage: "专栏管理", announcements: "公告管理", articles: "文章管理" })[props.mode]);
const usesColumns = computed(() => props.mode === "browse" || props.mode === "manage");
const searchFields = { all: "全部字段", title: "文章标题", author: "作者", category: "分类", tag: "标签", id: "文章编号" };
const draftField = ref<keyof typeof searchFields>("all");
const field = ref<keyof typeof searchFields>("all");
const { MBox } = useStores();
const columns = ref<ArticleColumn[]>([]);
const selected = ref(0);
const current = computed(() => columns.value.find(item => item.id === selected.value));
const articles = ref<ColumnArticle[]>([]);
const page = ref(1);
const pages = ref(0);
const name = ref("");
const draft = ref("");
const query = ref("");
const adding = ref(false);
const busy = ref(false);
const loading = ref(false);
const indexError = ref(false);
const listError = ref(false);
const emptyText = computed(() => {
	if (query.value) return "没有匹配的文章。";
	if (props.mode === "announcements") return "暂无可设为公告的文章。";
	if (props.mode === "articles") return "暂无文章。";
	if (adding.value) return "暂无可选文章。";
	return "本专栏暂无文章。";
});
let request: AbortController | undefined;
function nextRequest() {
	request?.abort();
	request = new AbortController();
	return request.signal;
}
onBeforeUnmount(() => request?.abort());
watch(() => props.mode, initialize, { immediate: true });
watch(() => route.query.column, () => {
	if (props.mode === "browse" && route.path === "/columns") selectPublicColumn();
});

async function initialize() {
	selected.value = 0;
	columns.value = [];
	name.value = "";
	adding.value = false;
	draft.value = query.value = "";
	indexError.value = false;
	draftField.value = field.value = "all";
	if (!usesColumns.value) return load(1);
	const signal = nextRequest();
	loading.value = true;
	try {
		const result = await getColumns(signal);
		if (signal.aborted) return;
		columns.value = result.data.data;
		if (props.mode === "browse") selectPublicColumn();
		else if (columns.value[0]) choose(columns.value[0].id);
	} catch {
		if (!signal.aborted) indexError.value = true;
	} finally {
		if (!signal.aborted) loading.value = false;
	}
}

function selectPublicColumn() {
	const id = Number(route.query.column);
	const column = columns.value.find(item => item.id === id) ?? columns.value[0];
	if (column && selected.value !== column.id) choose(column.id);
}
function openColumn(id: number) {
	if (props.mode === "browse") void router.push({ path: "/columns", query: { column: id } });
	else choose(id);
}
function choose(id: number) {
	selected.value = id;
	showCandidates(false);
}
function showCandidates(value: boolean) {
	adding.value = value;
	draft.value = query.value = "";
	void load(1);
}
function search() {
	query.value = draft.value.trim();
	field.value = draftField.value;
	void load(1);
}
async function load(next: number): Promise<void> {
	const signal = nextRequest();
	loading.value = true;
	listError.value = false;
	page.value = next;
	try {
		const response = props.mode === "browse"
			? await getColumnArticles(selected.value, next, signal)
			: await searchManagedArticles({
				page: next, limit: 12, q: query.value, field: field.value,
				official: props.mode === "announcements" ? 1 : undefined,
				columnId: props.mode === "manage" ? selected.value : undefined,
				members: props.mode === "manage" && !adding.value ? 1 : undefined,
			}, signal);
		if (signal.aborted) return;
		const data = response.data.data;
		pages.value = Math.ceil(data.total / data.limit);
		if (next > Math.max(1, pages.value)) return load(Math.max(1, pages.value));
		articles.value = data.items;
	} catch {
		if (!signal.aborted) listError.value = true;
	} finally {
		if (!signal.aborted) loading.value = false;
	}
}

async function write(action: () => Promise<void>, message: string) {
	if (busy.value) return;
	busy.value = true;
	try {
		await action();
		MBox.useMsgBox("Accept", message, "");
	} catch (error) {
		const reason = isAxiosError(error) && error.response?.status === 409 ? "专栏名称重复或状态已变更" : "请检查权限或刷新后重试";
		MBox.useMsgBox("Error", "保存失败", reason);
	} finally {
		busy.value = false;
	}
}
function addColumn() {
	const value = name.value.trim();
	if (!value) return;
	return write(async () => {
		const { data } = await createColumn(value);
		columns.value.push(data.data);
		name.value = "";
		choose(data.data.id);
	}, "专栏已创建");
}
function removeColumn() {
	const column = current.value;
	if (!column || !window.confirm(`删除「${column.name}」？栏内 ${column.articleCount} 篇文章将保留。`)) return;
	return write(async () => {
		await deleteColumn(column.id);
		request?.abort();
		loading.value = false;
		columns.value = columns.value.filter(item => item.id !== column.id);
		selected.value = 0;
		if (columns.value[0]) choose(columns.value[0].id);
	}, "专栏已删除");
}
function actionLabel(article: ColumnArticle) {
	if (props.mode === "announcements") return article.isAnnouncement ? "撤下公告" : "设为公告";
	return article.inColumn ? "移出专栏" : "加入专栏";
}
function removeArticle(article: ColumnArticle) {
	if (!window.confirm(`永久删除「${article.title}」？删除后无法恢复。`)) return;
	return write(async () => {
		await deleteArticle(String(article.articleId));
		await load(page.value);
	}, "文章已删除");
}
function editArticle(article: ColumnArticle) {
	const column = current.value;
	const announcement = props.mode === "announcements";
	return write(async () => {
		if (announcement) await setAnnouncement(article.articleId, !article.isAnnouncement);
		else if (column) {
			await setMembership(column.id, article.articleId, !article.inColumn);
			column.articleCount += article.inColumn ? -1 : 1;
		}
		await load(page.value);
	}, announcement ? "公告状态已更新" : "专栏文章已更新");
}
</script>

<style scoped>
.toolbar { display: flex; flex-wrap: wrap; gap: .65rem; margin-bottom: 1.25rem; }
.toolbar input, .control, .primary { border: 2px solid #d5dadf; border-radius: .75rem; background: white; padding: .5rem .85rem; }
.toolbar input { min-width: 0; flex: 1 1 10rem; }
.column-choice { max-width: 100%; overflow-wrap: anywhere; text-align: left; }
.control[aria-pressed=true], .primary { border-color: #26303f; background: #1f2937; color: white; }
.control:enabled:hover:not([aria-pressed=true]) { background: #edf1f4; }
button:disabled { opacity: .5; }
.article-line { display: flex; align-items: center; justify-content: space-between; gap: .75rem; border-radius: 1rem; background: white; padding: 1rem; box-shadow: 0 2px 10px #0f172a0d; }
@media (min-width: 850px) {
	.administrative { display: grid; grid-template-columns: 10rem minmax(0, 1fr); align-content: start; gap: 2rem; }
}
</style>
