import tkinter as tk
from tkinter import ttk, messagebox
from py2neo import Graph
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from PIL import Image, ImageTk, ImageOps
import io
import threading

# 设置matplotlib中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

class ModernWordCloudApp:
    def __init__(self):
        # 示例疾病列表 - 在初始化时就定义
        self.sample_diseases = ["脂肪肝", "乙肝", "肝硬化", "肝癌", "酒精肝", "药物性肝损伤"]

        # 创建主窗口
        self.root = tk.Tk()
        self.root.title("🏥 医疗知识图谱词云可视化")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f2f5')
        self.root.minsize(900, 600)

        # 连接到Neo4j数据库
        try:
            self.graph = Graph("bolt://127.0.0.1:7687", auth=("neo4j", "200511@fym.com"))
            self.connection_status = True
        except Exception as e:
            messagebox.showerror("数据库连接错误", f"无法连接到Neo4j数据库：{str(e)}")
            self.connection_status = False

        # 创建样式
        self.setup_styles()
        # 创建界面
        self.create_widgets()

    def setup_styles(self):
        """设置样式"""
        self.style = ttk.Style()
        self.style.configure('Title.TLabel',
                             font=('微软雅黑', 16, 'bold'),
                             background='#f0f2f5',
                             foreground='#2c3e50')

        self.style.configure('Card.TFrame',
                             background='white',
                             relief='raised',
                             borderwidth=1)

        self.style.configure('Primary.TButton',
                             font=('微软雅黑', 12, 'bold'),
                             background='#3498db',
                             foreground='white')

        self.style.configure('Secondary.TButton',
                             font=('微软雅黑', 10),
                             background='#95a5a6',
                             foreground='white')

    def create_widgets(self):
        """创建界面组件"""
        # 标题区域
        title_frame = tk.Frame(self.root, bg='#f0f2f5')
        title_frame.pack(fill='x', padx=20, pady=20)

        title_label = tk.Label(title_frame,
                               text="🏥 医疗知识图谱词云可视化系统",
                               font=('微软雅黑', 20, 'bold'),
                               bg='#f0f2f5',
                               fg='#2c3e50')
        title_label.pack()

        subtitle_label = tk.Label(title_frame,
                                  text="基于Neo4j知识图谱的疾病关联分析",
                                  font=('微软雅黑', 12),
                                  bg='#f0f2f5',
                                  fg='#7f8c8d')
        subtitle_label.pack(pady=(5, 0))

        # 主内容区域
        main_frame = tk.Frame(self.root, bg='#f0f2f5')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # 左侧控制面板
        self.create_control_panel(main_frame)

        # 右侧显示区域
        self.create_display_panel(main_frame)

        # 状态栏
        self.create_status_bar()

    def create_control_panel(self, parent):
        """创建左侧控制面板"""
        control_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        control_frame.pack(side='left', fill='y', padx=(0, 10))
        control_frame.pack_propagate(False)
        control_frame.configure(width=300)

        # 输入区域
        input_frame = tk.Frame(control_frame, bg='white')
        input_frame.pack(fill='x', padx=20, pady=20)

        tk.Label(input_frame,
                 text="🔍 输入疾病名称",
                 font=('微软雅黑', 12, 'bold'),
                 bg='white',
                 fg='#2c3e50').pack(anchor='w')

        # 输入框
        self.entry_var = tk.StringVar()
        self.entry = tk.Entry(input_frame,
                              textvariable=self.entry_var,
                              font=('微软雅黑', 12),
                              relief='solid',
                              bd=1,
                              width=25)
        self.entry.pack(fill='x', pady=(10, 5))
        self.entry.bind('<Return>', lambda e: self.generate_wordcloud())
        self.entry.focus()

        # 生成按钮
        self.generate_btn = tk.Button(input_frame,
                                      text="🚀 生成词云",
                                      font=('微软雅黑', 12, 'bold'),
                                      bg='#3498db',
                                      fg='white',
                                      relief='flat',
                                      bd=0,
                                      cursor='hand2',
                                      command=self.generate_wordcloud)
        self.generate_btn.pack(fill='x', pady=5)

        # 示例疾病区域
        sample_frame = tk.Frame(control_frame, bg='white')
        sample_frame.pack(fill='x', padx=20, pady=10)

        tk.Label(sample_frame,
                 text="💡 试试这些疾病：",
                 font=('微软雅黑', 11, 'bold'),
                 bg='white',
                 fg='#7f8c8d').pack(anchor='w')

        # 示例疾病按钮
        sample_buttons_frame = tk.Frame(sample_frame, bg='white')
        sample_buttons_frame.pack(fill='x', pady=(10, 0))

        for disease in self.sample_diseases:
            btn = tk.Button(sample_buttons_frame,
                            text=disease,
                            font=('微软雅黑', 10),
                            bg='#ecf0f1',
                            fg='#2c3e50',
                            relief='flat',
                            cursor='hand2',
                            command=lambda d=disease: self.quick_select(d))
            btn.pack(fill='x', pady=2)

        # 统计信息区域
        stats_frame = tk.Frame(control_frame, bg='white')
        stats_frame.pack(fill='x', padx=20, pady=20)

        tk.Label(stats_frame,
                 text="📊 统计信息",
                 font=('微软雅黑', 11, 'bold'),
                 bg='white',
                 fg='#2c3e50').pack(anchor='w')

        self.stats_label = tk.Label(stats_frame,
                                    text="请输入疾病名称查看统计",
                                    font=('微软雅黑', 10),
                                    bg='white',
                                    fg='#7f8c8d',
                                    justify='left')
        self.stats_label.pack(fill='x', pady=(10, 0))

    def create_display_panel(self, parent):
        """创建右侧显示面板"""
        display_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        display_frame.pack(side='right', fill='both', expand=True)

        # 词云显示区域
        self.image_frame = tk.Frame(display_frame, bg='#f8f9fa')
        self.image_frame.pack(fill='both', expand=True, padx=10, pady=10)

        # 初始提示
        self.placeholder_label = tk.Label(self.image_frame,
                                          text="👆 请输入疾病名称并点击生成按钮\n查看相关的症状、药品和科室词云",
                                          font=('微软雅黑', 14),
                                          bg='#f8f9fa',
                                          fg='#bdc3c7',
                                          justify='center')
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor='center')

        # 词云图片标签
        self.label_image = tk.Label(self.image_frame, bg='#f8f9fa')

        # 加载动画
        self.loading_label = tk.Label(self.image_frame,
                                      text="⏳ 正在生成词云...",
                                      font=('微软雅黑', 12),
                                      bg='#f8f9fa',
                                      fg='#3498db')

    def create_status_bar(self):
        """创建状态栏"""
        status_frame = tk.Frame(self.root, bg='#34495e', height=25)
        status_frame.pack(fill='x', side='bottom')
        status_frame.pack_propagate(False)

        if self.connection_status:
            status_text = "✅ 已连接到知识图谱数据库"
            status_color = '#2ecc71'
        else:
            status_text = "❌ 数据库连接失败"
            status_color = '#e74c3c'

        status_label = tk.Label(status_frame,
                                text=status_text,
                                font=('微软雅黑', 9),
                                bg='#34495e',
                                fg=status_color)
        status_label.pack(side='left', padx=10)

        # 版本信息
        version_label = tk.Label(status_frame,
                                 text="医疗知识图谱系统 v1.0",
                                 font=('微软雅黑', 9),
                                 bg='#34495e',
                                 fg='#bdc3c7')
        version_label.pack(side='right', padx=10)

    def quick_select(self, disease):
        """快速选择疾病"""
        self.entry_var.set(disease)
        self.generate_wordcloud()

    def get_related_terms(self, keyword):
        """查询与关键词相关的所有节点"""
        if not self.connection_status:
            messagebox.showerror("连接错误", "数据库连接不可用")
            return ""

        query = """
        MATCH (disease:Disease {name: $keyword})
        OPTIONAL MATCH (disease)-[:has_symptom]->(symptom:Symptom)
        OPTIONAL MATCH (disease)-[:common_drug]->(drug:Drug)
        OPTIONAL MATCH (disease)-[:belongs_to]->(department:Department)
        RETURN COLLECT(DISTINCT symptom.name) AS symptoms,
               COLLECT(DISTINCT drug.name) AS drugs,
               COLLECT(DISTINCT department.name) AS departments
        """

        try:
            result = self.graph.run(query, keyword=keyword).data()
            if not result:
                return ""

            record = result[0]
            symptoms = record['symptoms'] or []
            drugs = record['drugs'] or []
            departments = record['departments'] or []

            # 更新统计信息
            stats_text = f"• 症状数量: {len(symptoms)}\n• 药品数量: {len(drugs)}\n• 相关科室: {len(departments)}"
            self.stats_label.config(text=stats_text)

            # 合并所有相关词汇，重复词汇增加权重
            related_terms = []
            for symptom in symptoms:
                related_terms.extend([symptom] * 3)  # 症状权重较高
            for drug in drugs:
                related_terms.extend([drug] * 2)     # 药品权重中等
            for department in departments:
                related_terms.append(department)     # 科室权重较低

            return ' '.join(related_terms)

        except Exception as e:
            messagebox.showerror("查询错误", f"查询数据时出现错误：{str(e)}")
            return ""

    def generate_wordcloud(self):
        """生成词云"""
        keyword = self.entry_var.get().strip()
        if not keyword:
            messagebox.showwarning("输入提示", "请输入疾病名称！")
            return

        # 显示加载中
        self.show_loading()

        # 在新线程中生成词云
        threading.Thread(target=self._generate_wordcloud_thread, args=(keyword,), daemon=True).start()

    def _generate_wordcloud_thread(self, keyword):
        """在新线程中生成词云"""
        try:
            related_terms = self.get_related_terms(keyword)

            if not related_terms:
                self.root.after(0, self.show_no_data, keyword)
                return

            # 生成词云
            wordcloud = WordCloud(
                width=800,
                height=500,
                background_color='white',
                max_words=150,
                colormap='viridis',
                font_path='C:/Windows/Fonts/simhei.ttf',
                relative_scaling=0.5,
                random_state=42
            ).generate(related_terms)

            # 转换为图片
            image = wordcloud.to_image()

            # 在主线程中更新界面
            self.root.after(0, self.update_image, image, keyword)

        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("生成错误", f"生成词云时出现错误：{str(e)}"))

    def show_loading(self):
        """显示加载状态"""
        self.placeholder_label.place_forget()
        self.label_image.place_forget()
        self.loading_label.place(relx=0.5, rely=0.5, anchor='center')
        self.generate_btn.config(state='disabled', text="⏳ 生成中...")

    def show_no_data(self, keyword):
        """显示无数据状态"""
        self.loading_label.place_forget()
        self.placeholder_label.config(text=f"❌ 没有找到与 '{keyword}' 相关的数据\n请尝试其他疾病名称")
        self.placeholder_label.place(relx=0.5, rely=0.5, anchor='center')
        self.generate_btn.config(state='normal', text="🚀 生成词云")
        self.stats_label.config(text="无相关数据")

    def update_image(self, image, keyword):
        """更新词云图片"""
        self.loading_label.place_forget()
        self.placeholder_label.place_forget()

        # 调整图片大小
        image = image.resize((750, 450), Image.Resampling.LANCZOS)

        # 转换为PhotoImage
        self.photo_image = ImageTk.PhotoImage(image)

        # 显示图片
        self.label_image.config(image=self.photo_image)
        self.label_image.place(relx=0.5, rely=0.5, anchor='center')

        self.generate_btn.config(state='normal', text="🚀 生成词云")

    def run(self):
        """运行应用"""
        self.root.mainloop()

if __name__ == "__main__":
    app = ModernWordCloudApp()
    app.run()
