# Diablo IV Auto Fishing Script / 暗黑破坏神4自动钓鱼脚本

- [中文版使用说明](#中文版)
- [English Documentation](#english-version)

---

## 中文版

这个项目是一个基于图像识别（OpenCV）和键鼠模拟的自动钓鱼脚本。
它只做本地屏幕截图识别，不读取游戏内存，用来降低触碰反作弊的风险。

### 准备工作
1. 安装 Python 3.8 及以上版本。
2. 在当前目录安装依赖：`pip install -r requirements.txt`
3. 在游戏里截取“鱼上钩”时人物头顶出现的圆形提示图标，裁成一张干净的小图，保存为 `target.png` 并放在本目录。

### 可视化配置界面
脚本的主要参数都放在 `config.json` 中，可以直接修改，但推荐使用一体化可视化界面进行直观配置：
```bash
python config_gui.py
```

图形界面支持：
- 语言一键切换：界面右上角自带 **中文 / English** 切换按钮。
- 直接修改热键、延迟、阈值等配置项。
- 点击“框选检测范围”，在全屏半透明蒙层上用鼠标拖拽出识别区域。
- 点击“记录当前鼠标为抛线点”，把当前鼠标位置换算成抛线按钮偏移。
- 在同一个窗口里直接启动和停止钓鱼。
- 在同一个窗口里查看运行状态和实时日志。

### 字段说明 (config.json)
- `hotkeys.exit`: 紧急停止脚本的快捷键 (如 `f12`)。
- `hotkeys.reel_in`: 收杆按键。`left` 表示鼠标左键。
- `delays.cast_wait_time`: 抛竿后等待浮漂稳定的时间。
- `delays.catch_wait_time`: 收杆后等待动画结束的时间。
- `cast_button.offset_x / offset_y`: 按下 `E` 打开轮盘后，“投掷钓线”按钮相对屏幕中心的偏移量。
- `detection.threshold`: 模板匹配阈值。漏识别时调低，误识别时调高。
- `detection.region_width / region_height`: 检测区域的宽高。
- `detection.show_debug_window`: 设为 `true` 时，脚本运行后会显示一个 `Debug Vision` 窗口，用于可视化观察检测区域。

### 图像检测逻辑简介
当前检测使用的是 OpenCV 的模板匹配：
1. 每次只截取配置里的检测区域，不扫描整个屏幕，不仅运行快且能极大减少误识别。
2. 把截取的区域转成灰度图，通过 `cv2.matchTemplate(..., cv2.TM_CCOEFF_NORMED)` 搜索 `target.png` 模板的相似度。
3. 只要最高相似度高于设定的 `threshold`，就判定为鱼已上钩并自动执行收杆。

### 运行方式
建议以管理员权限打开终端后运行一体化界面：
```bash
python config_gui.py
```
保存参数后，点击“启动钓鱼”即可。如果你更喜欢纯控制台模式，也可以直接运行 `python main.py`。

---

## English Version

This project is an auto-fishing script based on image recognition (OpenCV) and keyboard/mouse simulation.
It only uses local screen capture and does not read game memory, which helps reduce anti-cheat risk.

### Preparation
1. Install Python 3.8 or above.
2. Install dependencies in this directory: `pip install -r requirements.txt`
3. Capture the circular bite icon that appears above the character's head when a fish bites, crop it cleanly, save it as `target.png`, and place it in this folder.

### Visual Configuration GUI
Most parameters are stored in `config.json`, but we highly recommend using the integrated visual GUI to adjust settings intuitively:
```bash
python config_gui.py
```

The GUI supports:
- One-click language toggle (English/中文) in the top bar.
- Editing hotkeys, delays, and thresholds directly.
- Clicking **Select Region** to drag a rectangle on a fullscreen transparent overlay to define the detection zone.
- Clicking **Capture Cast Point** to convert the current cursor position into cast-button screen offsets.
- Starting and stopping the fishing loop from within the window.
- Viewing runtime status and live logs directly.

### Field Reference (config.json)
- `hotkeys.exit`: Emergency stop hotkey (e.g., `f12`).
- `hotkeys.reel_in`: Reel-in key. `left` means left mouse button.
- `delays.cast_wait_time`: Delay after casting before scanning starts.
- `delays.catch_wait_time`: Delay after reeling in to wait for the animation to finish.
- `cast_button.offset_x / offset_y`: Offset of the "Cast Line" button relative to screen center after hitting `E`.
- `detection.threshold`: Template matching threshold. Lower it for misses, raise it for false positives.
- `detection.region_width / region_height`: Size of the detection area.
- `detection.show_debug_window`: When set to `true`, opens a `Debug Vision` window showing the live feed of the cropped detection zone.

### Detection Logic
The script relies on OpenCV template matching:
1. It captures only the configured detection area, bypassing fullscreen scans to maximize performance and minimize false positives.
2. The cropped frame is converted to grayscale, and `cv2.matchTemplate(..., cv2.TM_CCOEFF_NORMED)` scans it against the `target.png` template.
3. If the highest similarity exceeds the configured `threshold`, the bot confirms a bite and automatically triggers the reel-in sequence.

### Running the Script
It is recommended to run the integrated GUI as an administrator:
```bash
python config_gui.py
```
After saving your parameters, simply click **Start**. 
If you prefer a pure command-line interface, you can still run `python main.py` directly.
