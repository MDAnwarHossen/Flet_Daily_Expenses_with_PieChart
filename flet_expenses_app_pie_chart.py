import flet as ft
import flet_charts as fch
from datetime import date

# --- Categories, colors, and icons ---
CATEGORIES = ["Food", "Transport", "Entertainment", "Bills"]
COLORS = {
    "Food": ft.Colors.BLUE,
    "Transport": ft.Colors.ORANGE,
    "Entertainment": ft.Colors.PINK,
    "Bills": ft.Colors.GREEN,
}
ICONS = {
    "Food": ft.Icons.FASTFOOD,
    "Transport": ft.Icons.DIRECTIONS_CAR,
    "Entertainment": ft.Icons.MOVIE,
    "Bills": ft.Icons.PAYMENT,
}


def main(page: ft.Page):
    page.title = "Daily Expenses with PieChart"
    page.padding = 16
    page.scroll = "auto"

    entries = []

    # --- Inputs ---
    category_input = ft.TextField(hint_text="Category", width=260)
    amount_input = ft.TextField(
        hint_text="Amount", width=160, keyboard_type=ft.KeyboardType.NUMBER)
    desc_input = ft.TextField(hint_text="Description (optional)", width=300)
    add_btn = ft.FilledButton("Add")

    # --- Suggestion buttons ---
    suggestion_row = ft.Row(spacing=8)

    def pick_category(cat: str):
        category_input.value = cat
        category_input.update()

    def rebuild_suggestions(e=None):
        q = (category_input.value or "").strip().lower()
        suggestion_row.controls.clear()
        matches = [c for c in CATEGORIES if c.lower().startswith(q)
                   ] if q else CATEGORIES
        for c in matches:
            suggestion_row.controls.append(ft.ElevatedButton(
                c, on_click=lambda ev, v=c: pick_category(v), height=36))
        suggestion_row.update()
    category_input.on_change = rebuild_suggestions

    # --- Table ---
    table = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Date")),
            ft.DataColumn(ft.Text("Category")),
            ft.DataColumn(ft.Text("Description")),
            ft.DataColumn(ft.Text("Amount")),
        ],
        rows=[]
    )

    # --- PieChart setup with icons only ---
    normal_radius = 70
    normal_title_style = ft.TextStyle(
        size=12, color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD)
    normal_badge_size = 36

    def badge(icon):
        return ft.Container(
            ft.Icon(icon, size=20, color=ft.Colors.WHITE),
            width=normal_badge_size,
            height=normal_badge_size,
            border_radius=normal_badge_size / 2,
            bgcolor=ft.Colors.BLACK45,
        )

    pie_sections = [
        fch.PieChartSection(
            value=0,
            color=COLORS[c],
            radius=normal_radius,
            title="",  # no category name
            title_style=normal_title_style,
            badge=badge(ICONS[c]),
            badge_position=0.95,
        )
        for c in CATEGORIES
    ]

    pie_chart = fch.PieChart(
        sections=pie_sections,
        sections_space=2,
        center_space_radius=0,
        expand=True
    )

    # --- Refresh UI ---
    def refresh_ui():
        table.rows.clear()
        sums = {c: 0.0 for c in CATEGORIES}
        for e in entries:
            table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(e["date"].isoformat())),
                        ft.DataCell(ft.Text(e["category"])),
                        ft.DataCell(ft.Text(e["desc"] or "-")),
                        ft.DataCell(ft.Text(f"{e['amount']:.2f}")),
                    ]
                )
            )
            sums[e["category"]] += e["amount"]

        total = sum(sums.values())
        for idx, c in enumerate(CATEGORIES):
            pie_sections[idx].value = sums[c]
            pct = (sums[c] / total * 100) if total > 0 else 0
            pie_sections[idx].title = f"{pct:.0f}%"  # show only percentage

        table.update()
        pie_chart.update()

    # --- Add entry ---
    def on_add(e):
        cat = (category_input.value or "").strip()
        amt_text = (amount_input.value or "").strip()
        desc = (desc_input.value or "").strip()

        if not cat:
            page.snack_bar = ft.SnackBar(ft.Text("Enter a category"))
            page.snack_bar.open = True
            page.update()
            return
        try:
            amt = float(amt_text.replace(",", "."))
            if amt <= 0:
                raise ValueError()
        except:
            page.snack_bar = ft.SnackBar(
                ft.Text("Enter a valid positive number"))
            page.snack_bar.open = True
            page.update()
            return

        entries.append({"date": date.today(), "category": cat,
                       "amount": amt, "desc": desc})
        amount_input.value = ""
        desc_input.value = ""
        amount_input.update()
        desc_input.update()

        rebuild_suggestions()
        refresh_ui()

    add_btn.on_click = on_add

    # --- Layout ---
    page.add(
        ft.Text("Daily Expenses", style=ft.TextStyle(
            size=22, weight=ft.FontWeight.BOLD)),
        ft.Row([category_input, amount_input, desc_input, add_btn], spacing=12),
        suggestion_row,
        ft.Divider(height=10),
        ft.Text("Entries", weight=ft.FontWeight.BOLD),
        table,
        ft.Divider(height=10),
        ft.Text("Category Share", weight=ft.FontWeight.BOLD),
        pie_chart
    )

    rebuild_suggestions()
    refresh_ui()


ft.app(target=main)
