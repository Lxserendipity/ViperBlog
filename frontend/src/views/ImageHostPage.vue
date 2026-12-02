<template>
	<main class="mx-auto max-w-xl px-4 pt-24 pb-12">
		<h1 class="mb-6 text-2xl font-semibold">图床</h1>
		<form class="upload-panel" @submit.prevent="upload">
			<input ref="picker" hidden type="file" accept="image/png,image/jpeg,image/gif,image/webp" @change="selectFile" />
			<button type="button" class="file-picker" @click="openPicker">
				<img v-if="preview" :src="preview" alt="待上传图片预览" />
				<svg v-else width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="currentColor"
					stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">
					<rect x="3" y="4" width="18" height="16" rx="3"/><circle cx="8" cy="9" r="1.5"/>
					<path d="m4 18 5-5 3 3 4-6 5 6"/>
				</svg>
				<strong>{{ file ? "更换图片" : "从设备选取图片" }}</strong>
				<small>{{ file ? file.name : "PNG、JPEG、GIF 或 WebP" }}</small>
			</button>
			<div class="upload-actions">
				<label v-if="canHostPermanent"><input v-model="permanent" type="checkbox" /> 永久保存</label>
				<button class="submit-image" :disabled="busy || !file">{{ busy ? "上传中…" : "上传" }}</button>
			</div>
		</form>
		<p v-if="message" role="status" class="mt-4">{{ message }}</p>
		<label v-if="url" class="mt-4 grid gap-2">公开链接
			<input :value="url" readonly class="w-full rounded border p-2" @focus="($event.target as HTMLInputElement).select()" />
		</label>
		<section class="mt-8">
			<h2 class="mb-3 text-xl font-semibold">我的图片</h2>
			<p v-if="historyError" role="status">历史记录读取失败。<button class="underline" @click="refreshHistory(historyPage)">重试</button></p>
			<p v-else-if="!history.length">暂无有效图片。</p>
			<ul class="grid gap-3">
				<li v-for="image in history" :key="image.url" class="flex min-w-0 items-center gap-3 rounded-lg border p-3">
					<img :src="publicUrl(image.url)" alt="" loading="lazy" class="h-16 w-16 rounded object-contain" />
					<div class="min-w-0">
						<a class="underline" :href="publicUrl(image.url)" target="_blank" rel="noopener noreferrer">打开图片</a>
						<p>上传 {{ formatTime(image.uploadedAt) }}</p>
						<p>{{ image.expiresAt ? "到期 " + formatTime(image.expiresAt) : "永久" }}</p>
					</div>
				</li>
			</ul>
			<div class="mt-3 flex gap-4">
				<button v-if="historyPage > 1" @click="refreshHistory(historyPage - 1)">上一页</button>
				<button v-if="historyHasMore" @click="refreshHistory(historyPage + 1)">下一页</button>
			</div>
		</section>
	</main>
</template>

<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { loadImageHistory, uploadHostedImage, type HostedImage } from "../api/Site";
import { useStores } from "../pinia/Stores";

const { MBox } = useStores();
const file = ref<File>();
const picker = ref<HTMLInputElement>();
const permanent = ref(false);
const busy = ref(false);
const url = ref("");
const message = ref("");

const preview = ref("");
const history = ref<HostedImage[]>([]);
const canHostPermanent = ref(false);
const historyPage = ref(1);
const historyHasMore = ref(false);
const historyError = ref(false);
let historyRequest = 0;

function publicUrl(path: string) {
	return new URL(path, import.meta.env.VITE_API_URL || location.origin).href;
}
function formatTime(value: string) {
	return new Date(value).toLocaleString();
}
async function refreshHistory(page = 1) {
	const request = ++historyRequest;
	try {
		const result = await loadImageHistory(page);
		if (request !== historyRequest) return;
		history.value = result.items;
		historyPage.value = page;
		historyHasMore.value = result.hasMore;
		canHostPermanent.value = result.canHostPermanent;
		if (!result.canHostPermanent) permanent.value = false;
		historyError.value = false;
	} catch {
		if (request === historyRequest) historyError.value = true;
	}
}
onMounted(() => void refreshHistory());
onBeforeUnmount(() => {
	historyRequest++;
	if (preview.value) URL.revokeObjectURL(preview.value);
});

function selectFile(event: Event) {
	if (preview.value) URL.revokeObjectURL(preview.value);
	file.value = (event.target as HTMLInputElement).files?.[0];
	preview.value = file.value ? URL.createObjectURL(file.value) : "";
}
function openPicker() { picker.value?.click(); }

async function upload() {
	if (!file.value || busy.value) return;
	busy.value = true;
	url.value = "";
	message.value = "";
	try {
		const image = await uploadHostedImage(file.value, permanent.value);
		url.value = publicUrl(image.url);
		await refreshHistory();
		message.value = image.expiresAt ? "到期时间 " + new Date(image.expiresAt).toLocaleString() : "已永久保存";
	} catch {
		MBox.useMsgBox("Error", "上传失败", "请检查图片格式、大小和账户权限");
		await refreshHistory(historyPage.value);
	} finally {
		busy.value = false;
	}
}
</script>

<style scoped>
.upload-panel { padding: clamp(1rem, 3vw, 1.5rem); background: white; border-radius: 1rem; box-shadow: 0 4px 18px #2524220d; }
.file-picker { display: grid; width: 100%; justify-items: center; gap: .55rem; padding: 1.6rem 1rem; border: 1px dashed #929b99; border-radius: .75rem; background: #f7f8f6; cursor: pointer; }
.file-picker:hover, .file-picker:focus-visible { background: #eef1ed; border-color: #53645d; }
.file-picker svg, .file-picker small { color: #53615a; }
.file-picker small { max-width: 100%; overflow-wrap: anywhere; }
.file-picker img { max-width: 100%; max-height: 14rem; object-fit: contain; border-radius: .75rem; }
.upload-actions { display: flex; align-items: center; gap: 1rem; margin-top: 1rem; }
.submit-image { margin-left: auto; padding: .6rem 1.5rem; border-radius: .75rem; background: #202735; color: white; cursor: pointer; }
.submit-image:disabled { background: #e2e5e3; color: #606963; cursor: default; }
</style>
