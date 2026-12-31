# 第三版 · 春来高中 Windows 校园漫游

完整解压 ChunlaiWalk-v3-Win64.zip，运行 Windows/ChunlaiWalk.exe。需要支持 DirectX 12 的 Windows 64 位电脑。按 G 前往南门，空格启动航拍，V 打开车库。详见 [操作说明](Tools/独立版操作说明.txt)。

## 编辑与构建

从 [第三版发布页](https://github.com/vertox-07/Chunlai-3D/releases/tag/v3) 下载 ChunlaiWalk-v3-Project.zip。该附件包含完整 Content、配置和建模工具输入，Git 源码快照只包含配置和脚本。解压后用 Unreal Engine 5.9 打开 ChunlaiWalk.uproject，默认地图为 /Game/Maps/ChunlaiGarden。使用编辑器的 Windows Shipping 打包功能或在工程目录执行以下 PowerShell 命令，将引擎路径替换为本机安装位置。

~~~powershell
& 'D:\ue5\UE_5.9\Engine\Build\BatchFiles\RunUAT.bat' BuildCookRun "-project=$PWD\ChunlaiWalk.uproject" -noP4 -platform=Win64 -clientconfig=Shipping -cook -map=ChunlaiGarden -stage -pak -iostore -compressed -archive "-archivedirectory=$PWD\Release" -prereqs
~~~

重新生成校园几何时，从第二版下载 Chunlai-30.glb，放在与 ChunlaiWalk 同级的 Chunlai/Render 目录。直接打开工程无需重新生成。

原创代码采用 MIT 许可，原创模型和文档采用 CC BY 4.0，署名 vertox-07，来源 https://github.com/vertox-07/Chunlai-3D 。Unreal Engine 及运行库遵循各自许可。商标归各权利人所有。非官方模拟作品，尺寸和场景仅供欣赏。
