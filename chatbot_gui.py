#!/usr/bin/env python3
# coding: utf-8
# File: chatbot_gui_modern.py
# Author: GPT-5 (based on lhy project)
# Date: 2025-10-28

import threading
import customtkinter as ctk
from chatbot_graph import ChatBotGraph

# 设置主题
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class ModernChatBotGUI:
    def __init__(self):
        # 初始化主窗口
        self.root = ctk.CTk()
        self.root.title("🏥 小勇医药智能助理")
        self.root.geometry("1000x700")
        self.root.minsize(900, 600)

        # 初始化聊天机器人
        self.chatbot = ChatBotGraph()

        # 示例问题 - 在初始化时就定义
        self.sample_questions = [
            "脂肪肝有什么症状？",
            "乙肝会传染吗？",
            "肝硬化吃什么药？",
            "乏力可能是什么病？",
            "水飞蓟宾治什么病？",
            "怎么预防脂肪肝？"
        ]

        # 创建界面组件
        self.create_sidebar()
        self.create_chat_area()

        self.entry.focus_set()  # 光标自动聚焦输入框

    def create_sidebar(self):
        """创建左侧边栏"""
        self.sidebar = ctk.CTkFrame(self.root, width=250, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        # 标题
        title_label = ctk.CTkLabel(
            self.sidebar,
            text="🏥 肝病智能问答",
            font=("微软雅黑", 20, "bold"),
            text_color="#2E86AB"
        )
        title_label.pack(pady=(30, 20))

        # 功能按钮
        buttons_info = [
            ("💬 开始新对话", self.new_chat),
            ("📚 常见问题", self.show_sample_questions),
            ("ℹ️ 使用说明", self.show_help),
            ("⚙️ 系统设置", self.show_settings)
        ]

        for text, command in buttons_info:
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                font=("微软雅黑", 14),
                fg_color="transparent",
                hover_color="#2E86AB",
                anchor="w",
                command=command
            )
            btn.pack(fill="x", padx=20, pady=5)

        # 底部信息
        info_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        info_frame.pack(side="bottom", fill="x", padx=20, pady=20)

        ctk.CTkLabel(
            info_frame,
            text="💡 温馨提示：\n本系统答案仅供参考，\n不能替代专业诊疗建议",
            font=("微软雅黑", 12),
            text_color="#A0A0A0",
            justify="left"
        ).pack()

    def create_chat_area(self):
        """创建主聊天区域"""
        # 主容器
        main_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)

        # 聊天显示区域
        chat_container = ctk.CTkFrame(main_frame, fg_color="#1E1E1E")
        chat_container.pack(fill="both", expand=True, pady=(0, 15))

        self.chat_frame = ctk.CTkTextbox(
            chat_container,
            font=("微软雅黑", 14),
            wrap="word",
            fg_color="#1E1E1E",
            text_color="white"
        )
        self.chat_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # 初始欢迎消息
        welcome_msg = """小勇: 您好！我是小勇医药智能助理 🤖

我专注于肝病领域的知识问答，可以为您提供以下帮助：
• 疾病症状查询
• 药品信息咨询  
• 饮食建议指导
• 检查项目说明
• 预防措施建议

请随时向我提问，我会尽力为您提供准确的医学信息！

💡 温馨提示：本系统答案基于医学知识图谱生成，仅供参考，不能替代专业医师诊疗建议。"""

        self.chat_frame.insert("end", welcome_msg)
        self.chat_frame.configure(state="disabled")

        # 输入区域
        input_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        input_frame.pack(fill="x", pady=10)

        self.entry_var = ctk.StringVar()
        self.entry = ctk.CTkEntry(
            input_frame,
            textvariable=self.entry_var,
            font=("微软雅黑", 14),
            placeholder_text="请输入您的问题...",
            height=40
        )
        self.entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry.bind("<Return>", self.send_message)

        # 发送按钮
        self.send_button = ctk.CTkButton(
            input_frame,
            text="发送",
            command=self.send_message,
            width=80,
            height=40,
            font=("微软雅黑", 14, "bold"),
            fg_color="#2E86AB",
            hover_color="#1B5E7B"
        )
        self.send_button.pack(side="right")

        # 示例问题快捷按钮
        self.create_quick_buttons(main_frame)

    def create_quick_buttons(self, parent):
        """创建示例问题快捷按钮"""
        quick_frame = ctk.CTkFrame(parent, fg_color="transparent")
        quick_frame.pack(fill="x", pady=(10, 0))

        ctk.CTkLabel(
            quick_frame,
            text="💡 试试这些问题：",
            font=("微软雅黑", 12, "bold"),
            text_color="#A0A0A0"
        ).pack(anchor="w")

        buttons_frame = ctk.CTkFrame(quick_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", pady=5)

        # 创建两行按钮布局
        row1_frame = ctk.CTkFrame(buttons_frame, fg_color="transparent")
        row1_frame.pack(fill="x", pady=2)
        row2_frame = ctk.CTkFrame(buttons_frame, fg_color="transparent")
        row2_frame.pack(fill="x", pady=2)

        # 第一行按钮
        for i, question in enumerate(self.sample_questions[:3]):
            btn = ctk.CTkButton(
                row1_frame,
                text=question,
                font=("微软雅黑", 11),
                fg_color="transparent",
                hover_color="#2E86AB",
                border_width=1,
                border_color="#2E86AB",
                command=lambda q=question: self.quick_question(q),
                height=30
            )
            btn.pack(side="left", padx=(0, 10), pady=2)

        # 第二行按钮
        for i, question in enumerate(self.sample_questions[3:]):
            btn = ctk.CTkButton(
                row2_frame,
                text=question,
                font=("微软雅黑", 11),
                fg_color="transparent",
                hover_color="#2E86AB",
                border_width=1,
                border_color="#2E86AB",
                command=lambda q=question: self.quick_question(q),
                height=30
            )
            btn.pack(side="left", padx=(0, 10), pady=2)

    def display_message(self, sender, message, is_user=True):
        """显示消息 - 简化版，不使用tag_config"""
        self.chat_frame.configure(state="normal")

        # 添加发送者标识 - 使用简单的颜色区分
        if is_user:
            # 用户消息使用蓝色前缀
            prefix = "👤 您: "
            self.chat_frame.insert("end", f"\n\n{prefix}{message}\n")
        else:
            # 助手消息使用绿色前缀
            prefix = "🤖 小勇: "
            self.chat_frame.insert("end", f"\n\n{prefix}{message}\n")

        self.chat_frame.configure(state="disabled")
        self.chat_frame.see("end")

    def send_message(self, event=None):
        """发送消息"""
        user_input = self.entry_var.get().strip()
        if not user_input:
            return

        # 显示用户消息
        self.display_message("您", user_input, is_user=True)
        self.entry_var.set("")
        self.send_button.configure(state="disabled")

        # 显示思考中...
        self.chat_frame.configure(state="normal")
        self.chat_frame.insert("end", "\n🤖 小勇: 正在思考...\n\n")
        self.chat_frame.configure(state="disabled")
        self.chat_frame.see("end")

        # 在子线程中获取回复
        threading.Thread(target=self.get_reply, args=(user_input,), daemon=True).start()

    def get_reply(self, user_input):
        """获取回复"""
        try:
            reply = self.chatbot.chat_main(user_input)

            # 在主线程中更新界面
            self.root.after(0, self.update_chat_display, reply, user_input)
        except Exception as e:
            error_msg = f"抱歉，处理您的请求时出现了错误：{str(e)}"
            self.root.after(0, self.update_chat_display, error_msg, user_input)

    def update_chat_display(self, reply, user_input):
        """更新聊天显示"""
        self.chat_frame.configure(state="normal")

        # 删除"思考中..."文本（最后两行）
        end_index = self.chat_frame.index("end")
        line_count = int(end_index.split('.')[0])
        if line_count >= 2:
            delete_start = f"{line_count - 1}.0"
            self.chat_frame.delete(delete_start, "end")

        # 显示最终回复
        self.chat_frame.insert("end", f"🤖 小勇: {reply}\n")
        self.chat_frame.configure(state="disabled")
        self.chat_frame.see("end")

        self.send_button.configure(state="normal")

    def quick_question(self, question):
        """快速提问"""
        self.entry_var.set(question)
        self.send_message()

    def new_chat(self):
        """开始新对话"""
        self.chat_frame.configure(state="normal")
        self.chat_frame.delete(1.0, "end")

        welcome_msg = """小勇: 您好！我是小勇医药智能助理 🤖

我们已经开始了新的对话。请问您有什么关于肝病的问题需要咨询吗？"""

        self.chat_frame.insert("end", welcome_msg)
        self.chat_frame.configure(state="disabled")

    def show_sample_questions(self):
        """显示常见问题"""
        questions_text = "\n".join([f"• {q}" for q in self.sample_questions])
        self.display_message("系统", f"以下是一些常见问题示例：\n\n{questions_text}", False)

    def show_help(self):
        """显示使用说明"""
        help_text = """📖 使用说明：

1. 💬 提问方式
   • 直接输入您的问题
   • 点击下方的示例问题快速提问
   • 支持的症状、药品、病因等多种问题类型

2. 🏥 支持的问题类型
   • 疾病症状查询（如：脂肪肝有什么症状？）
   • 药品信息咨询（如：水飞蓟宾治什么病？）
   • 饮食建议指导（如：脂肪肝不能吃什么？）
   • 检查项目说明（如：怎么检查乙肝？）

3. ⚠️ 注意事项
   • 本系统答案仅供参考
   • 不能替代专业医师诊疗
   • 如有严重症状请及时就医"""

        self.display_message("系统", help_text, False)

    def show_settings(self):
        """显示系统设置"""
        self.display_message("系统", "系统设置功能开发中...", False)

    def run(self):
        """运行应用"""
        self.root.mainloop()


if __name__ == "__main__":
    # 设置DPI感知，改善高分辨率显示效果
    try:
        from ctypes import windll

        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass

    app = ModernChatBotGUI()
    app.run()