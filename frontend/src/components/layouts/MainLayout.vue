<template>
	<div class="cs-box">
		<div class="cs-lay" @keydown.esc="is_click = false">
			<transition name="menu">
				<div v-if="is_click" class="cs-lay__menu">
					<Menu @close="is_click = false" />
				</div>
			</transition>
			<transition name="overlay">
				<div v-if="is_click" class="cs-lay__overlay" @click="click_hbg"></div>
			</transition>
			<transition name="header">
				<div class="cs-lay__header" :inert="is_click" v-show="!AppFlow.switchTopBar && !AppFlow.closeTopBar">
					<Header :is_click="is_click" @click_hbg="click_hbg"></Header>
				</div>
			</transition>
		</div>
		<div class="cs-lay__contentbox">
			<Content class="cs-lay__content" />
		</div>
		<div class="cs-lay__bottomHeader" :class="{ 'desktop-bottom-hidden': !AppFlow.switchTopBar || AppFlow.closeTopBar }">
			<BottomHeader :is_click="is_click" @click_hbg="click_hbg" />
		</div>
	</div>

	<MsgBox />

	<UserOp></UserOp>
</template>

<script setup lang="ts">
import { onMounted } from "vue";
import { loadSiteAppearance } from "../../api/Site";
onMounted(() => { void loadSiteAppearance().catch(() => {}); });
import Menu from "./Menu.vue";
import Header from "./Header.vue";
import { ref, watch } from "vue";
import Content from "../Content.vue";
import UserOp from "../user-op/UserOp.vue";
import { getLoginStatus } from "../../api/User";
const is_click = ref(false);
import { useStores } from "../../pinia/Stores";
import MsgBox from "../pop-up/MsgBox.vue";
import BottomHeader from "./BottomHeader.vue";

const { GUInfo, AppFlow } = useStores();
function click_hbg() {
	is_click.value = !is_click.value;
}

//这是找回密码时，有一个临时TOken, 如果退出重置密码界面直接登出
watch(
	() => AppFlow.whichUserOp,
	() => {
		if (GUInfo.isUserRecoveringPassword && AppFlow.whichUserOp != "ResetPassword") {
			getLoginStatus();
		}
	}
);
</script>

<style scoped lang="scss">
@include b(box) {
	@include clear_default;
	// display: flex;
	// flex-direction: column;
}

@include b(lay) {
	position: fixed;
	top: 0;
	left: 0;
	z-index: 10;
	@include e(header) {
		height: $header-height;
		width: 100vw;
		background-color: white;
		position: relative;
		z-index: 0;
	}

	@include e(menu) {
		position: fixed;
		inset: 0 auto 0 0;
		width: min(19rem, 86vw);
		height: 100dvh;
		z-index: 20;
	}

	@include e(overlay) {
		position: fixed;
		top: 0;
		left: 0;
		width: 100%;
		height: 100%;
		background-color: rgba(74, 74, 74, 0.392); // 半透明黑色阴影
		z-index: 10;
	}

	@include e(content) {
		position: relative;
		// display: flex;
		// flex:1;
		height: 100%;
		width: 100%;
		z-index: 5;
	}

	@include e(contentbox) {
		height: 100%;
		width: 100%;
	}
	@include e(bottomHeader) {
		position: fixed;
		bottom: 2rem;
		left: 0;
		pointer-events: none;
		z-index: 5;
		height: 3.25rem;
		width: 100%;
	}
}

.menu-enter-from {
	transform: translateX(-100%);
}

.menu-enter-active {
	transition:
		transform 0.24s ease-out 0s,
		opacity 0.24s ease-in-out 0s;
}

.menu-enter-to {
	transform: translateX(0);
	opacity: 1;
}

.menu-leave-from {
	transform: translateX(0);
	opacity: 1;
}

.menu-leave-active {
	transition:
		transform 0.2s ease-in,
		opacity 0.24s ease-in-out;
}

.menu-leave-to {
	transform: translateX(-100%);
}

.overlay-enter-from,
.overlay-leave-to {
	opacity: 0;
}

.overlay-enter-to,
.overlay-leave-from {
	opacity: 1;
}

.overlay-enter-active,
.overlay-leave-active {
	transition: opacity 0.24s ease-in-out;
}

.header-enter-from,
.header-leave-to {
	transform: translateY(-100%);
	opacity: 0;
}

.header-enter-to,
.header-leave-from {
	transform: translateY(0);
	opacity: 1;
}

.header-enter-active,
.header-leave-active {
	transition:
		transform 0.5s ease-in-out,
		opacity 1s ease-in-out;
}

@media (min-width: 901px) and (pointer: fine) {
	.cs-lay__bottomHeader { transition: opacity .25s ease, transform .32s cubic-bezier(.2,.8,.2,1), visibility .25s; }
	.desktop-bottom-hidden { opacity: 0; visibility: hidden; transform: translateY(1.25rem); }
	.desktop-bottom-hidden > * { pointer-events: none; }
}
@media (max-width: 900px), (pointer: coarse) {
	.cs-lay__bottomHeader {
		bottom: calc(.75rem + env(safe-area-inset-bottom, 0px));

		left: 0;
		z-index: 6;
		pointer-events: none;
	}
	.cs-lay__bottomHeader > * { pointer-events: auto; }
	.cs-lay__contentbox :deep(.route-scroll) { scroll-padding-bottom: calc(4.5rem + env(safe-area-inset-bottom, 0px)); }
	.cs-lay__contentbox :deep(.route-scroll main:last-child) { padding-bottom: max(4.5rem, env(safe-area-inset-bottom)); }
	.cs-lay__contentbox :deep(.feed-panel) { padding-bottom: 0; }
	.cs-lay__contentbox :deep(footer:last-child) { padding-bottom: calc(4.5rem + env(safe-area-inset-bottom, 0px)); }
}
@media (prefers-reduced-motion: reduce) {
	.cs-lay__bottomHeader, .menu-enter-active, .menu-leave-active, .header-enter-active, .header-leave-active, .overlay-enter-active, .overlay-leave-active { transition: none; }
}
</style>
