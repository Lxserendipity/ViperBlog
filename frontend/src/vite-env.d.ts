/// <reference types="vite/client" />
declare module '*.vue' {
	import { ComponentOptions } from 'vue';
	const componentOptions: ComponentOptions;
	export default componentOptions;
}
declare module "markdown-it-table-of-contents" {
  import { PluginSimple } from "markdown-it"
  const toc: PluginSimple
  export default toc
}
declare module 'vue-cropper' {
  import { DefineComponent } from 'vue';
  const VueCropper: DefineComponent<{}, {}, any>;
  export { VueCropper };
}
