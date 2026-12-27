# 春来高中 · 3D 校园漫游

**[进入在线预览](https://vertox-07.github.io/Chunlai-3D/)**　·　[俯瞰全校](https://vertox-07.github.io/Chunlai-3D/#Overview)　·　[教学楼晚霞](https://vertox-07.github.io/Chunlai-3D/#SunsetClass)　·　[夜游校门](https://vertox-07.github.io/Chunlai-3D/#NightGate)

[![春来高中操场与教学楼的晚霞，点击进入漫游](docs/sunset.png)](https://vertox-07.github.io/Chunlai-3D/#Sunset)

虞城春来高级中学的交互式 3D 模型。第 19 版漫游沿用第 18 版校园模型，提供晴昼、夕阳、雪景和夜景。首次打开需下载约 107 MB，建议使用开启硬件加速的桌面版 Chrome 或 Edge。

## 漫游操作

- 左键拖动环绕，右键平移，滚轮缩放，双击聚焦。
- 空格播放或暂停 22 秒航拍。按 H 隐藏界面，按 R 回到全景。
- 按 F 开启自由飞行。用 WASD 移动，Q 和 E 调整高度，按住 Shift 加速。
- 在「机位」中选地点、切换光照和画质，也可以截图或导出航拍。导出 MP4 需要浏览器支持 H.264 编码。

## 模型与本地运行

[直接下载完整 GLB 模型（242 MB）](https://github.com/vertox-07/Chunlai-3D/releases/download/v19/Chunlai-18.glb)，可导入 Blender。

也可以下载或克隆仓库，在项目根目录运行 `node extract.cjs`，即可无损还原 `Chunlai-18.glb`。脚本会校验 SHA-256，已有同名文件时会停止。

`docs/` 是 GitHub Pages 的静态站点。可直接用本地 HTTP 服务器预览，例如在项目根目录运行 `python -m http.server 8000 --directory docs`，然后打开 [localhost:8000](http://localhost:8000/)。

漫游源码在 `src/`。修改后使用 Node.js 22 或更新版本运行 `npm ci` 和 `npm run build`，再提交更新后的 `docs/`。

## 说明与致谢

本项目是非官方的校园可视化作品。建筑尺寸、人物、室内陈设和周边环境包含模拟内容，仅供浏览欣赏，请勿用于测绘、施工、导航或实际飞行规划。

漫游控制、界面和着色器改编自 [ZYKJ-3D](https://github.com/Shanguier/zykj-3d)，保留[原项目许可与声明](src/LICENSE-ZYKJ.txt)。渲染使用 [Three.js](https://threejs.org/)（[MIT 许可](src/LICENSE-THREE.txt)）。
