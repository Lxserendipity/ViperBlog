<template>
	<div class="h-full w-full">
		<div
			class="grid h-[670px] w-full snap-start grid-cols-1 grid-rows-[220px_450px] items-center overflow-y-visible bg-gray-900 text-white"
		>
			<div
				class="grid h-full w-full items-end justify-start px-65 pt-10 pb-5 font-sans text-[80px] leading-none font-semibold"
			>
				Abccddefg
			</div>

			<!-- 首页推荐!带权加热度 -->
			<div class="mt-45 flex w-full snap-start flex-col items-center py-5">
				<!-- 轮播容器 -->
				<div class="flex w-full justify-end px-4 pr-20 pb-3 text-lg">
					<button @click="prevSlide" class="rounded-lg p-2 hover:bg-gray-800">◀</button>
					<button @click="nextSlide" class="rounded-lg p-2 hover:bg-gray-800">▶</button>
				</div>
				<div
					class="transition-transfrom z-5 duration-300 ease-out"
					:style="morPostHideStyle()"
				>
					<!-- 滑动区域 -->
					<div
						class="flex translate-x-1/2 justify-start transition-transform duration-1000 ease-in-out"
						:style="{
							transform: `translateX(${-350 - currentIndex * (slideWidth + gap)}px)`,
						}"
					>
						<!-- 每个卡片 -->
						<div
							v-for="(item, index) in posts"
							:key="index"
							:style="{
								width: slideWidth + 'px',
								marginRight: gap + 'px',
							}"
						>
							<div class="group perspective-[1000px] transform-3d">
								<a
									:href="`${staticURL}/item.coverLink`"
									:class="[
										'overflow-hidden rounded-2xl bg-gray-800 shadow transition duration-700 ease-in-out hover:shadow-lg',
										carouselStyle(index),
									]"
									class="grid h-120 grid-cols-[700px_300px] rounded-2xl outline outline-transparent hover:outline-gray-500"
								>
									<div class="relative overflow-hidden rounded-l-2xl">
										<img
											:src="`${staticURL}/${item.coverLink}`"
											:alt="item.title"
											class="h-full w-full object-cover transition-all duration-700 ease-out hover:scale-95 hover:rounded-2xl hover:brightness-90"
										/>
										<div
											class="pointer-events-none absolute inset-0 bg-black/15 opacity-0 transition-opacity duration-700 ease-out group-hover:opacity-100"
										></div>
									</div>
									<div class="flex h-full flex-col p-10">
										<!-- 标签 -->
										<div class="mb-8 flex flex-wrap gap-2">
											<span
												v-for="tag in useTagControl(item.tags, 5)"
												class="grid"
												:key="tag"
											>
												<span
													class="font-ellipsis max-w-30 overflow-hidden rounded-md bg-blue-100 px-2 py-1 text-sm text-ellipsis whitespace-nowrap text-blue-800"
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
										<h2
											class="line-clamp-2 text-3xl font-semibold text-gray-300"
										>
											{{ item.title }}
										</h2>
										<h3 class="text-md mt-5 line-clamp-5 text-gray-500">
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
								</a>
							</div>
						</div>
					</div>
				</div>
			</div>
			<div
				class="fixed bottom-24 left-20 z-5 text-7xl text-red-900 transition-all"
				v-show="AppFlow.scrollTop >= 440 && activeIndex == -1"
			>
				？？？？FLAG？？？？？
			</div>
		</div>
		<div class="bg-gray-900">
			<div
				class="grid w-full snap-start grid-rows-[180px_auto] bg-[#fbfbf2] pt-[120px] transition-all duration-600 ease-in-out"
				:style="morePostStyle()"
			>
				<div class="w-full pl-65">
					<span
						v-for="(char, index) in chars"
						:key="index"
						:class="[
							'inline-block h-[30px] text-7xl transition-all duration-500 ease-in-out',
							activeIndex >= index
								? 'translate-y-0 opacity-100'
								: 'translate-y-30 opacity-0',
						]"
					>
						{{ char === " " ? "\u00A0" : char }}
					</span>
				</div>
				<div
					:class="[
						'grid h-full w-full grid-cols-3 gap-5 p-30 px-65 pt-0 transition-all duration-500',
						morePostVisible ? 'translate-y-0 opacity-100' : 'translate-y-50 opacity-0',
					]"
				>
					<div v-for="(item, index) in posts" :key="index" class="w-full">
						<div
							class="group grid h-[470px] grid-rows-[200px_1fr] rounded-2xl p-1 outline outline-gray-400 transition-all duration-300 hover:bg-black/3 hover:outline-gray-600"
						>
							<div class="relative overflow-hidden rounded-xl">
								<img
									:src="`${staticURL}/${item.coverLink}`"
									:alt="item.title"
									class="h-full w-full object-cover transition-all duration-700 ease-out group-hover:scale-110"
								/>
								<div
									class="pointer-events-none absolute inset-0 bg-black/15 opacity-0 transition-all duration-700 ease-out group-hover:opacity-100"
								></div>
							</div>
							<div class="flex h-full flex-col p-5 pb-4">
								<!-- 标签 -->
								<div class="mb-3 flex flex-wrap gap-2">
									<span
										v-for="tag in useTagControl(item.tags, 4)"
										class="grid"
										:key="tag"
									>
										<span
											class="font-ellipsis max-w-30 overflow-hidden rounded-md bg-blue-100 px-1 text-sm text-ellipsis whitespace-nowrap text-blue-800"
										>
											{{ tag }}
										</span>
									</span>
									<span
										v-if="item.tags.length - 5 > 0"
										class="rounded-md bg-gray-300 px-1 text-sm text-gray-900"
									>
										+{{ item.tags.length - 5 }}
									</span>
								</div>
								<!-- 标题 -->
								<h2 class="line-clamp-2 text-xl font-semibold text-gray-800">
									{{ item.title }}
								</h2>
								<h3 class="mt-3 line-clamp-3 text-sm text-gray-500">
									{{ item.summary }}
								</h3>
								<!-- 时间与阅读时长 -->
								<div class="text-md mt-auto items-end">
									<div class="flex justify-start text-gray-800">
										{{ item.readingTime }}min
									</div>
									<div class="flex justify-start text-gray-500">
										{{ item.publishedDate }}
									</div>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>
			<div class="h-100"></div>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useStores } from "../../pinia/Stores";
import { getRecommendedPost, recommendedPost } from "../../api/Post";

const { AppFlow, MBox } = useStores();
const staticURL = import.meta.env.VITE_STATIC_URL;
const currentIndex = ref(0);
const slideWidth = 1000; // 卡片宽度
const gap = 30; // 卡片间距
const activeIndex = ref(-1);
const morePostVisible = ref(false);
const posts = ref([
	{
		articleId: 0,
		title: "EaseBlog",
		publishedDate: "Nov 25, 2025",
		category: "开发",
		tags: ["Vue", "Tailwind", "Flask"],
		summary: "感谢使用",
		coverLink: `img/banner/Default.jpg`,
		readingTime: "10",
	},
]);
//首页取前5条推荐

async function getPosts(from, step) {
	try {
		const response = await getRecommendedPost({ from: from, to: step });
		console.log("真正的数据:", response?.data ?? []);
		console.log(response);
		posts.value = response?.data;
	} catch (error) {
		MBox.useMsgBox("Error", "数据库错误", "无法获取推荐文章,请刷新页面重试");
	}
}

function useTagControl(tags, limit = 4) {
	const arr = tags || [];
	return arr.slice(0, Math.min(limit, arr.length));
}
// 主页的所有信息
function sleep(ms: number) {
	return new Promise((resolve) => setTimeout(resolve, ms));
}
const chars = ref("I'm a good boy");
async function animateChars() {
	for (let i = 0; i < chars.value.length; i++) {
		activeIndex.value++; // 激活当前字符
		await sleep(40); // 停顿一段时间
	}
}
function carouselStyle(id: number): string {
	if (id < currentIndex.value) {
		return "  [transform:rotateY(15deg)] ";
	}
	if (id > currentIndex.value) {
		return "  [transform:rotateY(-15deg)] ";
	} else {
		return "";
	}
}
function morePostStyle() {
	if (AppFlow.scrollTop >= 180) {
		return {
			transform: "translateY(0)",
			opacity: 1,
		};
	}
	return {
		transform: "translateY(100%)",
		opacity: 0,
	};
}
function morPostHideStyle() {
	if (AppFlow.scrollTop >= 600 && AppFlow.scrollTop < 900) {
		const y = (1 - (900 - AppFlow.scrollTop) / 300) * 200;
		const x = (900 - AppFlow.scrollTop) / 300 - 0.1;
		// console.log(y);
		return {
			transform: `translateY(-${y}px)`,
			opacity: `${x}`,
		};
	} else {
		if (AppFlow.scrollTop > 900) {
			return {
				transform: `-translateY(100%)`,
				opacity: 0,
			};
		}
		return {
			transform: `translateY(0)`,
			opacity: 1,
		};
	}
}

watch(
	() => AppFlow.scrollTop,
	(newVal, oldVal) => {
		if (newVal >= 700 && oldVal <= newVal) {
			animateChars();
			morePostVisible.value = true;
		}
		if (newVal <= 600) {
			activeIndex.value = -1;
			morePostVisible.value = false;
		}
		if (newVal >= 200) {
			AppFlow.switchTopBar = true;
			if (newVal < 520) {
				AppFlow.closeTopBar = true;
			} else {
				AppFlow.closeTopBar = false;
			}
		} else {
			AppFlow.closeTopBar = false;
			AppFlow.switchTopBar = false;
		}
	}
);

function prevSlide() {
	if (currentIndex.value > 0) currentIndex.value--;
}
function nextSlide() {
	if (currentIndex.value < posts.value.length - 1) currentIndex.value++;
}
onMounted(() => {
	getPosts(5, 10);
});
</script>

<style scoped lang="scss"></style>
