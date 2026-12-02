<template>
	<div class="h-full w-full">
		<div
			class="route-scroll h-full w-full overflow-x-hidden overflow-y-auto bg-[#f4f3f0]"
			:class="{
				'profile-scroll': route.path.startsWith('/profile/'),
			}"
			ref="scrollElement"
			@scroll="updateScroll"
			@wheel.passive="cancelRestore"
			@pointerdown="cancelRestore"
		>
			<div ref="routeContent" class="w-full" :class="route.name === 'home' ? 'flex min-h-full flex-col' : 'h-full'">
				<RouterView v-slot="{ Component, route: viewRoute }">
					<KeepAlive include="HomePage">
						<component :is="Component" :key="viewRoute.name === 'home' ? 'home' : viewRoute.path" />
					</KeepAlive>
				</RouterView>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
import { nextTick, onMounted, onUnmounted, ref, watch } from "vue";
import { RouterView, useRoute, useRouter } from "vue-router";
import { useStores } from "../pinia/Stores";

const router = useRouter();
const route = useRoute();
const scrollElement = ref<HTMLElement>();
const routeContent = ref<HTMLElement>();
const { AppFlow } = useStores();
const positions = new Map<string, number>();
const historySession = Math.random().toString(36).slice(2);
let entryCount = 0;
let currentEntry: string;
let pending: number | undefined;
let observer: ResizeObserver | undefined;
let sizeObserver: ResizeObserver | undefined;

function historyEntry() {
	const state = window.history.state ?? {};
	if (typeof state.routeScrollEntry === "string") return state.routeScrollEntry;
	// A new push can reuse a position from a discarded forward entry.
	const entry = historySession + ":" + ++entryCount;
	window.history.replaceState({ ...state, routeScrollEntry: entry }, "");
	return entry;
}

function updateScroll() {
	const element = scrollElement.value;
	if (!element) return;
	const maximum = element.scrollHeight - element.clientHeight;
	AppFlow.scrollTop = element.scrollTop;
	AppFlow.scrollRate = maximum > 0 ? element.scrollTop / maximum : 0;
}

function cancelRestore() {
	pending = undefined;
	scrollElement.value?.classList.remove("restoring");
	observer?.disconnect();
}

function restore() {
	const element = scrollElement.value;
	if (!element || pending === undefined) return;
	element.scrollTo({ top: pending, behavior: "instant" });
	updateScroll();
	if (Math.abs(element.scrollTop - pending) < 2) {
		cancelRestore();
	}
}

const removeHook = router.afterEach(async (to, from, failure) => {
	const element = scrollElement.value;
	if (failure || !element) return;
	const nextEntry = historyEntry();
	const sameEntry = currentEntry === nextEntry;
	if (sameEntry && to.name === "home" && from.name === "home" && to.query.tab === from.query.tab) return;
	if (currentEntry && !sameEntry) {
		if (positions.size >= 100) positions.delete(positions.keys().next().value!);
		positions.set(currentEntry, element.scrollTop);
	}
	cancelRestore();
	currentEntry = nextEntry;
	pending = sameEntry ? 0 : (positions.get(nextEntry) ?? 0);
	element.classList.add("restoring");
	await nextTick();
	if (route.fullPath !== to.fullPath) return;
	if (routeContent.value?.firstElementChild) {
		observer?.observe(routeContent.value.firstElementChild);
	}
	restore();
});

onMounted(() => {
	// Vue Router's document restoration does not track this nested container.
	window.history.scrollRestoration = "manual";
	currentEntry = historyEntry();
	observer = new ResizeObserver(restore);
	sizeObserver = new ResizeObserver(updateScroll);
	if (scrollElement.value && routeContent.value) {
		sizeObserver.observe(scrollElement.value);
		sizeObserver.observe(routeContent.value);
	}
});
onUnmounted(() => {
	removeHook();
	sizeObserver?.disconnect();
	cancelRestore();
});

watch(() => AppFlow.backTop, (requested) => {
	if (requested) {
		cancelRestore();
		scrollElement.value?.scrollTo({ top: 0, behavior: "smooth" });
		AppFlow.backTop = false;
	}
});
</script>

<style scoped>
.profile-scroll {
	scroll-snap-type: y proximity;
}
.restoring {
	scroll-snap-type: none;
}
@media (max-width: 900px), (pointer: coarse) {
	.profile-scroll { scroll-snap-type: none; }
}
@media (prefers-reduced-motion: reduce), (max-height: 36rem) {
	.profile-scroll {
		scroll-snap-type: none;
	}
}
</style>
