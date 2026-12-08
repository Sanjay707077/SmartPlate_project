import tkinter as tk
from tkinter import ttk
from .base_page import BasePage
from .widgets import ThemedLabel
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import datetime

# ✅ Import required DB functions
from ..db import (
    get_all_nutrition_for_today,
    get_nutrition_for_last_7_days,
    get_nutrition_for_last_30_days,
    get_nutrition_for_year_by_month
)


class AnalyticsPage(BasePage):
    PAGE_NAME = "Analytics"

    def __init__(self, master, user):
        self.user = user
        super().__init__(master)

    def build(self):
        """Build the full UI layout for Analytics page."""
        # --- Top Frame (Title + Calorie Label) ---
        top_frame = tk.Frame(self, bg=self.theme.bg())
        top_frame.pack(fill="x", padx=20, pady=(10, 5))

        ThemedLabel(
            top_frame,
            text="Nutritional Analytics",
            font=("Segoe UI", 18, "bold"),
            foreground=self.theme.accent()
        ).pack(side="left")

        self.today_calorie_label = ThemedLabel(
            top_frame,
            text="Today's Total Calories: ...",
            font=("Segoe UI", 14, "bold")
        )
        self.today_calorie_label.pack(side="right")

        # --- Main Chart Container (2x2 Grid) ---
        main_chart_frame = tk.Frame(self, bg=self.theme.bg())
        main_chart_frame.pack(fill="both", expand=True, padx=10, pady=(5, 10))

        for r in range(2):
            main_chart_frame.rowconfigure(r, weight=1)
        for c in range(2):
            main_chart_frame.columnconfigure(c, weight=1)

        # --- Create 4 Chart Frames ---
        self.frames = {}
        frame_names = ["daily", "weekly", "monthly", "yearly"]
        grid_positions = [(0, 0), (0, 1), (1, 0), (1, 1)]
        for name, (r, c) in zip(frame_names, grid_positions):
            f = ttk.Frame(main_chart_frame, style="Panel.TFrame", padding=5)
            f.grid(row=r, column=c, sticky="nsew", padx=5, pady=5)
            self.frames[name] = f

        # --- Setup 4 Figures and Canvases ---
        common_fig_props = {"figsize": (5, 4), "dpi": 100}

        self.fig_daily, self.ax_daily = self._make_fig_ax(**common_fig_props)
        self.canvas_daily = self._create_canvas(self.fig_daily, self.frames["daily"])

        self.fig_weekly, self.ax_weekly = self._make_fig_ax(**common_fig_props)
        self.canvas_weekly = self._create_canvas(self.fig_weekly, self.frames["weekly"])

        self.fig_monthly, self.ax_monthly = self._make_fig_ax(**common_fig_props)
        self.canvas_monthly = self._create_canvas(self.fig_monthly, self.frames["monthly"])

        self.fig_yearly, self.ax_yearly = self._make_fig_ax(**common_fig_props)
        self.canvas_yearly = self._create_canvas(self.fig_yearly, self.frames["yearly"])

    def _make_fig_ax(self, **kwargs):
        fig = Figure(**kwargs)
        ax = fig.add_subplot(111)
        return fig, ax

    def _create_canvas(self, fig, master_frame):
        canvas = FigureCanvasTkAgg(fig, master=master_frame)
        canvas.get_tk_widget().pack(fill="both", expand=True)
        return canvas

    # ============================================================
    # Main public method (called when page is shown)
    # ============================================================
    def draw_chart(self):
        """Redraw all charts and update calorie label."""
        print("[Analytics] Refreshing all charts and data...")
        try:
            p = self.theme.palette()
            text_props = {"color": p["text"], "fontname": "Segoe UI", "size": 8}
            title_props = {**text_props, "weight": "bold", "size": 12}

            # --- Load calorie label ---
            try:
                self._load_calorie_label(p)
            except Exception as e:
                print(f"Error loading calorie label: {e}")
                self.today_calorie_label.config(text="Error", foreground="red")

            # --- Draw Charts ---
            self._safe_draw(self._draw_daily_chart, self.ax_daily, self.fig_daily, p, text_props, title_props, "Today's Totals")
            self._safe_draw(self._draw_weekly_chart, self.ax_weekly, self.fig_weekly, p, text_props, title_props, "Last 7 Days")
            self._safe_draw(self._draw_monthly_chart, self.ax_monthly, self.fig_monthly, p, text_props, title_props, "Last 30 Days")
            self._safe_draw(self._draw_yearly_chart, self.ax_yearly, self.fig_yearly, p, text_props, title_props, "Yearly")

        except Exception as e:
            print(f"[Analytics] CRITICAL Error: {e}")
            self.ax_daily.clear()
            self.ax_daily.text(0.5, 0.5, f"Critical Error:\n{e}", ha="center", va="center", color="red")
            self.canvas_daily.draw()

    def _safe_draw(self, func, ax, fig, p, text_props, title_props, title):
        try:
            func(p, text_props, title_props)
        except Exception as e:
            print(f"Error drawing {title.lower()} chart: {e}")
            self._show_error_message(ax, fig, p, e, title)

    # ============================================================
    # Helper styling & error display
    # ============================================================
    def _style_ax(self, ax, fig, p, text_props):
        ax.clear()
        fig.patch.set_facecolor(p["panel"])
        ax.set_facecolor(p["panel"])
        ax.tick_params(axis="x", colors=p["text"], labelsize=text_props["size"])
        ax.tick_params(axis="y", colors=p["text"], labelsize=text_props["size"])
        for spine in ax.spines.values():
            spine.set_edgecolor(p["muted"])
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.grid(axis="y", color=p["muted"], linestyle="--", linewidth=0.5, alpha=0.5)

    def _show_no_data_message(self, ax, fig, p, text_props, title_props, title):
        self._style_ax(ax, fig, p, text_props)
        ax.text(0.5, 0.5, "No meal data for this period.", ha="center", va="center", style="italic", **text_props)
        ax.set_title(title, **title_props)
        ax.set_xticks([])
        ax.set_yticks([])
        fig.canvas.draw()

    def _show_error_message(self, ax, fig, p, error, title):
        self._style_ax(ax, fig, p, {"color": p["text"], "size": 9})
        ax.text(0.5, 0.5, f"Error:\n{error}", ha="center", va="center", color="red")
        ax.set_title(title, color="red", weight="bold", size=12)
        ax.set_xticks([])
        ax.set_yticks([])
        fig.canvas.draw()

    # ============================================================
    # Data fetchers & chart drawers
    # ============================================================
    def _load_calorie_label(self, p):
        """Update the top calorie label."""
        data = get_all_nutrition_for_today(self.user["id"])
        calories = data.get("total_calories", 0) if data else 0
        self.today_calorie_label.config(
            text=f"Today's Total Calories: {calories:,.0f} kcal",
            foreground=p["accent"]
        )

    def _draw_daily_chart(self, p, text_props, title_props):
        """Draw today's nutrient totals (horizontal bar)."""
        self._style_ax(self.ax_daily, self.fig_daily, p, text_props)
        data = get_all_nutrition_for_today(self.user["id"])
        if not data or not data.get("total_calories"):
            self._show_no_data_message(self.ax_daily, self.fig_daily, p, text_props, title_props, "Today's Totals")
            return

        # ✅ Convert sodium mg → grams
        sodium_g = (data.get("total_sodium", 0) or 0) / 1000.0

        labels = ["Protein (g)", "Carbs (g)", "Fat (g)", "Fiber (g)", "Sugar (g)", "Sodium (g)"]
        values = [
            data.get("total_protein", 0) or 0,
            data.get("total_carbs", 0) or 0,
            data.get("total_fat", 0) or 0,
            data.get("total_fiber", 0) or 0,
            data.get("total_sugar", 0) or 0,
            sodium_g,
        ]

        y_pos = range(len(labels))
        bars = self.ax_daily.barh(y_pos, values, color=p["accent"])
        self.ax_daily.set_yticks(y_pos, labels=labels)
        self.ax_daily.invert_yaxis()
        self.ax_daily.set_title("Today's Totals", **title_props)

        for bar in bars:
            self.ax_daily.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                               f"{bar.get_width():.1f}", va="center", color=p["text"], fontsize=text_props["size"])

        self.ax_daily.set_xlim(right=(max(values) * 1.25) if max(values) > 0 else 10)
        self.canvas_daily.draw()

    def _draw_weekly_chart(self, p, text_props, title_props):
        """Draw last 7 days calories (line chart)."""
        self._style_ax(self.ax_weekly, self.fig_weekly, p, text_props)
        data = get_nutrition_for_last_7_days(self.user["id"])
        if not data or all(not d.get("total_calories") for d in data):
            self._show_no_data_message(self.ax_weekly, self.fig_weekly, p, text_props, title_props, "Last 7 Days (Calories)")
            return

        labels = [datetime.datetime.strptime(d["log_day"], "%Y-%m-%d").strftime("%m-%d") for d in data]
        calories = [d.get("total_calories", 0) for d in data]
        self.ax_weekly.plot(labels, calories, color=p["accent"], marker="o", linewidth=2)
        self.ax_weekly.fill_between(labels, calories, color=p["accent"], alpha=0.1)
        self.ax_weekly.set_title("Last 7 Days (Calories)", **title_props)
        self.ax_weekly.set_ylabel("Total Calories", **text_props)
        self.canvas_weekly.draw()

    def _draw_monthly_chart(self, p, text_props, title_props):
        """Draw last 30 days calories (line chart)."""
        self._style_ax(self.ax_monthly, self.fig_monthly, p, text_props)
        data = get_nutrition_for_last_30_days(self.user["id"])
        if not data or all(not d.get("total_calories") for d in data):
            self._show_no_data_message(self.ax_monthly, self.fig_monthly, p, text_props, title_props, "Last 30 Days (Calories)")
            return

        labels = [datetime.datetime.strptime(d["log_day"], "%Y-%m-%d").strftime("%m-%d") for d in data]
        calories = [d.get("total_calories", 0) for d in data]
        self.ax_monthly.plot(labels, calories, color=p["accent"], linewidth=2)
        self.ax_monthly.fill_between(range(len(calories)), calories, color=p["accent"], alpha=0.1)
        self.ax_monthly.set_title("Last 30 Days (Calories)", **title_props)
        self.ax_monthly.set_ylabel("Total Calories", **text_props)
        self.ax_monthly.set_xticks(range(len(labels)))
        self.ax_monthly.set_xticklabels([label if i % 6 == 0 else "" for i, label in enumerate(labels)])
        self.canvas_monthly.draw()

    def _draw_yearly_chart(self, p, text_props, title_props):
        """Draw monthly average calories for the current year."""
        self._style_ax(self.ax_yearly, self.fig_yearly, p, text_props)
        current_year = datetime.date.today().year
        data = get_nutrition_for_year_by_month(self.user["id"], current_year)
        if not data or all(not d.get("avg_calories") for d in data):
            self._show_no_data_message(self.ax_yearly, self.fig_yearly, p, text_props, title_props, f"Monthly Avg ({current_year})")
            return

        all_months_data = {f"{current_year}-{month:02d}": 0 for month in range(1, 13)}
        for row in data:
            avg_cals = row.get("avg_calories", 0)
            all_months_data[row["log_month_str"]] = avg_cals or 0

        labels = [datetime.datetime.strptime(m, "%Y-%m").strftime("%b") for m in all_months_data.keys()]
        avg_calories = list(all_months_data.values())
        self.ax_yearly.bar(labels, avg_calories, color=p["accent"], alpha=0.8)
        self.ax_yearly.set_title(f"Monthly Avg Calories ({current_year})", **title_props)
        self.ax_yearly.set_ylabel("Avg. Daily Calories", **text_props)
        self.ax_yearly.tick_params(axis="x", labelrotation=45)
        self.canvas_yearly.draw()
