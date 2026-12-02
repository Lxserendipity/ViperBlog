<template>
	<main class="mx-auto w-full max-w-5xl px-4 pt-24 pb-24 sm:px-8">
		<header class="mb-6 flex flex-wrap items-center justify-between gap-3">
			<h1 class="text-3xl font-semibold">站点控制台</h1>
			<RouterLink to="/admin" class="action">返回管理员面板</RouterLink>
		</header>
		<div class="console-layout">
		<AdminNav />
		<div v-if="!settings" class="rounded-2xl bg-white p-5 shadow-sm">
			<p v-if="busy" role="status">正在读取站点设置…</p>
			<button v-else class="action" type="button" @click="load">重新读取</button>
		</div>
		<div v-else class="grid gap-4">
			<section class="grid gap-4 rounded-2xl bg-white p-5 shadow-sm sm:p-6">
				<h2 class="text-xl font-semibold">账号权限</h2>
				<form class="flex max-w-xl items-end gap-2" @submit.prevent="searchUsers(1, roleQuery.trim())">
					<label class="grid min-w-0 flex-1 gap-1 text-sm text-gray-700">
						用户名或昵称
						<input v-model="roleQuery" class="field" maxlength="80" placeholder="查找要调整权限的账号" />
					</label>
					<button class="action shrink-0" :disabled="busy">查找</button>
				</form>
				<p v-if="roleSearched && !roleUsers.length" class="text-sm text-gray-500">未找到匹配的账号。</p>
				<div v-for="user in roleUsers" :key="user.username" class="flex flex-wrap items-center gap-2 border-t border-gray-100 pt-3">
					<div class="min-w-32 flex-1">
						<p class="font-medium">{{ user.nickname }}</p>
						<p class="text-sm text-gray-500">@{{ user.username }}</p>
					</div>
					<span v-if="user.username === GUInfo.username" class="text-sm text-gray-500">当前账号 · 超级管理员</span>
					<template v-else>
						<select v-model.number="user.draft" class="action" :aria-label="user.username + ' 的权限'" :disabled="busy">
							<option :value="1">普通用户</option><option :value="50">管理员</option><option :value="100">超级管理员</option>
						</select>
						<button type="button" class="action" :disabled="busy || user.draft === user.level" @click="changeRole(user)">保存</button>
						<button type="button" class="action text-red-700" :disabled="busy" @click="removeUser(user)">删除用户</button>
					</template>
				</div>
				<div v-if="rolePage > 1 || moreUsers" class="flex items-center gap-2 text-sm">
					<button class="action" :disabled="busy || rolePage === 1" @click="searchUsers(rolePage - 1, lastQuery)">上一页</button>
					<span>第 {{ rolePage }} 页</span>
					<button class="action" :disabled="busy || !moreUsers" @click="searchUsers(rolePage + 1, lastQuery)">下一页</button>
				</div>
			</section>
			<section class="grid gap-5 rounded-2xl bg-white p-5 shadow-sm sm:p-6">
				<h2 class="text-xl font-semibold">网站外观</h2>
				<form class="grid max-w-xl gap-3" @submit.prevent="saveTitles">
					<label class="grid gap-1 text-sm text-gray-700">首页横幅标题
						<input v-model="homeTitleDraft" class="field" maxlength="80" placeholder="留空恢复默认标题" />
					</label>
					<label class="grid gap-1 text-sm text-gray-700">浏览器标签标题
						<input v-model="browserTitleDraft" class="field" maxlength="80" placeholder="留空恢复默认标题" />
					</label>
					<button class="action primary justify-self-start" :disabled="busy">保存标题</button>
				</form>
				<form class="grid gap-3 sm:flex sm:items-end" @submit.prevent="saveFiling">
					<label class="grid flex-1 gap-1 text-sm text-gray-700">
						网站备案号
						<input v-model="filingDraft" maxlength="80" class="field" placeholder="留空可隐藏首页备案号" />
					</label>
					<button class="action primary" :disabled="busy">保存备案号</button>
				</form>
				<form class="grid gap-3 border-t border-gray-100 pt-4" @submit.prevent="saveFavicon">
					<div class="flex items-center gap-3">
						<img :src="preview || settings.faviconUrl || defaultFavicon" alt="" class="h-11 w-11 rounded-lg border border-gray-200 object-contain p-1" />
						<label for="console-icon" class="text-sm font-medium text-gray-700">
							浏览器标签页图标
							<span class="mt-1 block font-normal text-gray-500">PNG 或 ICO，最大 1 MB，边长不超过 256 像素。</span>
						</label>
					</div>
					<input id="console-icon" ref="iconInput" type="file" accept=".png,.ico" class="max-w-full text-sm file:mr-2 file:rounded-lg file:border file:border-gray-300 file:bg-white file:px-3 file:py-2" @change="chooseIcon" />
					<div class="flex flex-wrap gap-2">
						<button class="action primary" :disabled="busy || !icon">保存图标</button>
						<button v-if="settings.faviconUrl" type="button" class="action" :disabled="busy" @click="restoreFavicon">恢复默认图标</button>
					</div>
				</form>
			</section>
			<section class="grid gap-4 rounded-2xl bg-white p-5 shadow-sm sm:p-6">
				<div class="flex flex-wrap items-baseline justify-between gap-2">
					<h2 class="text-xl font-semibold">SMTP 发信设置</h2>
					<p class="text-sm text-gray-500" role="status">
						{{ settings.smtp.source === "environment" ? "当前使用部署配置" : settings.smtp.configured ? "已配置" : "待配置" }}
					</p>
				</div>
				<p class="text-sm text-gray-500">用于发送登录、注册和找回密码验证码。</p>
				<form class="grid max-w-xl gap-3" @submit.prevent="saveSmtp">
					<label class="grid gap-1 text-sm text-gray-700">
						发件邮箱
						<input v-model.trim="smtpDraft.username" class="field" type="email" autocomplete="off" required maxlength="254" placeholder="name@163.com" />
					</label>
					<label class="grid gap-1 text-sm text-gray-700">SMTP 服务器
						<input v-model.trim="smtpDraft.host" class="field" required maxlength="253" placeholder="smtp.163.com" />
					</label>
					<div class="grid grid-cols-2 gap-3">
						<label class="grid gap-1 text-sm text-gray-700">连接方式
							<select v-model="smtpDraft.security" class="field">
								<option value="ssl">SSL/TLS</option><option value="starttls">STARTTLS</option>
							</select>
						</label>
						<label class="grid gap-1 text-sm text-gray-700">端口
							<input v-model.number="smtpDraft.port" class="field" type="number" min="1" max="65535" required />
						</label>
					</div>
					<label class="grid gap-1 text-sm text-gray-700">
						SMTP 授权码
						<input v-model="smtpPassword" class="field" type="password" autocomplete="new-password" maxlength="256" :required="requiresSmtpPassword" :placeholder="requiresSmtpPassword ? '填写新连接的授权码或密码' : '留空沿用当前授权码'" />
					</label>
					<div class="flex flex-wrap gap-2">
						<button class="action primary" :disabled="busy">保存发信设置</button>
						<button type="button" class="action" :disabled="busy || requiresSmtpPassword || !!smtpPassword" @click="testSmtp">发送测试邮件</button>
					</div>
					<p class="text-sm text-gray-500">测试邮件发送到当前配置的发件邮箱。</p>
				</form>
			</section>
		</div>
		</div>
	</main>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { isAxiosError } from "axios";
import { useStores } from "../pinia/Stores";
import AdminNav from "../components/layouts/AdminNav.vue";
import { defaultFavicon } from "../api/Site";
import { getManagedUsers } from "../api/Admin";
import {
	getConsoleSettings, removeConsoleFavicon, saveConsoleFavicon, saveConsoleFiling,
	deleteConsoleUser, saveConsoleRole, saveConsoleSmtp, saveConsoleTitles, sendSmtpTest, type ConsoleSettings,
} from "../api/SiteConsole";

const { MBox, GUInfo } = useStores();
interface RoleRow { username: string; nickname: string; level: number; draft: number }
const roleUsers = ref<RoleRow[]>([]);
const roleQuery = ref("");
const lastQuery = ref("");
const rolePage = ref(1);
const moreUsers = ref(false);
const roleSearched = ref(false);
const roleAbort = new AbortController();

function searchUsers(page: number, query: string) {
	return run(async () => {
		const { data } = await getManagedUsers(query, page, roleAbort.signal);
		roleUsers.value = data.data.items.map(({ username, nickname, permissionLevel }) => {
			const level = permissionLevel >= 100 ? 100 : permissionLevel >= 50 ? 50 : 1;
			return { username, nickname, level, draft: level };
		});
		rolePage.value = page;
		lastQuery.value = query;
		moreUsers.value = data.data.hasMore;
		roleSearched.value = true;
	}, "查找账号失败", "请稍后再试。");
}

async function removeUser(user: RoleRow) {
	if (!window.confirm(`永久删除 @${user.username}？账号、资料和关注关系将被移除，已发布文章保留并显示为「已注销用户」。图床图片按原有效期保留。此操作无法撤销。`)) return;
	let removed = false;
	await run(async () => {
		await deleteConsoleUser(user.username);
		roleUsers.value = roleUsers.value.filter(row => row.username !== user.username);
		removed = true;
		MBox.useMsgBox("Accept", "账号已删除", `@${user.username} 已退出登录。`);
	}, "删除用户失败", "请刷新账号列表后重试。");
	if (removed) await searchUsers(roleUsers.value.length ? rolePage.value : Math.max(1, rolePage.value - 1), lastQuery.value);
}

function changeRole(user: RoleRow) {
	return run(async () => {
		await saveConsoleRole(user.username, user.draft);
		user.level = user.draft;
		MBox.useMsgBox("Accept", "权限已更新", `@${user.username} 的新权限已生效。`);
	}, "更新权限失败", "请重新查找该账号并重试。");
}
const settings = ref<ConsoleSettings>();
const filingDraft = ref("");
const homeTitleDraft = ref("");
const browserTitleDraft = ref("");
type SmtpConnection = Pick<ConsoleSettings["smtp"], "username" | "host" | "port" | "security">;
const smtpDraft = ref<SmtpConnection>({ username: "", host: "smtp.163.com", port: 465, security: "ssl" });
function loadConnection({ username, host, port, security }: SmtpConnection) {
	smtpDraft.value = { username, host, port, security };
}
const smtpPassword = ref("");
const busy = ref(false);
const icon = ref<File>();
const iconInput = ref<HTMLInputElement>();
const preview = ref("");
const requiresSmtpPassword = computed(() => {
	const current = settings.value?.smtp;
	const draft = smtpDraft.value;
	return !current?.configured || draft.username !== current.username || draft.host.toLowerCase() !== current.host.toLowerCase()
		|| draft.port !== current.port || draft.security !== current.security;
});

function clearIcon() {
	if (preview.value) URL.revokeObjectURL(preview.value);
	preview.value = "";
	icon.value = undefined;
	if (iconInput.value) iconInput.value.value = "";
}

function chooseIcon(event: Event) {
	const selected = (event.target as HTMLInputElement).files?.[0];
	if (!selected || selected.size > 1024 * 1024 || !/\.(png|ico)$/i.test(selected.name)) {
		clearIcon();
		if (selected) MBox.useMsgBox("Warning", "图标不符合要求", "请选择不超过 1 MB 的 PNG 或 ICO 文件。");
		return;
	}
	if (preview.value) URL.revokeObjectURL(preview.value);
	icon.value = selected;
	preview.value = URL.createObjectURL(selected);
}

async function run(action: () => Promise<void>, failure: string, hint: string) {
	if (busy.value) return;
	busy.value = true;
	try {
		await action();
	} catch (error) {
		const status = isAxiosError(error) ? error.response?.status : undefined;
		const detail = status === 403 ? "此操作需要最高级管理员权限。" :
			status === 429 ? "操作过于频繁，请稍后重试。" : hint;
		MBox.useMsgBox("Error", failure, detail);
	} finally {
		busy.value = false;
	}
}

function load() {
	return run(async () => {
		const current = await getConsoleSettings();
		settings.value = current;
		homeTitleDraft.value = current.homeTitle;
		browserTitleDraft.value = current.browserTitle;
		filingDraft.value = current.filing;
		loadConnection(current.smtp);
	}, "读取设置失败", "请检查连接后重试。");
}

function saveFiling() {
	return run(async () => {
		settings.value = await saveConsoleFiling(filingDraft.value);
		filingDraft.value = settings.value.filing;
		MBox.useMsgBox("Accept", "备案号已保存", "首页页脚已更新。");
	}, "保存备案号失败", "请检查输入后重试。");
}

function saveTitles() {
	return run(async () => {
		const current = await saveConsoleTitles(homeTitleDraft.value, browserTitleDraft.value);
		settings.value = current;
		homeTitleDraft.value = current.homeTitle;
		browserTitleDraft.value = current.browserTitle;
		MBox.useMsgBox("Accept", "标题已保存", "首页横幅和浏览器标签标题已更新。");
	}, "保存标题失败", "请检查标题长度后重试。");
}

function saveFavicon() {
	const selected = icon.value;
	if (!selected) return;
	return run(async () => {
		settings.value = await saveConsoleFavicon(selected);
		clearIcon();
		MBox.useMsgBox("Accept", "图标已保存", "打开或刷新网站即可看到新图标。");
	}, "保存图标失败", "请检查文件格式和大小。");
}

function restoreFavicon() {
	return run(async () => {
		settings.value = await removeConsoleFavicon();
		clearIcon();
		MBox.useMsgBox("Accept", "已恢复默认图标", "打开或刷新网站即可看到。");
	}, "恢复图标失败", "请检查连接后重试。");
}

function saveSmtp() {
	return run(async () => {
		settings.value = await saveConsoleSmtp(smtpDraft.value, smtpPassword.value || undefined);
		loadConnection(settings.value.smtp);
		smtpPassword.value = "";
		MBox.useMsgBox("Accept", "发信设置已保存", "可发送一封测试邮件确认收信。");
	}, "保存发信设置失败", "请检查服务器、端口、发件邮箱和授权码。");
}

function testSmtp() {
	return run(async () => {
		await sendSmtpTest();
		MBox.useMsgBox("Accept", "测试邮件已提交", "请检查发件邮箱的收件箱和垃圾邮件。");
	}, "测试邮件发送失败", "请检查连接方式、端口、邮箱授权码和服务器网络。");
}

onMounted(load);
onBeforeUnmount(clearIcon);
onBeforeUnmount(() => roleAbort.abort());
</script>

<style scoped>
@media (min-width: 850px) { .console-layout { display: grid; grid-template-columns: 10rem minmax(0, 1fr); align-items: start; gap: 2rem; } }
.field { width: 100%; min-width: 0; border: 2px solid #dce1e6; border-radius: .75rem; padding: .625rem .75rem; font-size: 1rem; }
.action { min-height: 2.5rem; border: 2px solid #dce1e6; border-radius: .75rem; padding: .5rem .875rem; background: white; cursor: pointer; }
.action.primary { border-color: #111827; background: #111827; color: white; }
.action:disabled { opacity: .5; cursor: default; }
</style>
