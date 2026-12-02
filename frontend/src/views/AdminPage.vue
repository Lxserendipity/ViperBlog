<template>
	<main class="admin-page mx-auto w-full max-w-5xl px-4 pt-24 pb-12 sm:px-8">
		<AdminNav />
		<section>
		<h1 class="mb-6 text-3xl font-semibold">用户管理</h1>
		<form class="mb-6 flex flex-wrap items-end gap-2" @submit.prevent="submitSearch">
			<div class="min-w-0 flex-1">
				<label for="user-search" class="mb-2 block">按用户名或昵称搜索</label>
				<input id="user-search" v-model="searchInput" maxlength="80" class="w-full rounded-lg border border-gray-400 bg-white px-3 py-2" />
			</div>
			<button type="submit" class="rounded-xl bg-gray-900 px-4 py-2 text-white">搜索</button>
		</form>
		<p v-if="loading" role="status">正在加载用户…</p>
		<p v-else-if="listLoaded && !users.length">没有符合条件的用户。</p>
		<ul class="grid gap-4">
			<li v-for="user in users" :key="user.username" class="min-w-0 rounded-2xl bg-white p-4 shadow">
				<div class="mb-3 flex flex-wrap items-center gap-2 break-all">
					<strong>{{ user.nickname }}</strong>
					<span class="text-gray-600">@{{ user.username }}</span>
					<span v-if="user.permissionLevel >= SUPER_ADMIN_LEVEL" class="text-sm text-gray-500">最高级管理员</span>
					<UserTitle :title="user.title" :title-type="user.titleType" />
				</div>
				<div class="user-actions">
					<RouterLink class="rounded-xl border px-3 py-2 text-center" :to="'/profile/' + encodeURIComponent(user.username)">用户主页</RouterLink>
					<template v-if="user.permissionLevel < SUPER_ADMIN_LEVEL || GUInfo.permissionLevel >= SUPER_ADMIN_LEVEL">
						<button type="button" class="rounded-xl border px-3 py-2" :aria-expanded="profileUser === user.username" :disabled="saving || savingProfile" @click="editProfile(user)">编辑资料</button>
						<button type="button" class="rounded-xl border px-3 py-2" :aria-expanded="selected === user.username" :disabled="saving || savingProfile" @click="select(user)">编辑头衔</button>
					</template>
				</div>
				<form v-if="profileUser === user.username" class="user-editor my-3 grid gap-3" @submit.prevent="saveProfile(user.username)">
					<label class="grid gap-1">昵称<input v-model="profileDraft.nickname" required maxlength="20" class="rounded-xl border px-3 py-2" /></label>
					<label class="grid gap-1">简介<textarea v-model="profileDraft.bio" maxlength="100" class="rounded-xl border px-3 py-2" /></label>
					<label class="grid gap-1">个人网站<input v-model="profileDraft.homepage" type="url" maxlength="255" class="rounded-xl border px-3 py-2" /></label>
					<label><input v-model="profileDraft.canHostPermanent" type="checkbox" /> 允许永久保存图床图片</label>
					<div class="flex gap-3"><button :disabled="savingProfile" class="rounded-xl border px-3 py-2">保存资料</button><button type="button" @click="profileUser = ''">取消</button></div>
				</form>
				<form v-else-if="selected === user.username" class="user-editor my-3 grid gap-3" @submit.prevent="save(user.username, false)">
					<label class="grid min-w-0 flex-1 gap-1">
						头衔
						<input v-model="draft.title" maxlength="30" class="w-full rounded-xl border border-gray-400 px-3 py-2" />
					</label>
					<label class="grid gap-1">
						类型
						<select v-model="draft.titleType" class="rounded-xl border border-gray-400 px-3 py-2">
							<option value="normal">普通</option>
							<option value="official">官方</option>
						</select>
					</label>
					<div class="flex gap-2">
						<button :disabled="saving" class="rounded-xl bg-gray-900 px-3 py-2 text-white">保存</button>
						<button type="button" :disabled="saving" class="rounded-xl border border-gray-400 px-3 py-2" @click="save(user.username, true)">撤回</button>
						<button type="button" :disabled="saving" class="rounded-xl border px-3 py-2" @click="selected = ''">取消</button>
					</div>
				</form>
			</li>
		</ul>
		<div class="mt-6 flex items-center justify-center gap-4" aria-label="用户列表分页">
			<button :disabled="page === 1 || loading" class="rounded-xl border px-3 py-2 disabled:opacity-40" @click="load(page - 1)">上一页</button>
			<span>第 {{ page }} 页</span>
			<button :disabled="!hasMore || loading" class="rounded-xl border px-3 py-2 disabled:opacity-40" @click="load(page + 1)">下一页</button>
		</div>
		</section>
	</main>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { useStores } from "../pinia/Stores";
import { updateManagedProfile, getManagedUsers, removeUserTitle, setUserTitle, type ManagedUser, type UserTitle as TitleData } from "../api/Admin";
import { SUPER_ADMIN_LEVEL } from "../api/SiteConsole";
import UserTitle from "../components/profile/UserTitle.vue";
import AdminNav from "../components/layouts/AdminNav.vue";

const { MBox, GUInfo } = useStores();
const profileUser = ref("");
const savingProfile = ref(false);
const profileDraft = ref({ nickname: "", bio: "", homepage: "", canHostPermanent: false });
function editProfile(user: ManagedUser) {
	if (saving.value || savingProfile.value) return;
	selected.value = "";
	profileUser.value = user.username;
	profileDraft.value = {
		nickname: user.nickname ?? "",
		bio: user.bio ?? "",
		homepage: user.homepage ?? "",
		canHostPermanent: user.canHostPermanent,
	};
}
async function saveProfile(username: string) {
	if (savingProfile.value) return;
	savingProfile.value = true;
	try {
		const { data } = await updateManagedProfile(username, profileDraft.value);
		users.value = users.value.map(user => user.username === username ? data.data : user);
		profileUser.value = "";
		MBox.useMsgBox("Accept", "资料已保存", "公开资料和图床权限已更新");
	} catch {
		MBox.useMsgBox("Error", "保存失败", "请检查输入和管理员权限");
	} finally {
		savingProfile.value = false;
	}
}
const searchInput = ref("");
const users = ref<ManagedUser[]>([]);
const listLoaded = ref(false);
const selected = ref("");
const draft = ref<TitleData>({ title: "", titleType: "normal" });
const page = ref(1);
const hasMore = ref(false);
const loading = ref(false);
const saving = ref(false);
let query = "";
let current: AbortController | undefined;

onMounted(() => void load(1));
onBeforeUnmount(() => {
	current?.abort();
	current = undefined;
});

function submitSearch() {
	query = searchInput.value.trim();
	void load(1);
}

async function load(nextPage: number) {
	current?.abort();
	const request = new AbortController();
	current = request;
	loading.value = true;
	listLoaded.value = false;
	selected.value = "";
	profileUser.value = "";
	try {
		const { data } = (await getManagedUsers(query, nextPage, request.signal)).data;
		if (current !== request) return;
		users.value = data.items;
		hasMore.value = data.hasMore;
		page.value = nextPage;
		listLoaded.value = true;
	} catch {
		if (current === request) MBox.useMsgBox("Error", "用户列表加载失败", "请重新搜索或翻页");
	} finally {
		if (current === request) loading.value = false;
	}
}

function select(user: ManagedUser) {
	if (saving.value || savingProfile.value) return;
	profileUser.value = "";
	selected.value = user.username;
	draft.value = { title: user.title ?? "", titleType: user.titleType };
}

async function save(username: string, remove: boolean) {
	if (saving.value || savingProfile.value) return;
	saving.value = true;
	try {
		const response = await (remove ? removeUserTitle(username) : setUserTitle(username, draft.value));
		users.value = users.value.map(user => user.username === username ? response.data.data : user);
		selected.value = "";
		MBox.useMsgBox("Accept", remove ? "头衔已撤回" : "头衔已保存", "用户头衔已更新");
	} catch {
		MBox.useMsgBox("Error", "头衔操作失败", "请检查输入后重试");
	} finally {
		saving.value = false;
	}
}
</script>

<style scoped>
.admin-page { --control-radius: .75rem; }
.admin-page :is(button, input:not([type=checkbox]), textarea, select, .user-actions a) { border-radius: var(--control-radius); }
.admin-page :is(button, .user-actions a) { cursor: pointer; }
.admin-page button:disabled { cursor: default; }
.admin-page :is(input:not([type=checkbox]), textarea, select) { min-width: 0; background-color: white; }
.user-actions { display: flex; flex-wrap: wrap; gap: .65rem; }
.admin-page .border, .user-actions > * { border: 2px solid #d5dadf; }
.user-actions > * { display: grid; align-content: center; min-height: 2.65rem; padding: .5rem .85rem; color: #303833; }
.user-actions > :is(:hover, [aria-expanded=true]) { background: #edf1ed; border-color: #9ba69f; }
.user-editor { padding: 1rem; background: #f3f5f2; border-radius: .9rem; }
@media (min-width: 850px) {
	.admin-page { display: grid; grid-template-columns: 10rem minmax(0, 1fr); align-content: start; gap: 2rem; }
	.admin-page > nav { position: sticky; top: 5rem; display: grid; align-self: start; }
	.admin-page > nav button { text-align: left; }
}
</style>
