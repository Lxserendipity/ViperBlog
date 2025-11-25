<template>
  <div class="grid grid-cols-[45px_auto_40px_auto_35px_auto] grid-rows-1">
    <input
      type="text"
      v-model="year"
      @keydown="blockNonDigits"
      class="flex w-full appearance-none text-center outline-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
      placeholder="YYYY"
      ref="yearRef"
    />
    -
    <input
      type="text"
      v-model="month"
      @keydown="blockNonDigits"
      class="flex w-full appearance-none text-center outline-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
      placeholder="MM"
      ref="monthRef"
    />
    -
    <input
      type="text"
      v-model="day"
      @keydown="blockNonDigits"
      class="flex w-full appearance-none text-center outline-none [&::-webkit-inner-spin-button]:appearance-none [&::-webkit-outer-spin-button]:appearance-none"
      placeholder="DD"
      ref="dayRef"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";

const year = ref("");
const month = ref("");
const day = ref("");

const yearRef = ref<HTMLInputElement | null>(null);
const monthRef = ref<HTMLInputElement | null>(null);
const dayRef = ref<HTMLInputElement | null>(null);

const re = /^\d{0,4}$/;
const Props = defineProps<{
  submit: boolean;
}>();
const Emits = defineEmits<{
  (e: "updateBirthday", birthday: string): void;
}>();
watch(
  () => Props.submit,
  () => {
    Emits(
      "updateBirthday",
      `${year.value}-${month.value.padStart(2, "0")}-${day.value.padStart(2, "0")}`,
    );
  },
);

watch(year, (newVal, oldVal) => {
  const y = Number(newVal);
  if (
    !re.test(newVal) ||
    newVal.length > 4 ||
    (newVal.length == 1 && (y < 1 || y > 2))
  ) {
    year.value = oldVal;
  }
  if (newVal.length > 4) {
    month.value = newVal.slice(-1);
    monthRef.value?.focus();
  }
});
watch(month, (newVal, oldVal) => {
  const m = Number(newVal);
  if (
    !re.test(newVal) ||
    m > 12 ||
    newVal.length > 2 ||
    (newVal.length >= 2 && m < 1)
  ) {
    month.value = oldVal;
  }
  if (newVal.length > 2 || m > 12) {
    dayRef.value?.focus();
    day.value = newVal.slice(-1);
  }
  if (newVal.length <= 0) {
    yearRef.value?.focus();
  }
});
watch(day, (newVal, oldVal) => {
  const d = Number(newVal);
  if (
    !re.test(newVal) ||
    d > 31 ||
    newVal.length > 2 ||
    (newVal.length >= 2 && d < 1)
  ) {
    day.value = oldVal;
  }
  if (newVal.length <= 0) {
    monthRef.value?.focus();
  }
});
function blockNonDigits(e: KeyboardEvent) {
  const allowed = [
    "0",
    "1",
    "2",
    "3",
    "4",
    "5",
    "6",
    "7",
    "8",
    "9",
    "Backspace",
    "Tab",
    "ArrowLeft",
    "ArrowRight",
    "Delete",
  ];
  if (!allowed.includes(e.key)) {
    e.preventDefault();
  }
}
</script>

<style scoped lang="scss"></style>
