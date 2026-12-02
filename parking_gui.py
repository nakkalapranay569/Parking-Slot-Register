import csv
import json
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from pathlib import Path

TOTAL_SLOTS = 30
DATA_FILE = Path(__file__).with_name("parking_records.json")


class ParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ParkEase - Parking Slot Register")
        self.root.geometry("1050x680")
        self.root.minsize(850, 550)
        self.root.configure(bg="#f3f6fb")
        self.records = self.load_records()
        self.build_ui()
        self.refresh()

    def load_records(self):
        if not DATA_FILE.exists():
            return []
        try:
            data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            messagebox.showwarning("Data warning",
                                   "Saved data could not be read. Starting with an empty register.")
            return []

    def save_records(self):
        temp = DATA_FILE.with_suffix(".tmp")
        temp.write_text(json.dumps(self.records, indent=4), encoding="utf-8")
        temp.replace(DATA_FILE)

    def build_ui(self):
        header = tk.Frame(self.root, bg="#172554", height=85)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="PARK EASE", bg="#172554", fg="white",
                 font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=25, pady=(12, 0))
        tk.Label(header, text="PARKING SLOT REGISTER",
                 bg="#172554", fg="#bfdbfe",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=27)

        main = tk.Frame(self.root, bg="#f3f6fb")
        main.pack(fill="both", expand=True, padx=20, pady=18)

        stats = tk.Frame(main, bg="#f3f6fb")
        stats.pack(fill="x", pady=(0, 15))
        self.total_label = self.stat_card(stats, "TOTAL SLOTS", "30", "#2563eb")
        self.occupied_label = self.stat_card(stats, "OCCUPIED", "0", "#dc2626")
        self.available_label = self.stat_card(stats, "AVAILABLE", "30", "#16a34a")

        area = tk.Frame(main, bg="#f3f6fb")
        area.pack(fill="both", expand=True)

        form = tk.Frame(area, bg="white", padx=18, pady=18,
                        highlightbackground="#e2e8f0", highlightthickness=1)
        form.pack(side="left", fill="y", padx=(0, 15))
        tk.Label(form, text="Register a vehicle", bg="white", fg="#172554",
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 12))

        self.slot = tk.StringVar()
        self.vehicle = tk.StringVar()
        self.owner = tk.StringVar()
        self.kind = tk.StringVar(value="Car")

        self.slot_box = self.field(form, "Available slot", self.slot, combo=True)
        self.field(form, "Vehicle number", self.vehicle)
        self.field(form, "Owner / Student name", self.owner)
        self.field(form, "Vehicle type", self.kind, combo=True,
                   values=["Car", "Bike", "Scooter", "Other"])

        tk.Button(form, text="REGISTER VEHICLE", command=self.register,
                  bg="#2563eb", fg="white", relief="flat",
                  font=("Segoe UI", 10, "bold"), pady=10).pack(fill="x", pady=(18, 8))
        tk.Button(form, text="RELEASE SELECTED SLOT", command=self.release,
                  bg="#fee2e2", fg="#b91c1c", relief="flat",
                  font=("Segoe UI", 9, "bold"), pady=9).pack(fill="x")
        tk.Button(form, text="EXPORT CSV", command=self.export_csv,
                  bg="#dcfce7", fg="#166534", relief="flat",
                  font=("Segoe UI", 9, "bold"), pady=9).pack(fill="x", pady=8)

        right = tk.Frame(area, bg="white", padx=14, pady=14,
                         highlightbackground="#e2e8f0", highlightthickness=1)
        right.pack(side="left", fill="both", expand=True)

        top = tk.Frame(right, bg="white")
        top.pack(fill="x", pady=(0, 12))
        tk.Label(top, text="Parking records", bg="white", fg="#172554",
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        self.search = tk.StringVar()
        search_box = ttk.Entry(top, textvariable=self.search, width=25)
        search_box.pack(side="right")
        self.search.trace_add("write", lambda *_: self.refresh_table())

        columns = ("slot", "vehicle", "owner", "type", "status", "entry")
        self.table = ttk.Treeview(right, columns=columns, show="headings")
        titles = ("Slot", "Vehicle Number", "Owner", "Type", "Status", "Entry Time")
        widths = (55, 130, 130, 80, 85, 145)
        for col, title, width in zip(columns, titles, widths):
            self.table.heading(col, text=title)
            self.table.column(col, width=width, anchor="center")
        self.table.pack(fill="both", expand=True)
        self.table.tag_configure("Occupied", foreground="#dc2626")
        self.table.tag_configure("Released", foreground="#16a34a")

        tk.Label(self.root, text="Python Tkinter  |  Local JSON storage",
                 bg="#f3f6fb", fg="#64748b",
                 font=("Segoe UI", 8)).pack(pady=(0, 8))

    def stat_card(self, parent, title, value, color):
        card = tk.Frame(parent, bg="white", padx=18, pady=12,
                        highlightbackground="#e2e8f0", highlightthickness=1)
        card.pack(side="left", fill="x", expand=True, padx=(0, 10))
        tk.Label(card, text=title, bg="white", fg="#64748b",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        label = tk.Label(card, text=value, bg="white", fg=color,
                         font=("Segoe UI", 22, "bold"))
        label.pack(anchor="w")
        return label

    def field(self, parent, label, variable, combo=False, values=None):
        tk.Label(parent, text=label, bg="white", fg="#475569",
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(7, 3))
        if combo:
            widget = ttk.Combobox(parent, textvariable=variable,
                                  values=values or [], state="readonly", width=25)
        else:
            widget = ttk.Entry(parent, textvariable=variable, width=28)
        widget.pack(fill="x", ipady=5)
        return widget

    def refresh(self):
        occupied = {str(r["slot"]) for r in self.records if r["status"] == "Occupied"}
        free = [str(i) for i in range(1, TOTAL_SLOTS + 1) if str(i) not in occupied]
        self.slot_box["values"] = free
        if self.slot.get() not in free:
            self.slot.set("")
        self.occupied_label.config(text=str(len(occupied)))
        self.available_label.config(text=str(TOTAL_SLOTS - len(occupied)))
        self.refresh_table()

    def refresh_table(self):
        self.table.delete(*self.table.get_children())
        query = self.search.get().strip().lower()
        for r in sorted(self.records, key=lambda item: int(item["slot"])):
            row = (r["slot"], r["vehicle_number"], r["owner"], r["vehicle_type"],
                   r["status"], r["entry_time"])
            if query and not any(query in str(value).lower() for value in row):
                continue
            self.table.insert("", "end", values=row, tags=(r["status"],))

    def register(self):
        slot = self.slot.get()
        vehicle = self.vehicle.get().strip().upper()
        owner = self.owner.get().strip()
        if not slot:
            messagebox.showerror("Input error", "Please select an available slot.")
            return
        if not vehicle or not vehicle.isalnum():
            messagebox.showerror("Input error", "Enter a valid vehicle number using letters and numbers only.")
            return
        if not owner:
            messagebox.showerror("Input error", "Please enter the owner/student name.")
            return
        if any(r["vehicle_number"] == vehicle and r["status"] == "Occupied"
               for r in self.records):
            messagebox.showerror("Duplicate", "This vehicle already has an active parking entry.")
            return

        self.records.append({
            "slot": int(slot),
            "vehicle_number": vehicle,
            "owner": owner,
            "vehicle_type": self.kind.get(),
            "status": "Occupied",
            "entry_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "exit_time": ""
        })
        self.save_records()
        self.vehicle.set("")
        self.owner.set("")
        self.kind.set("Car")
        self.refresh()
        messagebox.showinfo("Success", f"Vehicle registered in slot {slot}.")

    def release(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select record", "Select a record from the table first.")
            return
        values = self.table.item(selected[0], "values")
        slot = int(values[0])
        record = next((r for r in self.records
                       if r["slot"] == slot and r["status"] == "Occupied"), None)
        if not record:
            messagebox.showinfo("Information", "This slot is already released.")
            return
        if messagebox.askyesno("Confirm", f"Release slot {slot}?"):
            record["status"] = "Released"
            record["exit_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.save_records()
            self.refresh()

    def export_csv(self):
        if not self.records:
            messagebox.showinfo("No data", "There are no records to export.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".csv", filetypes=[("CSV files", "*.csv")],
            initialfile="parking_report.csv")
        if not path:
            return
        fields = ["slot", "vehicle_number", "owner", "vehicle_type",
                  "status", "entry_time", "exit_time"]
        with open(path, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=fields)
            writer.writeheader()
            writer.writerows(self.records)
        messagebox.showinfo("Exported", "CSV report saved successfully.")


if __name__ == "__main__":
    root = tk.Tk()
    app = ParkingApp(root)
    root.mainloop()
