# 春来高中 · 3D 校园漫游

[在线漫游](https://vertox-07.github.io/Chunlai-3D/) · [全部版本](https://github.com/vertox-07/Chunlai-3D/releases)

| 版本 | 内容 |
| --- | --- |
| [第三版](https://github.com/vertox-07/Chunlai-3D/releases/tag/v3) | [Windows 独立版](https://github.com/vertox-07/Chunlai-3D/releases/download/v3/ChunlaiWalk-v3-Win64.zip) · [完整 UE 5.9 工程](https://github.com/vertox-07/Chunlai-3D/releases/download/v3/ChunlaiWalk-v3-Project.zip) · [操作与构建](ChunlaiWalk/README.md) |
| [第二版](https://github.com/vertox-07/Chunlai-3D/releases/tag/v2) | 第 30 版校园模型，提供 Blender 源文件、GLB 和网页漫游 |
| [第一版](https://github.com/vertox-07/Chunlai-3D/releases/tag/v19) | 第 19 版校园模型，沿用原下载地址 |

## 第三版 · UE 校园漫游

![中心花园的凉亭与花廊](previews/pavilion.jpg)

| 教学楼与球场俯瞰 | 雪中校园全景 |
| :---: | :---: |
| ![教学楼和球场](previews/campus.jpg) | ![雪中校园](previews/snow.jpg) |
| **南门夜景** | **校园驾驶与车辆展示** |
| ![夜色中的春来高中南门](previews/gate.jpg) | ![校园道路上的剪刀门跑车](previews/car.jpg) |

## 第二版 · 网页漫游

![第 30 版中心花园俯视图](previews/garden.jpg)

第 30 版按航拍图重画中心花园的绿岛和铺地，修正凉亭的朝向、大小和位置，并把三条花廊改为斜向连接西北侧大路、餐厅方向和五号楼前。具体尺寸和遮挡部分按照片估算。网页首次加载约 119 MB，建议使用开启硬件加速的 Chrome 或 Edge。

## 操作

- 顶栏可返回全景、播放航拍镜头、测距、拾取坐标、切换昼夜或打开菜单。
- 「校园」提供六个常用地点、天气、雾量与两档画质。「工具」可选自由飞行、速度、楼名、截图和全屏。
- 左键环绕，右键平移，滚轮缩放，双击聚焦。F 切换自由飞行，WASD 移动，Q 和 E 升降。R 回全景，H 隐藏或显示界面。
- 航拍时空格暂停或继续，左右方向键逐秒查看，拖动画面接管。小屏可上下滚动菜单。

## 本地使用

通过静态 HTTP 服务打开 docs 目录。例如从仓库运行 `python -m http.server 8000 --bind 127.0.0.1 --directory docs`，访问 [本地预览](http://127.0.0.1:8000/)。

模型分块、大小和校验值在 docs/model 下。运行 `node extract.cjs` 可校验并还原 Chunlai-30.glb。若已有同名文件，脚本会停止。修改 src 后使用 Node.js 22 或更新版本运行 `npm ci` 和 `npm run build`。

## 说明与致谢

本项目是非官方的校园可视化作品。建筑尺寸、人物、室内陈设和周边环境包含模拟内容，仅供浏览欣赏，请勿用于测绘、施工、导航或实际飞行规划。

漫游控制、界面和着色器改编自 [ZYKJ-3D](https://github.com/Shanguier/zykj-3d)，保留[原项目许可与声明](src/LICENSE-ZYKJ.txt)。渲染使用 [Three.js](https://threejs.org/)（[MIT 许可](src/LICENSE-THREE.txt)）。

原创代码采用 [MIT](LICENSE) 许可。原创校园模型和文档采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) 许可，署名 vertox-07 并附本仓库链接。第三方素材保留各自的许可。

