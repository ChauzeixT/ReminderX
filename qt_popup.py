"""
ReminderX - 精美毛玻璃弹窗
参考 glassmorphism 设计规范
支持开机启动 + 后台运行
"""
import sys
import os
import re
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QFrame)
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, QPoint, QSize
from PyQt6.QtGui import QFont, QMovie, QColor, QPainter, QBrush, QPainterPath, QLinearGradient, QPen

def set_auto_start(enable=True):
    """设置开机自启"""
    app_name = "ReminderX"
    exe_path = sys.executable
    script_path = os.path.abspath(__file__)
    
    try:
        import winreg
        key = winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
            0,
            winreg.KEY_SET_VALUE
        )
        if enable:
            winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, f'"{exe_path}" "{script_path}" --minimized')
        else:
            try:
                winreg.DeleteValue(key, app_name)
            except:
                pass
        winreg.CloseKey(key)
        return True
    except Exception as e:
        print(f"设置开机启动失败: {e}")
        return False

def get_chinese_holidays(year=None):
    """获取当年农历节日"""
    # 2026年节日（简单映射）
    holidays = {
        "01-01": "元旦",
        "02-14": "情人节",
        "03-08": "妇女节",
        "03-12": "植树节",
        "04-04": "清明节",
        "05-01": "劳动节",
        "05-04": "青年节",
        "06-01": "儿童节",
        "07-01": "建党节",
        "08-01": "建军节",
        "09-10": "教师节",
        "10-01": "国庆节",
        "12-25": "圣诞节",
    }
    # 农历节日（近似公历日期，2026年）
    lunar_holidays = {
        "01-01": "春节",
        "01-15": "元宵节",
        "02-02": "龙抬头",
        "05-05": "端午节",
        "07-07": "七夕节",
        "07-15": "中元节",
        "08-15": "中秋节",
        "09-09": "重阳节",
        "12-08": "腊八节",
    }
    return holidays, lunar_holidays

def get_upcoming_holidays(days=30):
    """获取未来几天的节日"""
    holidays, lunar = get_chinese_holidays()
    today = datetime.now()
    results = []
    
    for i in range(days):
        date = today + timedelta(days=i)
        date_str = date.strftime("%m-%d")
        
        # 公历节日
        if date_str in holidays:
            if i == 0:
                results.append(f"🎉 今天 {holidays[date_str]}")
            elif i == 1:
                results.append(f"🎉 明天 {holidays[date_str]}")
            else:
                results.append(f"🎉 {i}天后({date.strftime('%m-%d')}) {holidays[date_str]}")
        
        # 农历节日
        if date_str in lunar:
            if i == 0:
                results.append(f"🧧 今天 {lunar[date_str]}")
            elif i == 1:
                results.append(f"🧧 明天 {lunar[date_str]}")
            else:
                results.append(f"🧧 {i}天后({date.strftime('%m-%d')}) {lunar[date_str]}")
    
    return results

def parse_reminder_time(msg):
    """解析提醒时间，返回(提醒时间, 是否紧急)"""
    from datetime import datetime, timedelta
    
    now = datetime.now()
    
    # 提取日期
    patterns = [
        r"(\d{4})-(\d{1,2})-(\d{1,2})",  # 2026-03-16
        r"(\d{1,2})/(\d{1,2})",           # 03/16
    ]
    
    target_date = None
    is_urgent = "⚡" in msg or "紧急" in msg or "urgent" in msg.lower()
    
    for pattern in patterns:
        match = re.search(pattern, msg)
        if match:
            if len(match.groups()) == 3:
                year, month, day = map(int, match.groups())
                target_date = datetime(year, month, day)
            else:
                month, day = map(int, match.groups())
                year = now.year
                target_date = datetime(year, month, day)
            break
    
    if not target_date:
        return None, is_urgent
    
    # 计算时间差
    hours_until = (target_date - now).total_seconds() / 3600
    
    return {
        "target": target_date,
        "hours": hours_until,
        "is_urgent": is_urgent
    }, is_urgent

def should_show_reminder(reminder_info):
    """根据规则判断是否显示提醒"""
    if not reminder_info:
        return True
    
    hours = reminder_info.get("hours", 0)
    is_urgent = reminder_info.get("is_urgent", False)
    
    # 紧急当天多次提醒
    if is_urgent:
        return True
    
    # 超过36小时一定提醒
    if hours > 36:
        return True
    
    # 不定时 >6小时 显示
    if 6 < hours <= 36:
        return True
    
    return False

def get_reminder_schedule(messages):
    """获取需要显示的提醒及其显示时间"""
    from datetime import datetime, timedelta
    import random
    
    now = datetime.now()
    reminders = []
    
    for msg in messages:
        info, is_urgent = parse_reminder_time(msg)
        
        if should_show_reminder(info):
            if is_urgent:
                # 紧急提醒：早中晚多次提醒
                times = [
                    now.replace(hour=8, minute=0),
                    now.replace(hour=12, minute=0),
                    now.replace(hour=18, minute=0),
                    now.replace(hour=21, minute=0),
                ]
                for t in times:
                    if t > now:
                        reminders.append((t, msg))
            else:
                # 普通提醒：随机一个时间
                if info and info["hours"] > 36:
                    # 超过36小时，提前一天提醒
                    show_time = info["target"] - timedelta(days=1)
                    show_time = show_time.replace(hour=9, minute=random.randint(0, 59))
                else:
                    # 其他情况当天提醒
                    show_time = now.replace(hour=9, minute=random.randint(0, 59))
                    if show_time <= now:
                        show_time = now + timedelta(hours=1)
                
                reminders.append((show_time, msg))
    
    # 按时间排序
    reminders.sort(key=lambda x: x[0])
    return reminders

try:
    print("启动...")
    
    class GlassPopup(QWidget):
        def __init__(self, title, messages, character_gif=None, duration=60000):
            super().__init__()
            self.character_gif = character_gif
            self.duration = duration
            self.init_ui(title, messages)
        
        def paintEvent(self, event):
            """绘制毛玻璃效果"""
            painter = QPainter(self)
            painter.setRenderHint(QPainter.RenderHint.Antialiasing)
            
            # 圆角矩形路径
            path = QPainterPath()
            rect = self.rect()
            path.addRoundedRect(rect.x(), rect.y(), rect.width(), rect.height(), 24, 24)
            
            # 毛玻璃背景 - 使用半透明渐变
            gradient = QLinearGradient(0, 0, self.width(), self.height())
            gradient.setColorAt(0, QColor(30, 30, 50, 200))   # 深蓝紫
            gradient.setColorAt(0.5, QColor(25, 25, 45, 210))  # 中间
            gradient.setColorAt(1, QColor(35, 35, 55, 200))   # 底部偏亮
            
            painter.fillPath(path, QBrush(gradient))
            
            # 顶部光晕效果
            painter.setPen(Qt.PenStyle.NoPen)
            top_gradient = QLinearGradient(0, 0, 0, 80)
            top_gradient.setColorAt(0, QColor(167, 139, 250, 60))  # 紫色光晕
            top_gradient.setColorAt(1, QColor(167, 139, 250, 0))
            painter.fillRect(0, 0, self.width(), 80, top_gradient)
            
            # 边框发光
            pen = QPen(QColor(167, 139, 250, 100))
            pen.setWidth(1)
            painter.setPen(pen)
            painter.drawRoundedRect(1, 1, self.width()-2, self.height()-2, 24, 24)
            
            # 内部高光边框
            inner_pen = QPen(QColor(255, 255, 255, 15))
            inner_pen.setWidth(1)
            painter.setPen(inner_pen)
            painter.drawRoundedRect(3, 3, self.width()-6, self.height()-6, 22, 22)
        
        def start_gif_animation(self):
            """GIF 上下滚动动画"""
            if not hasattr(self, 'gif_label') or not self.gif_label:
                return
            
            container_height = 180
            gif_height = 70
            scroll_range = container_height - gif_height
            
            self.gif_anim = QPropertyAnimation(self.gif_label, b"pos")
            self.gif_anim.setDuration(2000)
            self.gif_anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
            
            start_y = (container_height - gif_height) // 2
            start_pos = self.gif_label.pos()
            end_pos = QPoint(start_pos.x(), start_y + scroll_range)
            
            self.gif_anim.setKeyValueAt(0, start_pos)
            self.gif_anim.setKeyValueAt(0.5, end_pos)
            self.gif_anim.setKeyValueAt(1, start_pos)
            
            self.gif_anim.setLoopCount(-1)
            self.gif_anim.start()
            
            # 添加两个随机运动的装饰 GIF
            self.add_decoration_gifs()
        
        def add_decoration_gifs(self):
            """添加随机运动的装饰 GIF - 使用 airmi.gif"""
            import random
            
            # 查找 airmi.gif
            gif_path = "airmi.gif"
            if not os.path.exists(gif_path):
                for path in ["D:/openclaw_DIY/reminderx/airmi.gif", "/mnt/d/openclaw_DIY/reminderx/airmi.gif"]:
                    if os.path.exists(path):
                        gif_path = path
                        break
            
            self.decoration_gifs = []
            
            for i in range(2):
                deco_label = QLabel(self)
                deco_label.setFixedSize(50, 50)
                deco_label.setStyleSheet("background: transparent;")
                
                movie = QMovie(gif_path)
                movie.setScaledSize(QSize(45, 45))
                deco_label.setMovie(movie)
                movie.start()
                
                # 随机位置
                start_x = random.randint(30, self.width() - 80)
                start_y = random.randint(30, self.height() - 80)
                deco_label.move(start_x, start_y)
                deco_label.show()
                
                self.decoration_gifs.append({
                    "label": deco_label,
                    "x": float(start_x),
                    "y": float(start_y),
                    "vx": random.choice([-1, 1]) * random.uniform(30, 60),
                    "vy": random.choice([-1, 1]) * random.uniform(30, 60)
                })
            
            # 启动动画定时器
            self._deco_timer = QTimer(self)
            self._deco_timer.timeout.connect(self._animate_decos)
            self._deco_timer.start(33)  # ~30fps (省CPU)
        
        def _animate_decos(self):
            """动画更新"""
            if not self.isVisible():
                return
            
            for deco in self.decoration_gifs:
                # 移动
                deco["x"] += deco["vx"] * 0.016
                deco["y"] += deco["vy"] * 0.016
                
                # 边界反弹
                if deco["x"] <= 10 or deco["x"] >= self.width() - 50:
                    deco["vx"] *= -1
                if deco["y"] <= 10 or deco["y"] >= self.height() - 50:
                    deco["vy"] *= -1
                
                # 更新位置
                deco["label"].move(int(deco["x"]), int(deco["y"]))
        
        def animate_decorations(self):
            """装饰 GIF 动画 - 现在使用 QPropertyAnimation"""
            pass
        
        def animate_gif(self):
            """GIF 浮动动画（已弃用）"""
            pass
        
        def init_ui(self, title, messages):
            # 无边框 + 置顶 + 允许点击穿透
            self.setWindowFlags(Qt.WindowType.FramelessWindowHint | 
                              Qt.WindowType.WindowStaysOnTopHint |
                              Qt.WindowType.Tool)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
            self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            
            # 尺寸计算 - 增大高度以容纳 GIF 滚动
            base_height = 220
            msg_height = 28  # 更紧凑
            height = base_height + len(messages) * msg_height
            width = 420
            
            # 限制最大高度
            height = min(height, 520)
            
            self.setFixedSize(width, height)
            
            # 右下角位置
            screen = QApplication.primaryScreen().availableGeometry()
            x = screen.width() - width - 40
            y = screen.height() - height - 120
            self.move(x, y)
            
            # 主布局
            main_layout = QVBoxLayout(self)
            main_layout.setContentsMargins(24, 20, 24, 20)
            main_layout.setSpacing(12)
            
            # ===== 标题栏 =====
            title_layout = QHBoxLayout()
            title_layout.setSpacing(10)
            
            # 左侧装饰 - 圆形光点
            dot = QLabel("●")
            dot.setStyleSheet("color: #a78bfa; font-size: 10px;")
            title_layout.addWidget(dot)
            
            # 标题
            title_label = QLabel(title)
            title_label.setFont(QFont("思源黑体, Source Han Sans SC, Noto Sans CJK SC, 微软雅黑", 14, QFont.Weight.Bold))
            title_label.setStyleSheet("color: #ffffff; font-weight: 600; letter-spacing: 1px;")
            title_layout.addWidget(title_label)
            
            title_layout.addStretch()
            
            # 倒计时和时间 - 垂直排列
            time_container = QWidget()
            time_layout = QVBoxLayout(time_container)
            time_layout.setContentsMargins(0, 0, 0, 0)
            time_layout.setSpacing(2)
            
            # 倒计时（在上面）
            countdown_label = QLabel()
            countdown_label.setFont(QFont("思源黑体, Source Han Sans SC, Noto Sans CJK SC, 微软雅黑", 10, QFont.Weight.Bold))
            countdown_label.setStyleSheet("color: #f87171; font-weight: bold;")
            
            # 计算最近紧急事项的倒计时
            if messages:
                from datetime import datetime, timedelta
                now = datetime.now()
                min_hours = 999
                for msg in messages:
                    info, _ = parse_reminder_time(msg)
                    if info and info["hours"] > 0 and info["hours"] < min_hours:
                        min_hours = info["hours"]
                
                if min_hours < 999:
                    days = int(min_hours // 24)
                    hours = int(min_hours % 24)
                    if days > 0:
                        countdown_label.setText(f"⏰ {days}天{hours}时")
                    else:
                        countdown_label.setText(f"⏰ {hours}小时")
                else:
                    countdown_label.setText("")
            
            time_layout.addWidget(countdown_label)
            
            # 时间（在下面）
            time_label = QLabel(datetime.now().strftime("%H:%M"))
            time_label.setFont(QFont("思源黑体, Source Han Sans SC, Noto Sans CJK SC, 微软雅黑", 8))
            time_label.setStyleSheet("color: #64748b;")
            time_layout.addWidget(time_label)
            
            title_layout.addWidget(time_container)
            
            # 关闭按钮
            close_btn = QPushButton("✕")
            close_btn.setFixedSize(28, 28)
            close_btn.setFont(QFont("思源黑体, Source Han Sans SC, Noto Sans CJK SC, 微软雅黑", 11, QFont.Weight.Light))
            close_btn.setStyleSheet("""
                QPushButton {
                    background: rgba(255, 255, 255, 0.1);
                    color: #94a3b8;
                    border: none;
                    border-radius: 14px;
                }
                QPushButton:hover {
                    background: rgba(255, 255, 255, 0.2);
                    color: #f8fafc;
                }
            """)
            close_btn.clicked.connect(self.close)
            title_layout.addWidget(close_btn)
            
            # 标题栏容器（用于拖拽）
            header_container = QWidget()
            header_layout = QVBoxLayout(header_container)
            header_layout.setContentsMargins(0, 0, 0, 0)
            header_layout.setSpacing(0)
            header_layout.addLayout(title_layout)
            
            # 设置标题栏高度用于拖拽检测
            self._title_height = 50
            
            main_layout.addWidget(header_container)
            
            # ===== 分隔线 =====
            sep = QFrame()
            sep.setFixedHeight(1)
            sep.setStyleSheet("background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 transparent, stop:0.5 rgba(167, 139, 250, 0.3), stop:1 transparent);")
            main_layout.addWidget(sep)
            
            # ===== 内容区域 =====
            content_layout = QHBoxLayout()
            content_layout.setSpacing(8)
            
            # GIF 区域 - 带滚动/移动动画
            if self.character_gif and os.path.exists(self.character_gif):
                gif_container = QWidget()
                gif_container.setFixedWidth(85)
                gif_container.setFixedHeight(180)
                gif_container.setStyleSheet("background: transparent;")
                gif_layout = QVBoxLayout(gif_container)
                gif_layout.setContentsMargins(0, 0, 0, 0)
                gif_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
                
                # GIF 标签
                self.gif_label = QLabel()
                self.gif_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.movie = QMovie(self.character_gif)
                self.movie.setScaledSize(QSize(70, 70))
                self.gif_label.setMovie(self.movie)
                self.movie.start()
                gif_layout.addWidget(self.gif_label)
                
                content_layout.addWidget(gif_container)
                
                # 浮动动画
                self.start_gif_animation()
            
            # 消息列表
            msg_container = QWidget()
            msg_layout = QVBoxLayout(msg_container)
            msg_layout.setContentsMargins(0, 0, 0, 0)
            msg_layout.setSpacing(0)  # 消息之间非常紧凑
            
            for msg in messages:
                # 每条消息
                msg_row = QHBoxLayout()
                msg_row.setSpacing(0)
                
                # 消息文本（先显示）
                msg_text = msg.replace("⚡", "").replace("🔥", "").replace("💛", "").replace("💚", "").replace("🔴", "").replace("🟠", "").replace("🟢", "").replace("🟡", "").strip()
                msg_text = " ".join(msg_text.split())
                
                msg_label = QLabel(msg_text)
                msg_label.setFont(QFont("思源黑体, Source Han Sans SC, Noto Sans CJK SC, 微软雅黑", 9, QFont.Weight.Medium))
                msg_label.setWordWrap(True)
                msg_row.addWidget(msg_label)
                msg_row.addStretch()  # 文字在左，图标右靠边
                
                # 优先级图标放后面 - 按风险等级变色
                if "⚡" in msg:
                    icon = "⚡"
                    color = "#f87171"  # 红色 - 紧急
                    text_color = "#fca5a5"
                elif "🔥" in msg:
                    icon = "🔥"
                    color = "#fb923c"  # 橙色 - 高
                    text_color = "#fdba74"
                elif "💛" in msg:
                    icon = "💛"
                    color = "#facc15"  # 黄色 - 中
                    text_color = "#fde047"
                else:
                    icon = "💚"
                    color = "#4ade80"  # 绿色 - 普通
                    text_color = "#86efac"
                
                # 消息文字也变色
                msg_label.setStyleSheet(f"color: {text_color};")
                
                icon_label = QLabel(icon)
                icon_label.setFont(QFont("Segoe UI Emoji", 10))
                icon_label.setStyleSheet(f"color: {color};")
                msg_row.addWidget(icon_label)
                
                msg_layout.addLayout(msg_row)
            
            content_layout.addWidget(msg_container)
            main_layout.addLayout(content_layout)
            
            # ===== 底部自定义倒计时（可配置）=====
            # 在此添加自定义倒计时任务
            # 示例: 
            # countdown = QLabel("🎯 高考 100天")
            # main_layout.addWidget(countdown)
            
            # 显示
            self.show()
            self.activateWindow()
            
            # 淡入动画 - 缓慢
            self.setWindowOpacity(0)
            for i in range(0, 101, 5):  # 更平滑的步进
                self.setWindowOpacity(i / 100)
                QApplication.processEvents()
                QTimer.singleShot(30, lambda: None)  # 慢一点
            
            # 自动关闭
            QTimer.singleShot(self.duration, self.animate_close)
            
            print("显示完成")
        
        def animate_close(self):
            """缓慢淡出动画"""
            self._fade_out_step = 100
            self._fade_out_timer = QTimer(self)
            self._fade_out_timer.timeout.connect(self._do_fade_out)
            self._fade_out_timer.start(50)  # 更慢
        
        def _do_fade_out(self):
            self._fade_out_step -= 2
            if self._fade_out_step <= 0:
                self._fade_out_timer.stop()
                self.close()
            else:
                self.setWindowOpacity(self._fade_out_step / 100)
        
        def mousePressEvent(self, event):
            # 检查点击位置 - 标题栏区域可拖拽，内容区域关闭
            if hasattr(self, '_title_height') and event.position().y() < self._title_height:
                # 标题栏区域，开始拖拽
                self._drag_start = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
                self._dragging = True
            else:
                # 内容区域，关闭弹窗
                self.animate_close()
        
        def mouseMoveEvent(self, event):
            if hasattr(self, '_dragging') and self._dragging:
                self.move(event.globalPosition().toPoint() - self._drag_start)
        
        def mouseReleaseEvent(self, event):
            self._dragging = False
    
    # 运行
    app = QApplication(sys.argv)
    
    # 检查参数
    start_minimized = "--minimized" in sys.argv
    
    # 设置开机自启
    set_auto_start(True)
    
    # 获取提醒 schedule
    messages = [
        "⚡ 锅炉钢架签订 - 2026-03-16 (明天!)",
        "🔥 烟风煤管道投标 - 2026-04-08",
        "💚 锅炉钢架开工 - 2026-03-25"
    ]
    
    # 获取节日信息
    holidays = get_upcoming_holidays(30)
    
    # 添加节日提醒
    if holidays:
        for h in holidays[:2]:  # 最多显示2个节日
            messages.append(f"🎊 {h}")
    
    # 获取提醒 schedule
    schedule = get_reminder_schedule(messages)
    print(f"提醒排程: {len(schedule)} 个")
    for t, m in schedule[:3]:
        print(f"  {t.strftime('%m-%d %H:%M')} - {m[:20]}...")
    
    # 显示弹窗
    window = GlassPopup("下面要注意的事情哦~", messages, "airmi.gif")
    
    if start_minimized:
        # 延迟显示，模拟后台启动
        QTimer.singleShot(3000, lambda: None)  # 等待3秒
    
    sys.exit(app.exec())

except Exception as e:
    print(f"错误: {e}")
    import traceback
    traceback.print_exc()
    input("...")
