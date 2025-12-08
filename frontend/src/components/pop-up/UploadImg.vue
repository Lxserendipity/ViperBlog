<template>
	<div
		class="fixed top-1/2 left-1/2 z-5 grid h-140 w-140 -translate-x-1/2 -translate-y-1/2 transform gap-5 rounded-3xl bg-white p-10 shadow-2xl transition-all duration-500"
		:class="mainClass"
	>
		<button
			@click="closeThis()"
			class="absolute top-8 right-8 cursor-pointer transition hover:scale-110 active:scale-95"
		>
			<svg
				xmlns="http://www.w3.org/2000/svg"
				viewBox="0 0 24 24"
				fill="none"
				stroke="currentColor"
				stroke-width="2"
				stroke-linecap="round"
				stroke-linejoin="round"
				class="h-7 w-7"
			>
				<line x1="18" y1="6" x2="6" y2="18" />
				<line x1="6" y1="6" x2="18" y2="18" />
			</svg>
		</button>
		<div>
			<div class="text-xl leading-relaxed font-medium">上传图片</div>
			<div class="text-sm text-gray-500">请上传不大于4M的jpg或png格式文件</div>
		</div>
		<div v-if="imgIsValid" class="grid h-60 w-120 place-items-center">
			<vueCropper
				class="h-full w-full"
				ref="cropper"
				:img="cropperOption.img"
				:outputSize="cropperOption.outputSize"
				:outputType="cropperOption.outputType"
				:autoCrop="cropperOption.autoCrop"
				:centerBox="cropperOption.centerBox"
				:autoCropWidth="cropperOption.autoCropWidth"
				:autoCropHeight="cropperOption.autoCropHeight"
				:fixed="cropperOption.fixed"
				:info="cropperOption.info"
				:fixedNumber="cropperOption.fixedNumber"
				:full="cropperOption.full"
				:high="cropperOption.high"
			></vueCropper>
		</div>
		<label for="img" class="grid cursor-pointer place-items-center" v-show="!imgIsValid">
			<input id="img" type="file" accept="image/*" @change="onFileChange" hidden />
			<div
				class="mx-5 grid h-50 w-100 place-items-center rounded-2xl border-3 border-dashed border-gray-500 text-lg font-semibold"
			>
				+添加图片
			</div>
		</label>
		<div class="grid grid-cols-3 gap-3">
			<button
				:disabled="!imgIsValid"
				type="button"
				@click="selectSector()"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
				:style="clickedStyle"
			>
				选择区域
			</button>
			<button
				@click="reset()"
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				重置
			</button>
			<button
				@click="reload()"
				type="button"
				class="h-10 cursor-pointer rounded-lg border border-gray-200 transition hover:bg-gray-50"
			>
				更换图片
			</button>
		</div>
		<div>
			<button
				@click="uploadImg()"
				class="focus:shadow:lg h-10 w-full transform cursor-pointer rounded-xl bg-gray-900 text-white transition duration-250 ease-in-out hover:scale-105 hover:bg-gray-800 hover:shadow-xl focus:bg-gray-900 focus:ring-2 focus:ring-gray-900 focus:ring-offset-2 active:scale-95"
			>
				上传
			</button>
		</div>
	</div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import { useStores } from "../../pinia/Stores";
import "vue-cropper/dist/index.css";
import { VueCropper } from "vue-cropper";

const props = defineProps<{
	isFixed: boolean;
	widthRate: number;
	heightRate: number;
}>();
const emits = defineEmits<{
	(e: "accept", img: Blob): void;
	(e: "close"): void;
}>();
const { MBox } = useStores();
const clickSelectSector = ref(false);
const imgIsValid = ref(false);
const cropper = ref();
const cropperOption = reactive({
	img: "",
	full: true,
	outputSize: 3,
	outputType: "png",
	autoCrop: true,
	centerBox: false,
	autoCropWidth: 300,
	autoCropHeight: 300,
	fixed: true,
	info: true,
	fixedNumber: [1, 2],
	high: true,
});
const mainClass = ref("opacity-0 scale-30");
onMounted(() => {
	setTimeout(() => {
		mainClass.value = "opacity-100 scale-100";
	}, 10);

	if (props.isFixed) cropperOption.fixed = props.isFixed;
	if (props.heightRate && props.widthRate)
		cropperOption.fixedNumber = [props.widthRate, props.heightRate];
});
const onFileChange = (e: Event) => {
	imgIsValid.value = false;
	const target = e.target as HTMLInputElement;
	const f = target.files?.[0];
	if (!f) return;

	const allowedTypes = ["image/png", "image/jpeg"];
	if (!allowedTypes.includes(f.type)) {
		MBox.useMsgBox("Error", "图片格式错误", "只能上传.png和.jpg格式的图片");
		cropperOption.img = "";
		return;
	}
	const url = URL.createObjectURL(f);

	cropperOption.img = url;
	const sizeInBytes = f.size;
	if (sizeInBytes > 1024 * 1024 * 10) {
		MBox.useMsgBox("Error", "图片大小超过限制", "只能上传10MB以内大小的图片");
		cropperOption.img = "";
		return;
	}
	imgIsValid.value = true;
};
const clickedStyle = computed(() => {
	if (clickSelectSector.value && imgIsValid.value) {
		return { background: "black", color: "white" };
	}
});
function closeThis() {
	mainClass.value = "opacity-0 scale-30";
	setTimeout(() => {
		emits("close");
	}, 500);
}
function selectSector() {
	if (imgIsValid) clickSelectSector.value = !clickSelectSector.value;
	if (clickSelectSector.value) {
		cropper.value.clearCrop();
		cropper.value.startCrop();
	} else {
		cropper.value.stopCrop();
	}
}
function reload() {
	const el = document.getElementById("img");
	if (el) {
		el.click(); // 模拟点击
	}
}
function reset() {
	if (imgIsValid.value) {
		clickSelectSector.value = false;
		imgIsValid.value = false;
		setTimeout(() => {
			imgIsValid.value = true;
		}, 1);
	}
}
function uploadImg() {
	cropper.value.getCropBlob((data: Blob) => {
		emits("accept", data);
		closeThis();
	});
}
</script>

<style scoped lang="scss"></style>
