import MarkdownIt from "markdown-it";
import hljs from "highlight.js";

// 创建 MarkdownIt 实例
const md = new MarkdownIt();

// 设置高亮逻辑
md.set({
	highlight: (str, lang) => {
		if (lang && hljs.getLanguage(lang)) {
			try {
				return `<pre class="hljs"><code>${hljs.highlight(str, { language: lang }).value}</code></pre>`;
			} catch (_) {}
		}
		return `<pre class="hljs"><code>${md.utils.escapeHtml(str)}</code></pre>`;
	},
});
md.render("![Image](https://example.com/image.png)");

export { md };
