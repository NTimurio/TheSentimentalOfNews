import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from typing import List
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

from src.news_api import NewsAPI, Article
from src.sentiment_analysis import SentimentAnalyzer, SentimentResult
from src.recommendation import RecommendationEngine


class TextWithCopy(tk.Text):
    def __init__(self, master, **kw):
        super().__init__(master, **kw)
        self.bind("<Control-c>", self.copy_text)
        self.bind("<Button-3>", self.popup_menu)

    def copy_text(self, event=None):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.selection_get())
            return "break"
        except tk.TclError:
            pass

    def popup_menu(self, event):
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Копировать", command=self.copy_text)
        menu.tk.call("tk_popup", menu, event.x_root, event.y_root)


class NewsSentimentApp:
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Анализ новостей для инвестиционных рекомендаций")
        self.root.geometry("1400x800")
        
        self.dark_theme = True
        
        self.setup_dark_theme()
        
        self.api = NewsAPI("231a3eca9c5f4ec79b39ced92a2f66bd")
        self.analyzer = SentimentAnalyzer()
        self.recommendation_engine = RecommendationEngine()
        
        self.articles: List[Article] = []
        self.sentiments: List[SentimentResult] = []
        self.analysis_result = None
        
        self.setup_ui()
    
    def setup_dark_theme(self):
        self.root.configure(bg='#2d2d2d')
        
        self.colors = {
            'bg': '#2d2d2d',
            'fg': '#ffffff',
            'frame_bg': '#3e3e3e',
            'button_bg': '#505050',
            'button_fg': '#ffffff',
            'entry_bg': '#505050',
            'entry_fg': '#ffffff',
            'label_fg': '#ffffff',
            'text_bg': '#1e1e1e',
            'text_fg': '#ffffff',
            'highlight': '#4a90d9'
        }
    
    def setup_light_theme(self):
        self.root.configure(bg='#f0f0f0')
        
        self.colors = {
            'bg': '#f0f0f0',
            'fg': '#000000',
            'frame_bg': '#ffffff',
            'button_bg': '#e0e0e0',
            'button_fg': '#000000',
            'entry_bg': '#ffffff',
            'entry_fg': '#000000',
            'label_fg': '#000000',
            'text_bg': '#ffffff',
            'text_fg': '#000000',
            'highlight': '#007acc'
        }
    
    def toggle_theme(self):
        if self.dark_theme:
            self.setup_light_theme()
        else:
            self.setup_dark_theme()
        
        self.dark_theme = not self.dark_theme
        
        self.update_ui_colors()
        
        self.apply_matplotlib_theme()
        self.canvas.draw()
    
    def update_ui_colors(self):
        self.root.configure(bg=self.colors['bg'])
        
        for child in self.root.winfo_children():
            self.update_widget_colors(child)
    
    def update_widget_colors(self, widget):
        try:
            if isinstance(widget, tk.Frame):
                widget.configure(bg=self.colors['bg'])
            elif isinstance(widget, tk.Label):
                widget.configure(bg=self.colors['bg'], fg=self.colors['label_fg'])
            elif isinstance(widget, tk.Button):
                widget.configure(bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                               activebackground=self.colors['highlight'], activeforeground=self.colors['fg'])
            elif isinstance(widget, tk.Entry):
                widget.configure(bg=self.colors['entry_bg'], fg=self.colors['entry_fg'],
                               insertbackground=self.colors['entry_fg'])
            elif isinstance(widget, TextWithCopy):
                widget.configure(bg=self.colors['text_bg'], fg=self.colors['text_fg'],
                               insertbackground=self.colors['text_fg'], selectbackground=self.colors['highlight'])
            elif isinstance(widget, tk.LabelFrame):
                widget.configure(bg=self.colors['frame_bg'], fg=self.colors['label_fg'])
            elif isinstance(widget, tk.Scrollbar):
                widget.configure(bg=self.colors['button_bg'], troughcolor=self.colors['entry_bg'])
        except tk.TclError:
            pass
        
        for child in widget.winfo_children():
            self.update_widget_colors(child)
    
    def setup_ui(self):
        main_frame = tk.Frame(self.root, bg=self.colors['bg'], padx=10, pady=10)
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        control_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        control_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        control_frame.columnconfigure(7, weight=1)
        
        tk.Label(control_frame, text="Компания:", bg=self.colors['bg'], fg=self.colors['label_fg']).grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        self.company_entry = tk.Entry(control_frame, width=20, bg=self.colors['entry_bg'], fg=self.colors['entry_fg'], insertbackground=self.colors['entry_fg'])
        self.company_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.company_entry.insert(0, "Яндекс")
        
        tk.Label(control_frame, text="Дней:", bg=self.colors['bg'], fg=self.colors['label_fg']).grid(row=0, column=2, sticky=tk.W, padx=(0, 5))
        self.days_entry = tk.Entry(control_frame, width=10, bg=self.colors['entry_bg'], fg=self.colors['entry_fg'], insertbackground=self.colors['entry_fg'])
        self.days_entry.grid(row=0, column=3, sticky=tk.W, padx=(0, 5))
        self.days_entry.insert(0, "7")
        
        self.search_button = tk.Button(control_frame, text="Анализировать", command=self.on_search, 
                                      bg=self.colors['button_bg'], fg=self.colors['button_fg'], 
                                      activebackground=self.colors['highlight'], activeforeground=self.colors['fg'])
        self.search_button.grid(row=0, column=4, padx=(0, 5))
        
        self.clear_button = tk.Button(control_frame, text="Очистить", command=self.clear_results, 
                                     bg=self.colors['button_bg'], fg=self.colors['button_fg'], 
                                     activebackground=self.colors['highlight'], activeforeground=self.colors['fg'])
        self.clear_button.grid(row=0, column=5, padx=(0, 5))
        
        self.theme_button = tk.Button(control_frame, text="Светлая/Темная", command=self.toggle_theme,
                                     bg=self.colors['button_bg'], fg=self.colors['button_fg'],
                                     activebackground=self.colors['highlight'], activeforeground=self.colors['fg'])
        self.theme_button.grid(row=0, column=6, padx=(0, 5))
        
        content_frame = tk.Frame(main_frame, bg=self.colors['bg'])
        content_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        content_frame.columnconfigure(0, weight=2)
        content_frame.columnconfigure(1, weight=1)
        content_frame.rowconfigure(0, weight=1)
        
        left_frame = tk.Frame(content_frame, bg=self.colors['bg'])
        left_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        left_frame.columnconfigure(0, weight=1)
        left_frame.rowconfigure(2, weight=1)
        
        recommendation_label_frame = tk.LabelFrame(left_frame, text="Инвестиционная рекомендация", 
                                                  bg=self.colors['frame_bg'], fg=self.colors['label_fg'], 
                                                  padx=10, pady=10, bd=0)
        recommendation_label_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        recommendation_label_frame.columnconfigure(0, weight=1)
        
        self.recommendation_label = tk.Label(
            recommendation_label_frame, 
            text="Ожидание анализа...", 
            font=("Arial", 16, "bold"),
            bg=self.colors['frame_bg'],
            fg="gray"
        )
        self.recommendation_label.grid(row=0, column=0)
        
        news_label_frame = tk.LabelFrame(left_frame, text="Новости", 
                                         bg=self.colors['frame_bg'], fg=self.colors['label_fg'], 
                                         padx=5, pady=5, bd=0)
        news_label_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        news_label_frame.columnconfigure(0, weight=1)
        news_label_frame.rowconfigure(0, weight=1)
        
        self.results_text = TextWithCopy(news_label_frame, height=40, wrap=tk.WORD, state=tk.DISABLED,
                                        bg=self.colors['text_bg'], fg=self.colors['text_fg'], 
                                        insertbackground=self.colors['text_fg'], selectbackground=self.colors['highlight'])
        scrollbar = tk.Scrollbar(news_label_frame, orient=tk.VERTICAL, command=self.results_text.yview, 
                                bg=self.colors['button_bg'], troughcolor=self.colors['entry_bg'])
        self.results_text.configure(yscrollcommand=scrollbar.set)
        
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        right_frame = tk.Frame(content_frame, bg=self.colors['bg'])
        right_frame.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(0, weight=1)
        
        chart_frame = tk.LabelFrame(right_frame, text="Распределение тональности новостей", 
                                   bg=self.colors['frame_bg'], fg=self.colors['label_fg'], 
                                   padx=10, pady=10, bd=0)
        chart_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        chart_frame.columnconfigure(0, weight=1)
        chart_frame.rowconfigure(0, weight=1)
        
        self.fig, self.ax = plt.subplots(figsize=(6, 6), facecolor=self.colors['frame_bg'])
        self.ax.set_facecolor(self.colors['frame_bg'])
        self.canvas = FigureCanvasTkAgg(self.fig, master=chart_frame)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.apply_matplotlib_theme()
    
    def apply_matplotlib_theme(self):
        self.ax.tick_params(colors=self.colors['fg'])
        self.ax.spines['bottom'].set_color(self.colors['fg'])
        self.ax.spines['top'].set_color(self.colors['fg'])
        self.ax.spines['right'].set_color(self.colors['fg'])
        self.ax.spines['left'].set_color(self.colors['fg'])
        self.ax.xaxis.label.set_color(self.colors['fg'])
        self.ax.yaxis.label.set_color(self.colors['fg'])
        self.ax.title.set_color(self.colors['fg'])
        
        bg_color = self.colors['frame_bg']
        self.ax.set_facecolor(bg_color)
        self.fig.patch.set_facecolor(bg_color)
    
    def on_search(self):
        company = self.company_entry.get().strip()
        days_str = self.days_entry.get().strip()
        
        if not company:
            messagebox.showerror("Ошибка", "Введите название компании")
            return
        
        try:
            days = int(days_str)
            if days <= 0:
                raise ValueError("Количество дней должно быть положительным числом")
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректное количество дней")
            return
        
        self.search_button.config(state='disabled')
        
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Выполняется анализ...\n")
        self.results_text.config(state=tk.DISABLED)
        
        thread = threading.Thread(target=self.perform_analysis, args=(company, days))
        thread.daemon = True
        thread.start()
    
    def perform_analysis(self, company: str, days: int):
        try:
            query = f'"{company}" AND ("{company}" OR "акции" OR "бизнес" OR "компания")'
            self.articles = self.api.get_news(company, days)
            
            print(f"Найдено {len(self.articles)} новостей")
            
            if not self.articles:
                self.update_ui_no_results()
                return
            
            texts = [f"{article.title} {article.description}".strip() for article in self.articles]
            self.sentiments = self.analyzer.analyze_batch(texts)
            
            print(f"Проанализировано {len(self.sentiments)} новостей")
            
            self.analysis_result = self.recommendation_engine.calculate_recommendation(self.sentiments)
            
            print(f"Результат анализа: {self.analysis_result}")
            
            self.root.after(0, self.display_results)
            
        except Exception as e:
            error_msg = f"Произошла ошибка: {str(e)}"
            print(error_msg)
            self.root.after(0, lambda: messagebox.showerror("Ошибка", error_msg))
            self.root.after(0, lambda: self.search_button.config(state='normal'))
    
    def update_ui_no_results(self):
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(tk.END, "Новости не найдены для заданных параметров.\n")
        self.results_text.config(state=tk.DISABLED)
        
        self.recommendation_label.config(text="НЕТ ДАННЫХ", foreground="gray")
        
        self.ax.clear()
        self.ax.text(0.5, 0.5, 'Нет данных для отображения', 
                     horizontalalignment='center', verticalalignment='center',
                     transform=self.ax.transAxes, fontsize=14)
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.canvas.draw()
        
        self.search_button.config(state='normal')
    
    def display_results(self):
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        
        for i, (article, sentiment) in enumerate(zip(self.articles, self.sentiments)):
            if sentiment.label == 'POSITIVE':
                emoji = "🟢"
            elif sentiment.label == 'NEGATIVE':
                emoji = "🔴"
            else:
                emoji = "🟡"
            
            pub_date = datetime.fromisoformat(article.published_at.replace('Z', '+00:00')).strftime('%d.%m.%Y %H:%M')
            
            result_text = (
                f"{i+1}. {emoji} {sentiment.label} (оценка: {sentiment.score:.2f})\n"
                f"Заголовок: {article.title}\n"
                f"Дата: {pub_date} | Источник: {article.source}\n"
                f"Описание: {article.description}\n"
                f"URL: {article.url}\n\n"
            )
            
            self.results_text.insert(tk.END, result_text)
        
        self.results_text.config(state=tk.DISABLED)
        
        recommendation = self.analysis_result['recommendation']
        color_label = self.analysis_result['label']
        
        color_map = {
            'GREEN': 'green',
            'RED': 'red',
            'YELLOW': 'orange',
            'GRAY': 'gray'
        }
        
        self.recommendation_label.config(
            text=f"{recommendation} (уверенность: {self.analysis_result['confidence']:.2f})",
            foreground=color_map.get(color_label, 'black')
        )
        
        self.show_chart()
        
        self.search_button.config(state='normal')
    
    def show_chart(self):
        print(f"self.analysis_result: {self.analysis_result}")
        
        self.ax.clear()
        
        if not self.analysis_result:
            print("Нет данных для анализа")
            self.ax.text(0.5, 0.5, 'Нет данных для отображения', 
                         horizontalalignment='center', verticalalignment='center',
                         transform=self.ax.transAxes, fontsize=14, color=self.colors['fg'])
            self.ax.set_xlim(0, 1)
            self.ax.set_ylim(0, 1)
            self.ax.set_title('Распределение тональности новостей', color=self.colors['fg'])
            self.apply_matplotlib_theme()
            self.canvas.draw()
            return
        
        summary = self.analysis_result.get('summary', {})
        print(f"summary: {summary}")
        
        if not summary:
            print("Нет данных в summary")
            self.ax.text(0.5, 0.5, 'Нет данных для отображения', 
                         horizontalalignment='center', verticalalignment='center',
                         transform=self.ax.transAxes, fontsize=14, color=self.colors['fg'])
            self.ax.set_xlim(0, 1)
            self.ax.set_ylim(0, 1)
            self.ax.set_title('Распределение тональности новостей', color=self.colors['fg'])
            self.apply_matplotlib_theme()
            self.canvas.draw()
            return
        
        labels = ['Позитивные', 'Негативные', 'Нейтральные']
        sizes = [
            summary.get('positive_count', 0),
            summary.get('negative_count', 0), 
            summary.get('neutral_count', 0)
        ]
        
        total_count = sum(sizes)
        print(f"Размеры: {sizes}, Всего: {total_count}")
        
        if total_count == 0:
            print("Все счетчики равны нулю")
            total_news = summary.get('total_count', 0)
            if total_news > 0:
                print("Все новости нейтральные")
                self.ax.clear()
                wedges, texts, autotexts = self.ax.pie([total_news], 
                           labels=[f'Нейтральные ({total_news})'], 
                           colors=['#FFC107'], 
                           autopct=lambda pct: f'{total_news}', 
                           startangle=90)
                
                for text in texts:
                    text.set_color(self.colors['fg'])
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
            else:
                wedges, texts, autotexts = self.ax.pie([1], labels=['Нет данных'], colors=['#808080'], startangle=90)
                for text in texts:
                    text.set_color(self.colors['fg'])
            self.ax.set_title('Распределение тональности новостей', color=self.colors['fg'])
            self.apply_matplotlib_theme()
            self.canvas.draw()
            return
        
        filtered_labels = []
        filtered_sizes = []
        colors = []
        
        for label, size in zip(labels, sizes):
            if size > 0:
                filtered_labels.append(f'{label} ({size})')
                filtered_sizes.append(size)
                if label == 'Позитивные':
                    colors.append('#4CAF50')
                elif label == 'Негативные':
                    colors.append('#F44336')
                else:
                    colors.append('#FFC107')
        
        print(f"filtered_labels: {filtered_labels}, filtered_sizes: {filtered_sizes}")
        
        if filtered_sizes:
            wedges, texts, autotexts = self.ax.pie(
                filtered_sizes, 
                labels=filtered_labels, 
                autopct='%1.1f%%',
                colors=colors,
                startangle=90
            )
            
            for text in texts:
                text.set_color(self.colors['fg'])
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
        else:
            self.ax.text(0.5, 0.5, 'Нет данных для отображения', 
                         horizontalalignment='center', verticalalignment='center',
                         transform=self.ax.transAxes, fontsize=14, color=self.colors['fg'])
            self.ax.set_xlim(0, 1)
            self.ax.set_ylim(0, 1)
        
        self.ax.set_title('Распределение тональности новостей', color=self.colors['fg'])
        self.apply_matplotlib_theme()
        self.canvas.draw()
    
    def clear_results(self):
        self.results_text.config(state=tk.NORMAL)
        self.results_text.delete(1.0, tk.END)
        self.results_text.config(state=tk.DISABLED)
        
        self.recommendation_label.config(text="Ожидание анализа...", foreground="gray")
        
        self.ax.clear()
        self.ax.text(0.5, 0.5, 'Нет данных для отображения', 
                     horizontalalignment='center', verticalalignment='center',
                     transform=self.ax.transAxes, fontsize=14)
        self.ax.set_xlim(0, 1)
        self.ax.set_ylim(0, 1)
        self.canvas.draw()
        
        self.articles = []
        self.sentiments = []
        self.analysis_result = None


def main():
    root = tk.Tk()
    app = NewsSentimentApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()