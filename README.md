# ReminderX 🎯

[English](#english) | [中文](#中文)

精美毛玻璃风格任务提醒弹窗 | Beautiful Glassmorphism Task Reminder Popup

---

## ⭐ 简介

ReminderX 是一款轻量级桌面提醒弹窗软件，采用精美的毛玻璃 (Glassmorphism) UI 设计，适合个人任务管理和截止日期追踪。

**特点**：轻量、美观、稳定、无需 AI 模型

---

## ✨ 特性

| 特性 | 说明 |
|------|------|
| 🎨 毛玻璃设计 | 渐变背景 + 圆角 + 发光边框 + 紫色光晕 |
| 🎬 动态效果 | GIF 上下滚动 + 装饰 GIF 随机运动 + 淡入淡出动画 |
| 🎯 风险分级 | 🔴 紧急 / 🔥 高 / 💛 中 / 💚 普通 |
| 📅 节日提醒 | 自动显示未来 30 天节日 |
| ⚙️ 开机自启 | 自动设置 Windows 注册表 |
| 🖱️ 拖拽关闭 | 标题栏拖拽移动 / 内容区点击关闭 |

---

## 🚀 快速开始

### 环境要求

- Python 3.8+
- PyQt6

### 安装依赖

```bash
pip install PyQt6
```

### 启动

```bash
# 方式1: 双击运行
test_qt.bat

# 方式2: 命令行
python qt_popup.py
```

---

## 📖 使用指南

### 消息格式

```
🔴 紧急任务 - 2026-03-16
🔥 高优先级 - 2026-04-08  
💛 中优先级 - 2026-03-20
💚 普通任务 - 2026-03-25
```

### 优先级图标

- `🔴` 或 `⚡` - 紧急
- `🔥` - 高
- `💛` - 中
- `💚` - 普通

### 自定义倒计时

在代码中添加：

```python
# 底部自定义倒计时（可配置）
countdown = QLabel("🎯 高考倒计时 100 天")
main_layout.addWidget(countdown)
```

---

## 🏗️ 项目结构

```
ReminderX/
├── qt_popup.py          # 主程序 (单文件)
├── airmi.gif           # 动态 GIF 资源
├── test_qt.bat         # 测试启动脚本
├── run.bat             # 后台运行脚本
├── requirements.txt    # Python 依赖
├── LICENSE             # MIT 许可证
└── README.md           # 本文件
```

---

## 🔧 代码结构 (qt_popup.py)

| 模块 | 行号 | 说明 |
|------|------|------|
| 节日数据 | 42-75 | 公历/农历节日映射 |
| 节日获取 | 77-110 | get_upcoming_holidays() |
| 时间解析 | 112-155 | parse_reminder_time() |
| 智能规则 | 157-200 | should_show_reminder() |
| 排程逻辑 | 202-245 | get_reminder_schedule() |
| 毛玻璃弹窗 | 247-595 | GlassPopup 类 |
| 开机自启 | 12-35 | set_auto_start() |

---

## 📊 技术参数

| 参数 | 值 |
|------|-----|
| 窗口尺寸 | 420 x (220-520) |
| 帧率 | 30 fps |
| CPU 占用 | < 5% |
| 内存占用 | < 80 MB |
| Python 版本 | 3.8+ |
| GUI 框架 | PyQt6 |

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

1. Fork 本仓库
2. 创建分支 (`git checkout -b feature/xxx`)
3. 提交更改
4. 推送分支
5. 创建 Pull Request

---

## 📄 许可证

MIT License - 可免费商用

---

## 📝 更新日志

### v2.0.0 (2026-03-14)

- 🎨 全新毛玻璃 UI 设计
- 🎬 动态 GIF 动画
- 🎯 风险等级颜色
- 📅 节日自动提醒
- ⚙️ 开机自启
- 🖱️ 拖拽移动 / 点击关闭
- 🔧 CPU 优化 (30fps)

---

## 🔗 相关链接

- GitHub: https://github.com/ChauzeixT/ReminderX
- 问题反馈: https://github.com/ChauzeixT/ReminderX/issues

---

# English

## ⭐ Introduction

ReminderX is a lightweight desktop reminder popup with beautiful Glassmorphism UI design, suitable for personal task management and deadline tracking.

**Features**: Lightweight, Beautiful, Stable, No AI Required

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🎨 Glassmorphism | Gradient + Rounded corners + Glowing border |
| 🎬 Animations | GIF scroll + Random movement + Fade in/out |
| 🎯 Priority Levels | 🔴 Urgent / 🔥 High / 💛 Medium / 💚 Normal |
| 📅 Holiday Alert | Auto show next 30 days holidays |
| ⚙️ Auto Start | Windows registry auto-start |
| 🖱️ Drag & Close | Drag title to move / Click content to close |

## 🚀 Quick Start

```bash
# Install
pip install PyQt6

# Run
python qt_popup.py
# or
test_qt.bat
```

## 📊 Tech Specs

| Spec | Value |
|------|-------|
| Frame Rate | 30 fps |
| CPU | < 5% |
| Memory | < 80 MB |
| Python | 3.8+ |
| Framework | PyQt6 |

## 📄 License

MIT License
