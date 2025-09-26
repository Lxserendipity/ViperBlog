z-index:
  errorBox 60
  login 50
  login-overlay 40
  humburger,title 30 
  menu 20
  menu-overlay 10
  UserDropDown 9


![alt text](image-1.png)
📁 Vue 3 项目推荐结构
bash
my-vue3-app/
├── public/                # 静态资源目录，index.html 通常在这里
├── src/                   # 源代码目录
│   ├── assets/            # 图片、字体等静态资源
│   ├── components/        # 通用组件（可复用的 UI 单元）
│   ├── views/             # 页面级组件（通常与路由对应）
│   ├── layouts/           # 页面布局组件（如导航栏、侧边栏）
│   ├── router/            # 路由配置（使用 Vue Router）
│   ├── store/             # 状态管理（如使用 Pinia 或 Vuex）
│   ├── composables/       # 自定义组合式函数（Composition API）
│   ├── services/          # 与后端交互的 API 封装
│   ├── utils/             # 工具函数
│   ├── directives/        # 自定义指令
│   ├── plugins/           # 插件注册（如第三方库）
│   ├── types/             # TypeScript 类型定义（如果使用 TS）
│   ├── App.vue            # 根组件
│   └── main.ts            # 项目入口文件（TS）或 main.js（JS）
├── .env                   # 环境变量配置
├── vite.config.ts         # Vite 配置文件（或 vue.config.js）
├── tsconfig.json          # TypeScript 配置（如果使用 TS）
└── package.json           # 项目依赖和脚本


🧩 补充说明
composables/ 是 Vue 3 的亮点之一，用于封装逻辑复用。

layouts/ 有助于统一页面结构，特别适合多页面应用。

services/ 通常使用 Axios 或 Fetch 封装 API 请求。

store/ 推荐使用 Pinia 替代 Vuex，更轻量、现代。

如果你正在搭建自己的 Vue 3 项目，我可以帮你生成一个完整的模板结构或配置文件。你想用 Vite 还是 Vue CLI 来启动项目呢？

当然可以，Strong！下面是整理好的纯文本内容，适合保存为 `.txt` 文件并正常显示：

---

CSS Transition 属性详解  
=======================

CSS 中的 `transition` 属性用于控制元素在属性变化时的动画过渡效果。它可以让样式变化变得平滑、自然，提升用户体验。

---

一、基本语法  
------------

```css
.element {
  transition: property duration timing-function delay;
}
```

---

二、参数详解  
------------

1. **property**：要过渡的属性  
   指定哪些 CSS 属性参与动画过渡。

   常用值：
   - all：所有可动画的属性
   - opacity：透明度
   - transform：位移、缩放、旋转等
   - background-color：背景颜色变化
   - width / height：尺寸变化
   - left / top：位置变化（需配合定位）

   示例：
   ```css
   .box {
     transition: background-color 0.3s;
   }
   .box:hover {
     background-color: red;
   }
   ```

2. **duration**：动画持续时间  
   控制动画从开始到结束的时间长度。

   常用值：
   - 0.3s：300 毫秒，常用于按钮动画
   - 1s：1 秒，适合视觉过渡
   - 500ms：0.5 秒，中等速度

   示例：
   ```css
   .box {
     transition: transform 0.5s;
   }
   .box:hover {
     transform: scale(1.1);
   }
   ```

3. **timing-function**：动画节奏（缓动函数）  
   控制动画的速度变化曲线。

   常用值：
   - ease：默认值，缓慢开始和结束
   - linear：匀速运动
   - ease-in：慢开始，快结束
   - ease-out：快开始，慢结束
   - ease-in-out：慢开始慢结束
   - cubic-bezier(x,y,x,y)：自定义缓动曲线

   示例：
   ```css
   .box {
     transition: transform 0.5s ease-in-out;
   }
   ```

4. **delay**：动画延迟时间  
   设置动画在属性变化后延迟多久开始。

   常用值：
   - 0s：无延迟
   - 0.2s：延迟 200 毫秒开始动画
   - 1s：延迟 1 秒开始动画

   示例：
   ```css
   .box {
     transition: opacity 0.5s ease 0.2s;
   }
   ```

---

三、综合写法示例  
----------------

```css
.button {
  transition: background-color 0.3s ease-in-out 0.1s;
}
.button:hover {
  background-color: #ff6600;
}
```

---

四、多属性写法  
--------------

你可以同时设置多个属性的过渡：

```css
.box {
  transition: transform 0.3s ease, opacity 0.5s ease-in;
}
```

---

五、调试建议  
------------

- 使用浏览器 DevTools 查看动画属性
- 使用 `animation-play-state: paused` 暂停动画
- 使用 `will-change` 提前声明动画属性，提升性能

当然可以，Strong！以下是整理好的纯文本内容，适合保存为 `.txt` 文件并正常显示：

---

CSS 控制方向详解  
================

CSS 中控制动画方向，主要通过两个核心技术实现：

1. `transform`：控制元素的视觉变换（方向、位置、角度等）
2. `animation-direction`：控制关键帧动画的播放方向（正向、反向、交替）

---

一、使用 transform 控制方向  
----------------------------

`transform` 是 CSS 中最强大的视觉变换属性，可以让元素在二维或三维空间中移动、旋转、缩放。

常用变换函数：

- translateX(px)：水平移动，例如 `translateX(100px)` 向右
- translateY(px)：垂直移动，例如 `translateY(-50px)` 向上
- rotate(deg)：旋转，例如 `rotate(45deg)` 顺时针
- scale(n)：缩放，例如 `scale(1.2)` 放大 20%
- skewX(deg)：水平倾斜，例如 `skewX(20deg)`
- matrix(...)：组合变换（高级用法）

示例：按钮点击后向右移动

```css
.box {
  transition: transform 0.5s ease;
}
.box.active {
  transform: translateX(100px);
}
```

---

二、使用 animation-direction 控制播放方向  
------------------------------------------

当使用 @keyframes 定义动画时，可以通过 animation-direction 控制动画的播放顺序。

常用值：

- normal：默认，从 from 到 to
- reverse：从 to 到 from
- alternate：正向一次，反向一次
- alternate-reverse：反向一次，正向一次

示例：左右来回移动

```css
@keyframes slide {
  from { transform: translateX(0); }
  to { transform: translateX(100px); }
}

.box {
  animation: slide 1s ease-in-out infinite;
  animation-direction: alternate;
}
```

---

三、组合方向控制技巧  
----------------------

可以组合多个变换函数：

```css
.box {
  transform: translateX(50px) rotate(10deg) scale(1.1);
}
```

也可以在关键帧中控制方向变化：

```css
@keyframes fly {
  0%   { transform: translateX(0); }
  25%  { transform: translateX(100px); }
  50%  { transform: translateY(50px); }
  75%  { transform: translateX(-100px); }
  100% { transform: translateY(0); }
}
```

---

四、方向控制的应用场景  
------------------------

- 菜单滑入滑出：使用 translateX
- 弹窗弹出：使用 translateY
- 卡片翻转：使用 rotateY + perspective
- 元素放大缩小：使用 scale
- 来回移动：使用 @keyframes + alternate
- 旋转动画：使用 rotate + infinite

---
