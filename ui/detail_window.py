import threading

import matplotlib
matplotlib.use("TkAgg")
matplotlib.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "sans-serif"]
matplotlib.rcParams["axes.unicode_minus"] = False
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import customtkinter as ctk

from api_client import BalanceResult
from usage_tracker import get_daily_usage, get_today_usage


class DetailWindow(ctk.CTkToplevel):
    def __init__(self, tray_app, balance_result: BalanceResult | None):
        super().__init__()
        self.tray_app = tray_app
        self.title("DeepSeek Monitor - 详情")
        self.geometry("520x620")
        self.resizable(False, False)

        self._build_ui(balance_result)
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self.after(100, self._ensure_visible)

    def _ensure_visible(self) -> None:
        try:
            self.deiconify()
            self.lift()
            self.focus_force()
            self.attributes("-topmost", True)
            self.after(200, lambda: self.attributes("-topmost", False))
        except Exception:
            pass

    def _build_ui(self, balance_result: BalanceResult | None) -> None:
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=20, pady=15)

        title = ctk.CTkLabel(main, text="DeepSeek API 余额", font=ctk.CTkFont(size=22, weight="bold"))
        title.pack(pady=(0, 15))

        if balance_result and balance_result.balance_infos:
            for info in balance_result.balance_infos:
                self._add_balance_card(main, info)
        else:
            no_data = ctk.CTkLabel(main, text="暂无余额数据\n请先设置 API Key 并刷新", font=ctk.CTkFont(size=14))
            no_data.pack(pady=30)

        sep = ctk.CTkFrame(main, height=2, fg_color="#333333")
        sep.pack(fill="x", pady=10)

        today_label = ctk.CTkLabel(main, text="今日用量", font=ctk.CTkFont(size=18, weight="bold"))
        today_label.pack(pady=(5, 5))

        today = get_today_usage()
        if today:
            today_frame = ctk.CTkFrame(main, fg_color="#1E1E2E", corner_radius=10)
            today_frame.pack(fill="x", pady=5)

            cost_text = f"花费: ¥{today.cost:.4f}"
            token_text = f"预估 Token: {today.estimated_tokens:,.0f}"
            change_text = f"余额变化: ¥{today.balance_start:.2f} → ¥{today.balance_end:.2f}"

            ctk.CTkLabel(today_frame, text=cost_text, font=ctk.CTkFont(size=14)).pack(anchor="w", padx=15, pady=(10, 2))
            ctk.CTkLabel(today_frame, text=token_text, font=ctk.CTkFont(size=14)).pack(anchor="w", padx=15, pady=2)
            ctk.CTkLabel(today_frame, text=change_text, font=ctk.CTkFont(size=13), text_color="#888888").pack(anchor="w", padx=15, pady=(2, 10))
        else:
            ctk.CTkLabel(main, text="今日暂无用量数据", font=ctk.CTkFont(size=13), text_color="#888888").pack(pady=5)

        sep2 = ctk.CTkFrame(main, height=2, fg_color="#333333")
        sep2.pack(fill="x", pady=10)

        chart_label = ctk.CTkLabel(main, text="近 7 日余额趋势", font=ctk.CTkFont(size=18, weight="bold"))
        chart_label.pack(pady=(5, 5))

        try:
            self._add_chart(main)
        except Exception as e:
            print(f"图表创建失败: {e}")
            import traceback
            traceback.print_exc()
            ctk.CTkLabel(main, text="图表加载失败", font=ctk.CTkFont(size=13), text_color="#FF9800").pack(pady=5)

        btn = ctk.CTkButton(main, text="刷新", command=self._refresh, width=120)
        btn.pack(pady=10)

    def _add_balance_card(self, parent, info) -> None:
        card = ctk.CTkFrame(parent, fg_color="#1E1E2E", corner_radius=10)
        card.pack(fill="x", pady=5)

        symbol = "¥" if info.currency == "CNY" else "$"

        total_label = ctk.CTkLabel(
            card,
            text=f"{symbol}{info.total_balance:.2f}",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color="#4CAF50",
        )
        total_label.pack(pady=(12, 4))

        detail_frame = ctk.CTkFrame(card, fg_color="transparent")
        detail_frame.pack(fill="x", padx=15, pady=(0, 12))

        ctk.CTkLabel(
            detail_frame,
            text=f"赠金: {symbol}{info.granted_balance:.2f}",
            font=ctk.CTkFont(size=13),
            text_color="#AAAAAA",
        ).pack(side="left", expand=True)

        ctk.CTkLabel(
            detail_frame,
            text=f"充值: {symbol}{info.topped_up_balance:.2f}",
            font=ctk.CTkFont(size=13),
            text_color="#AAAAAA",
        ).pack(side="right", expand=True)

    def _add_chart(self, parent) -> None:
        usages = get_daily_usage(days=7)

        import tkinter as tk
        chart_frame = tk.Frame(parent, bg="#2B2B2B", height=200)
        chart_frame.pack(fill="x", padx=5, pady=5)
        chart_frame.pack_propagate(False)

        fig = Figure(figsize=(4.6, 2.0), dpi=100, facecolor="#2B2B2B")
        ax = fig.add_subplot(111)
        ax.set_facecolor("#2B2B2B")

        if usages:
            dates = [u.date[5:] for u in usages]
            costs = [u.cost for u in usages]
            bars = ax.bar(dates, costs, color="#4CAF50", alpha=0.8, width=0.6)
            for bar, cost in zip(bars, costs):
                if cost > 0:
                    ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(),
                            f"¥{cost:.2f}", ha="center", va="bottom", fontsize=7, color="#CCCCCC")
            ax.set_ylabel("花费 (¥)", fontsize=8, color="#AAAAAA")
        else:
            ax.text(0.5, 0.5, "暂无数据", ha="center", va="center",
                    transform=ax.transAxes, color="#888888", fontsize=12)

        ax.tick_params(colors="#AAAAAA", labelsize=7)
        ax.spines["bottom"].set_color("#555555")
        ax.spines["left"].set_color("#555555")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.tight_layout(pad=1.0)

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def _refresh(self) -> None:
        threading.Thread(target=self.tray_app.refresh_balance, daemon=True).start()
        self.after(2000, self._reload)

    def _reload(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()
        self._build_ui(self.tray_app._balance_result)

    def _on_close(self) -> None:
        self.tray_app._detail_window = None
        self.destroy()

    def focus(self) -> None:
        self._ensure_visible()
