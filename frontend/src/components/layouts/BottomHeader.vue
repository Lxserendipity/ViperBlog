<template>
	<nav aria-label="底部工具栏" class="bottom-dock" :class="{ collapsed }">
		<div class="dock-group">
			<button type="button" class="dock-icon" aria-label="打开侧边栏" :aria-expanded="is_click" @click="$emit('click_hbg')">
				<svg viewBox="0 0 24 24"><path d="M3 5h18M3 12h18M3 19h18" /></svg>
			</button>
			<button type="button" class="dock-icon" aria-label="回到顶端" @click="AppFlow.backTop = true">
				<svg viewBox="0 0 24 24"><path d="M12 20V5m-7 7 7-7 7 7" /></svg>
			</button>
		</div>
		<div class="dock-group dock-actions">
			<div class="dock-extra" :inert="collapsed" :aria-hidden="collapsed">
				<RouterLink class="dock-publish" to="/article/editor/new"><span class="text-blue-600" aria-hidden="true">＋</span> 发布文章</RouterLink>
				<UserDropDown :drop-down-prevent="true" />
			</div>
			<button type="button" class="dock-icon" :aria-label="collapsed ? '展开底栏' : '收起底栏'" :aria-expanded="!collapsed" @click="collapsed = !collapsed">
				<svg class="dock-chevron" viewBox="0 0 24 24"><path d="m9 5 7 7-7 7" /></svg>
			</button>
		</div>
	</nav>
</template>

<script setup lang="ts">
import { ref } from "vue";
import UserDropDown from "../user-op/UserDropDown.vue";
import { useStores } from "../../pinia/Stores";

defineProps<{ is_click: boolean }>();
defineEmits(["click_hbg"]);
const { AppFlow } = useStores();
const collapsed = ref(false);
</script>

<style scoped>
.bottom-dock {
	--button-gap: .375rem;
	position: absolute;
	right: 50%;
	transform: translateX(50%);
	width: max-content;
	max-width: calc(100% - 1.5rem);
	height: 3.25rem;
	display: flex;
	align-items: center;
	justify-content: space-between;
	gap: clamp(.875rem, 4vw, 2rem);
	padding: 0 .625rem;
	border-radius: 1.5rem;
	background: white;
	color: #252422;
	box-shadow: 0 2px 6px #25242213, 0 8px 24px #25242223;
	pointer-events: auto;
	transition: right .32s ease-in-out, gap .32s ease-in-out, transform .32s ease-in-out;
}
.bottom-dock.collapsed {
	right: max(.75rem, env(safe-area-inset-right));
	transform: translateX(0);
	gap: var(--button-gap);
}
.dock-group, .dock-extra { display: flex; align-items: center; gap: var(--button-gap); }
.dock-actions { min-width: 0; transition: gap .32s ease-in-out; }
.dock-icon { position: relative; isolation: isolate; display: grid; width: 2.75rem; height: 2.75rem; flex: none; place-items: center; border-radius: 1.125rem; cursor: pointer; }
.dock-icon::before { content: ""; position: absolute; z-index: -1; inset: .1875rem; border-radius: 1rem; }
@media (hover: hover) { .dock-icon:hover::before { background: #f3f3f1; } }
.dock-icon:focus-visible { outline-offset: -.1875rem; }
.dock-icon svg { width: 1.45rem; height: 1.45rem; fill: none; stroke: currentColor; stroke-width: 1.8; stroke-linecap: round; stroke-linejoin: round; }
.dock-chevron { transition: transform .32s; }
.collapsed .dock-chevron { transform: rotate(180deg); }
.dock-extra { width: max-content; min-width: 0; white-space: nowrap; overflow: clip; interpolate-size: allow-keywords; transition: width .32s ease-in-out, opacity .18s; }
.dock-extra > div { width: auto; min-width: 0; }
.dock-publish { flex-shrink: 0; font-weight: 600; }
.collapsed .dock-extra { width: 0; opacity: 0; }
.collapsed .dock-actions { gap: 0; }
@media (max-width: 900px), (pointer: coarse) {
	@media (prefers-reduced-motion: no-preference) {
		.bottom-dock { animation: dock-appear .32s cubic-bezier(.2,.8,.2,1) both; }
		@keyframes dock-appear { from { opacity: 0; translate: 0 .75rem; } to { opacity: 1; translate: 0 0; } }
	}
}
@media (max-width: 450px) {
	.dock-publish { font-size: .875rem; }
	.dock-extra :deep(.cs-account) { max-width: 6.25rem; padding-inline: .45rem; }
	.dock-extra :deep(.cs-opButton) { width: 5.75rem; }
}
@media (max-width: 389px) { .dock-publish { display: none; } }
@media (max-width: 295px) { .dock-extra { display: none; } .dock-actions { gap: 0; } }
@media (prefers-reduced-motion: reduce) { .bottom-dock, .dock-actions, .dock-chevron, .dock-extra { transition: none; } }
</style>
