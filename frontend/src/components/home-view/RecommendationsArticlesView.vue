<template>
	<div class="w-full">
		<div
			ref="hero" class="recommendation-hero w-full text-white"
		>
			<div
				class="recommendation-heading grid w-full items-end justify-start px-65 leading-tight font-semibold"
			>
				<span ref="heroTitle">{{ homeTitle }}</span>
			</div>

			<!-- 首页推荐!带权加热度 -->
			<div class="carousel flex w-full flex-col items-center">
				<!-- 轮播容器 -->
				<div v-if="articles.length > 1" class="flex w-full justify-end px-4 pr-20 pb-3 text-lg">
					<button @click="moveSlide(-1)" :disabled="currentIndex === 0" aria-label="上一张" class="rounded-lg p-2 hover:bg-gray-800">◀</button>
					<button @click="moveSlide(1)" :disabled="currentIndex >= articles.length - 1" aria-label="下一张" class="rounded-lg p-2 hover:bg-gray-800">▶</button>
				</div>
				<div
					ref="banner" class="carousel-window z-5 w-full" :style="{ '--banner-opacity': bannerOpacity }"
				>
					<!-- 滑动区域 -->
					<div
						class="carousel-track flex justify-start transition-transform duration-1000 ease-in-out"
						:style="{ '--slide-index': currentIndex }"
						@pointerdown="startSwipe"
						@pointerup="endSwipe"
						@pointercancel="cancelSwipe"
					>
						<!-- 每个卡片 -->
						<div
							v-for="(item, index) in articles"
							:key="item.articleId"
							class="carousel-slide perspective-[1000px] transform-3d"
						>
							<RouterLink
								:class="[
									'group overflow-hidden',
									'rounded-2xl bg-gray-800 shadow transition duration-700 ease-in-out hover:shadow-lg',
									'carousel-card grid h-115 grid-cols-[690px_300px] rounded-2xl outline outline-transparent hover:outline-gray-500',
									carouselStyle(index),
								]"
								:to="`/article/${item.articleId}`"
								:tabindex="index === currentIndex ? 0 : -1"
								@click.capture="preventSwipeClick"
							>
								<div class="relative overflow-hidden rounded-l-2xl">
									<img
										:src="item.coverLink ? `${resourcesURL ?? ''}${item.coverLink}` : defaultCover"
										:alt="item.title"
										@error="useDefaultCover"
										class="h-full w-full object-cover transition-all duration-700 ease-out hover:scale-95 hover:rounded-2xl hover:brightness-90"
									/>
									<div
										class="pointer-events-none absolute inset-0 bg-black/15 opacity-0 transition-opacity duration-700 ease-out group-hover:opacity-100"
									></div>
								</div>
								<div class="carousel-copy flex h-full min-w-0 flex-col p-10">
									<!-- 标签 -->
									<div class="carousel-tags mb-8 flex flex-wrap gap-2">
										<span
											v-for="tag in item.tags.slice(0, 5)"
											class="grid"
											:key="tag"
										>
											<span
												class="font-ellipsis w-full max-w-25 overflow-hidden rounded-md bg-blue-100 px-2 py-1 text-sm text-ellipsis whitespace-nowrap text-blue-800"
											>
												{{ tag }}
											</span>
										</span>
										<span
											v-if="item.tags.length - 5 > 0"
											class="rounded-md bg-gray-100 px-2 py-1 text-sm text-gray-600"
										>
											+{{ item.tags.length - 5 }}
										</span>
									</div>
									<!-- 标题 -->
									<h2 class="line-clamp-2 text-3xl font-semibold text-gray-300">
										{{ item.title }}
									</h2>
									<h3 class="carousel-summary text-md mt-5 line-clamp-5 text-gray-500">
										{{ item.summary }}
									</h3>
									<!-- 时间与阅读时长 -->
									<div class="mt-auto text-lg">
										<div class="flex justify-start text-gray-500">
											{{ item.readingTime }}min
										</div>
										<div class="flex justify-start text-gray-200">
											{{ item.publishedDate }}
										</div>
									</div>
								</div>
							</RouterLink>
						</div>
					</div>
				</div>
			</div>
		</div>
		<div class="recommendation-results bg-[#fbfbf2]">
			<div class="more-articles relative w-full">
				<h2 ref="moreHeading" class="more-heading" :class="{ revealed: headingVisible }" :aria-label="moreTitle">
					<span v-for="(character, index) in moreTitle" :key="index" aria-hidden="true"
						:style="{ '--char-delay': index * 40 + 'ms' }">{{ character }}</span>
				</h2>
				<div ref="articleGrid" class="more-grid grid gap-6 lg:gap-8">
					<ArticleListCard v-for="item in listArticles" :key="item.articleId" :item="item" />
				</div>
				<div v-if="listArticles.length" class="pb-10 text-center"><slot /></div>
			</div>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, onActivated, onDeactivated, onMounted, onUnmounted, ref, watch } from "vue";
import type { ArticleListItem } from "../../api/Article";
import { homeTitle } from "../../api/Site";
import { useStores } from "../../pinia/Stores";
import ArticleListCard from "./ArticleListCard.vue";

const props = defineProps<{ articles: ArticleListItem[]; listArticles: ArticleListItem[] }>();
const { AppFlow } = useStores();
const currentIndex = ref(0);
const resourcesURL = import.meta.env.VITE_RESOURCES_URL;
const hero = ref<HTMLElement>();
const banner = ref<HTMLElement>();
const heroTitle = ref<HTMLElement>();
const moreTitle = "为您推荐更多优质内容";
const moreHeading = ref<HTMLElement>();
const articleGrid = ref<HTMLElement>();
const headingVisible = ref(false);
let headerObserver: IntersectionObserver | undefined;
let sizeObserver: ResizeObserver | undefined;
let scrollEvents: AbortController | undefined;
const snapOffset = ref(0);
const fadeDistance = ref(1);
const bannerOpacity = computed(() => Math.min(1, Math.max(0, 1 - (AppFlow.scrollTop - snapOffset.value) / fadeDistance.value)));
let swipe: { id: number; x: number; y: number } | undefined;
let suppressClick = false;

const defaultCover = "/article-placeholder.svg";
function useDefaultCover(event: Event) {
	const image = event.target as HTMLImageElement;
	if (image.src.endsWith(defaultCover)) return;
	image.src = defaultCover;
}

watch(() => props.articles, () => {
	currentIndex.value = Math.min(currentIndex.value, Math.max(0, props.articles.length - 1));
});

function observeHero() {
	headerObserver?.disconnect();
	sizeObserver?.disconnect();
	const element = hero.value;
	const root = element?.closest<HTMLElement>(".route-scroll");
	const card = banner.value;
	const title = heroTitle.value;
	if (!element || !root || !card || !title) return;
	// The tabs and column links sit above the hero inside the same scrolling viewport.
	const measure = () => {
		const rootTop = root.getBoundingClientRect().top;
		const offset = element.getBoundingClientRect().top - rootTop + root.scrollTop;
		element.style.setProperty("--hero-space", (root.clientHeight - offset) + "px");
		const rect = card.getBoundingClientRect();
		const titleToBanner = rect.top - title.getBoundingClientRect().top;
		const space = root.clientHeight - titleToBanner - rect.height;
		const titleInset = Math.max(64, (space + 64) / 2);
		const topInset = Math.min(titleToBanner + titleInset, root.clientHeight - rect.height - 8);
		card.style.scrollMarginTop = topInset + "px";
		snapOffset.value = rect.top - rootTop + root.scrollTop - topInset;
		fadeDistance.value = rect.height + topInset;
	};
	// Settle only toward the next stop in the gesture's direction.
	scrollEvents?.abort();
	scrollEvents = new AbortController();
	const options = { passive: true, signal: scrollEvents.signal };
	let direction = 0;
	let touchY = 0;
	root.addEventListener("wheel", event => {
		if (Math.abs(event.deltaY) > Math.abs(event.deltaX)) direction = Math.sign(event.deltaY);
	}, options);
	root.addEventListener("touchstart", event => { touchY = event.touches[0].clientY; }, options);
	root.addEventListener("touchmove", event => {
		const nextY = event.touches[0].clientY;
		direction = Math.sign(touchY - nextY);
		touchY = nextY;
	}, options);
	root.addEventListener("scrollend", () => {
		const travel = direction;
		direction = 0;
		const heading = moreHeading.value;
		if (!travel || !heading || root.classList.contains("restoring")
			|| matchMedia("(prefers-reduced-motion: reduce), (max-height: 36rem)").matches) return;
		const y = root.scrollTop;
		const origin = y - root.getBoundingClientRect().top;
		const stopAt = (el: Element) => origin + el.getBoundingClientRect().top - parseFloat(getComputedStyle(el).scrollMarginTop);
		const stops = [
			{ at: snapOffset.value, range: 60 },
			{ at: stopAt(heading), range: Math.min(180, root.clientHeight * .2) },
			...Array.from(articleGrid.value?.children ?? [], el => ({ at: stopAt(el), range: 32 })),
		];
		const ahead = stops.map(({ at, range }) => ({ at, range, distance: (at - y) * travel }))
			.filter(stop => stop.distance > 1 && stop.distance <= stop.range)
			.sort((a, b) => a.distance - b.distance);
		if (ahead.length) root.scrollTo({ top: ahead[0]!.at, behavior: "smooth" });
	}, options);
	measure();
	sizeObserver = new ResizeObserver(measure);
	sizeObserver.observe(root);
	sizeObserver.observe(title);
	root.querySelectorAll(".home-tabs, .home-columns").forEach(node => sizeObserver!.observe(node));
	headerObserver = new IntersectionObserver(entries => {
		for (const entry of entries) {
			if (!element.isConnected) return;
			if (entry.target === moreHeading.value) {
				headingVisible.value = entry.isIntersecting || entry.boundingClientRect.bottom <= root.getBoundingClientRect().top;
			} else {
				AppFlow.switchTopBar = entry.boundingClientRect.bottom <= root.getBoundingClientRect().top;
			}
		}
	}, { root });
	headerObserver.observe(element);
	if (moreHeading.value) headerObserver.observe(moreHeading.value);
}

onMounted(observeHero);
onActivated(observeHero);
onDeactivated(() => {
	scrollEvents?.abort();
	headerObserver?.disconnect();
	sizeObserver?.disconnect();
	cancelSwipe();
});
onUnmounted(() => {
	scrollEvents?.abort();
	headerObserver?.disconnect();
	sizeObserver?.disconnect();
});

function carouselStyle(index: number) {
	if (index < currentIndex.value) return "[transform:rotateY(15deg)] opacity-70";
	if (index > currentIndex.value) return "[transform:rotateY(-15deg)] opacity-70";
	return "";
}

function moveSlide(delta: number) {
	currentIndex.value = Math.max(0, Math.min(currentIndex.value + delta, props.articles.length - 1));
}

function startSwipe(event: PointerEvent) {
	suppressClick = false;
	if (event.pointerType === "touch" && event.isPrimary) {
		swipe = { id: event.pointerId, x: event.clientX, y: event.clientY };
	}
}

function endSwipe(event: PointerEvent) {
	if (!swipe || swipe.id !== event.pointerId) return;
	const horizontal = event.clientX - swipe.x;
	if (Math.abs(horizontal) >= 40 && Math.abs(horizontal) > Math.abs(event.clientY - swipe.y)) {
		moveSlide(horizontal > 0 ? -1 : 1);
		suppressClick = true;
	}
	swipe = undefined;
}

function cancelSwipe() {
	swipe = undefined;
	suppressClick = false;
}

function preventSwipeClick(event: MouseEvent) {
	if (!suppressClick) return;
	event.preventDefault();
	event.stopImmediatePropagation();
	suppressClick = false;
}
</script>

<style scoped lang="scss">
.recommendation-hero {
	--banner-height: clamp(21rem, 59svh, 41rem);
	--overlap: calc(var(--banner-height) / 3);
	display: flex;
	flex-direction: column;
	min-height: calc(var(--hero-space, 78svh) + var(--overlap));
	overflow-x: clip;
	background: linear-gradient(to top, #fbfbf2 var(--overlap), var(--color-gray-900) var(--overlap));
}
.recommendation-heading { flex: 1; align-items: center; overflow-wrap: anywhere; padding-block: clamp(1.5rem, 5svh, 4rem); font-size: clamp(2.25rem, 4vw, 4rem); }
.recommendation-heading > span { translate: 0 clamp(8px, 1vw, 14px); }
.carousel-card { height: var(--banner-height); }
.carousel {
	--slide-width: 1000px;
	--slide-gap: 30px;
	--slide-offset: 260px;
	padding-top: .5rem;
}

.more-grid {
	width: min(100%, 82rem);
	margin-inline: auto;
	padding: 0 clamp(1.5rem, 4vw, 4rem) 2rem;
	grid-template-columns: repeat(3, minmax(0, 1fr));
	scroll-margin-block-start: 1rem;
}

.more-grid > * { scroll-margin-top: clamp(4.75rem, 9svh, 5.75rem); }
.more-heading {
	scroll-margin-top: max(4.25rem, 9.5svh);
	width: min(100%, 82rem);
	margin: 0 auto clamp(2.8rem, 6.8vw, 6.25rem);
	padding-inline: clamp(1.5rem, 4vw, 4rem);
	font-size: clamp(1.75rem, 3.8vw, 3.5rem);
	line-height: 1.15;
}
.more-articles { padding-top: clamp(6rem, 16vw, 14rem); }
@media (prefers-reduced-motion: no-preference) {
	.carousel-window { opacity: var(--banner-opacity, 1); }
	.carousel-window:has(:focus-visible) { opacity: 1; }
	.more-heading span { display: inline-block; opacity: 0; transform: translateY(.6em); }
	.more-heading.revealed span { animation: char-in .52s ease-out var(--char-delay) both; }
	@keyframes char-in {
		70% { opacity: 1; transform: translateY(-.065em); }
		to { opacity: 1; transform: translateY(0); }
	}
}

.carousel-track {
	touch-action: pan-y;
	transform: translateX(calc(var(--slide-offset) - var(--slide-index) * (var(--slide-width) + var(--slide-gap))));
}

.carousel-slide {
	flex: 0 0 var(--slide-width);
	margin-inline-end: var(--slide-gap);
}

.carousel button:disabled {
	opacity: 0.4;
}

@media (max-width: 1199px), (pointer: coarse) {
	.carousel-window {
		overflow-x: clip;
	}
	.recommendation-heading {
		min-height: 0;
		height: auto;
		padding: clamp(1.25rem, 4svh, 2.5rem) clamp(1rem, 5vw, 4rem);
		font-size: clamp(2rem, 6vw, 4rem);
	}
	.carousel {
		--slide-width: calc(100% - 2rem);
		--slide-gap: 1rem;
		--slide-offset: 1rem;
		padding-top: .25rem;
	}
	.carousel > div:first-child {
		padding-inline: 1rem;
	}
	.carousel-card {
		grid-template-columns: minmax(0, 1fr) minmax(0, 2fr);
	}
	.carousel-copy {
		padding: 1rem;
	}
	.carousel-tags {
		margin-bottom: 0.75rem;
	}
	.carousel-summary {
		-webkit-line-clamp: 3;
	}
	.more-heading {
		padding-inline: 1rem;
		font-size: clamp(1.5rem, 4vw, 2.5rem);
	}
	.more-grid {
		width: 100%;
		grid-template-columns: repeat(auto-fill, minmax(min(100%, 16rem), 1fr));
		padding: 0 1rem 1.5rem;
	}
}

@media (max-width: 560px) {
	.recommendation-hero { --banner-height: clamp(24rem, 58svh, 32rem); }
	.carousel-card {
		grid-template-columns: 1fr;
		grid-template-rows: 44% minmax(0, 1fr);
	}
	.carousel-card > div:first-child {
		border-radius: 1rem 1rem 0 0;
	}
	.carousel-copy h2 {
		font-size: 1.5rem;
	}
}

@media (prefers-reduced-motion: reduce) {
	.carousel-track {
		transition-duration: 0s;
	}
}
</style>
