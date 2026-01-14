# Stealth Screen Recorder

一款隐蔽式 Windows 屏幕录制器，可录制屏幕和系统声音。

## 功能

- 🖥️ 屏幕录制
- 🔊 系统声音录制
- 🔽 最小化到系统托盘（隐蔽模式）
- ⌨️ 全局热键 `Ctrl+F9` 控制录制

## 安装

```bash
pip install -r requirements.txt
```

## 使用

```bash
python main.py
```

或者下载 [Releases](../../releases) 中的 `StealthRecorder.exe` 直接运行。

## 打包为 EXE

```bash
pip install pyinstaller
pyinstaller --onefile --noconsole --name StealthRecorder main.py
```

生成的 exe 文件在 `dist/` 目录。

## 许可证

MIT
