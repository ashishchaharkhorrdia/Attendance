"""
Attendance Records Manager
Enables viewing, filtering, updating, importing, and exporting attendance logs.
"""

from tkinter import *
from tkinter import ttk, filedialog, messagebox
import os
import glob
import csv

mydata = []

class attendence:
    def __init__(self, root):
        self.root = root
        self.root.title("Attendance Records & Log Viewer")
        
        # Responsive geometry
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(1400, int(screen_w * 0.95))
        win_h = min(760, int(screen_h * 0.88))
        x_pos = max(0, (screen_w - win_w) // 2)
        y_pos = max(0, (screen_h - win_h) // 2)
        self.root.geometry(f"{win_w}x{win_h}+{x_pos}+{y_pos}")
        self.root.configure(bg="#f1f5f9")

        # Top Header
        title_lbl = Label(
            self.root,
            text="ATTENDANCE LOG & RECORDS VIEWER",
            font=("times new roman", 22, "bold"),
            bg="#1e3a8a",
            fg="white"
        )
        title_lbl.pack(fill="x", ipady=12)

        main_frame = Frame(self.root, bd=0, bg="#f1f5f9")
        main_frame.pack(fill=BOTH, expand=True, padx=15, pady=10)

        # Left Frame - Form & Operations
        left_frame = LabelFrame(
            main_frame,
            text="Attendance Entry Details",
            font=("times new roman", 12, "bold"),
            bg="white",
            fg="#1e3a8a",
            bd=2,
            relief=RIDGE
        )
        left_frame.place(x=10, y=10, width=540, height=620)

        inside_form = Frame(left_frame, bg="white")
        inside_form.pack(fill=X, padx=15, pady=15)

        # Form Inputs
        Label(inside_form, text="Student ID:", font=("times new roman", 11, "bold"), bg="white").grid(row=0, column=0, padx=6, pady=8, sticky=W)
        self.attendenceId_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.attendenceId_entry.grid(row=0, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Roll No:", font=("times new roman", 11, "bold"), bg="white").grid(row=1, column=0, padx=6, pady=8, sticky=W)
        self.roll_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.roll_entry.grid(row=1, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Student Name:", font=("times new roman", 11, "bold"), bg="white").grid(row=2, column=0, padx=6, pady=8, sticky=W)
        self.name_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.name_entry.grid(row=2, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Department:", font=("times new roman", 11, "bold"), bg="white").grid(row=3, column=0, padx=6, pady=8, sticky=W)
        self.dep_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.dep_entry.grid(row=3, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Time Logged:", font=("times new roman", 11, "bold"), bg="white").grid(row=4, column=0, padx=6, pady=8, sticky=W)
        self.time_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.time_entry.grid(row=4, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Date Logged:", font=("times new roman", 11, "bold"), bg="white").grid(row=5, column=0, padx=6, pady=8, sticky=W)
        self.date_entry = ttk.Entry(inside_form, width=22, font=("times new roman", 11))
        self.date_entry.grid(row=5, column=1, padx=6, pady=8, sticky=W)

        Label(inside_form, text="Status:", font=("times new roman", 11, "bold"), bg="white").grid(row=6, column=0, padx=6, pady=8, sticky=W)
        self.attendence_combo = ttk.Combobox(inside_form, font=("times new roman", 11), state="readonly", width=20)
        self.attendence_combo["values"] = ("Status", "Present", "Absent", "Late")
        self.attendence_combo.current(1)
        self.attendence_combo.grid(row=6, column=1, padx=6, pady=8, sticky=W)

        # Action Buttons
        btn_frame = Frame(left_frame, bg="white")
        btn_frame.pack(fill=X, padx=15, pady=25)

        Button(btn_frame, text="📂 Import CSV", width=18, font=("times new roman", 11, "bold"), bg="#0284c7", fg="white", relief="flat", cursor="hand2", command=self.csv).grid(row=0, column=0, padx=4, pady=6)
        Button(btn_frame, text="📥 Export CSV", width=18, font=("times new roman", 11, "bold"), bg="#059669", fg="white", relief="flat", cursor="hand2", command=self.exportCsv).grid(row=0, column=1, padx=4, pady=6)
        Button(btn_frame, text="✏️ Update Entry", width=18, font=("times new roman", 11, "bold"), bg="#d97706", fg="white", relief="flat", cursor="hand2", command=self.update_row).grid(row=1, column=0, padx=4, pady=6)
        Button(btn_frame, text="🔄 Reset Fields", width=18, font=("times new roman", 11, "bold"), bg="#475569", fg="white", relief="flat", cursor="hand2", command=self.reset_fields).grid(row=1, column=1, padx=4, pady=6)

        # Right Frame - Table View
        right_frame = LabelFrame(
            main_frame,
            text="Attendance Records Table",
            font=("times new roman", 12, "bold"),
            bg="white",
            fg="#1e3a8a",
            bd=2,
            relief=RIDGE
        )
        right_frame.place(x=565, y=10, width=795, height=620)

        table_frame = Frame(right_frame, bg="white")
        table_frame.pack(fill=BOTH, expand=True, padx=8, pady=8)

        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL)
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL)

        self.AttendenceReportTable = ttk.Treeview(
            table_frame,
            columns=("id", "roll", "name", "department", "time", "date", "attendence"),
            xscrollcommand=scroll_x.set,
            yscrollcommand=scroll_y.set
        )

        scroll_x.pack(side=BOTTOM, fill=X)
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.config(command=self.AttendenceReportTable.xview)
        scroll_y.config(command=self.AttendenceReportTable.yview)

        self.AttendenceReportTable.heading("id", text="Student ID")
        self.AttendenceReportTable.heading("roll", text="Roll No")
        self.AttendenceReportTable.heading("name", text="Name")
        self.AttendenceReportTable.heading("department", text="Department")
        self.AttendenceReportTable.heading("time", text="Time")
        self.AttendenceReportTable.heading("date", text="Date")
        self.AttendenceReportTable.heading("attendence", text="Attendance Status")
        self.AttendenceReportTable["show"] = "headings"

        widths = {"id": 85, "roll": 100, "name": 120, "department": 110, "time": 95, "date": 95, "attendence": 100}
        for col, w in widths.items():
            self.AttendenceReportTable.column(col, width=w)

        self.AttendenceReportTable.pack(fill=BOTH, expand=True)
        self.AttendenceReportTable.bind("<ButtonRelease-1>", self.on_row_select)

        # Auto-load latest records
        self._auto_load_records()

    def _auto_load_records(self):
        global mydata
        mydata.clear()
        csv_files = glob.glob(os.path.join("attendance_records", "*.csv"))
        if not csv_files:
            return

        # Sort by mtime to load most recent records
        csv_files.sort(key=os.path.getmtime, reverse=True)
        seen_keys = set()
        for f in csv_files:
            try:
                with open(f, newline="", encoding="utf-8", errors="ignore") as fp:
                    reader = csv.reader(fp)
                    header = next(reader, None)
                    for row in reader:
                        if len(row) >= 7:
                            key = (row[0], row[4], row[5]) # id, time, date
                            if key not in seen_keys:
                                seen_keys.add(key)
                                mydata.append(row[:7])
            except Exception:
                pass

        self.fetchData(mydata)

    def fetchData(self, rows):
        self.AttendenceReportTable.delete(*self.AttendenceReportTable.get_children())
        for row in rows:
            self.AttendenceReportTable.insert("", END, values=row)

    def csv(self):
        global mydata
        mydata.clear()
        fln = filedialog.askopenfilename(
            initialdir=os.path.join(os.getcwd(), "attendance_records"),
            title="Open Attendance CSV",
            filetypes=(("CSV Files", "*.csv"), ("All Files", "*.*")),
            parent=self.root
        )
        if not fln:
            return
        try:
            with open(fln, newline="", encoding="utf-8", errors="ignore") as myfile:
                csvread = csv.reader(myfile)
                header = next(csvread, None)
                for row in csvread:
                    if row:
                        mydata.append(row[:7])
                self.fetchData(mydata)
                messagebox.showinfo("Success", f"Imported {len(mydata)} attendance rows.", parent=self.root)
        except Exception as es:
            messagebox.showerror("Error", f"Failed to import: {str(es)}", parent=self.root)

    def exportCsv(self):
        global mydata
        try:
            if len(mydata) < 1:
                messagebox.showerror("No Data", "No attendance records available to export.", parent=self.root)
                return

            fln = filedialog.asksaveasfilename(
                initialdir=os.getcwd(),
                title="Save Attendance CSV",
                filetypes=(("CSV Files", "*.csv"), ("All Files", "*.*")),
                parent=self.root,
                defaultextension=".csv"
            )
            if not fln:
                return

            with open(fln, mode="w", newline="", encoding="utf-8") as myfile:
                exp_write = csv.writer(myfile)
                exp_write.writerow(["ID", "Roll", "Name", "Department", "Time", "Date", "Status"])
                for row in mydata:
                    exp_write.writerow(row)
            messagebox.showinfo("Data Export", f"Records exported successfully to {os.path.basename(fln)}!")
        except Exception as es:
            messagebox.showerror("Error", f"Export failed: {str(es)}", parent=self.root)

    def on_row_select(self, event):
        selected = self.AttendenceReportTable.focus()
        if not selected:
            return
        values = self.AttendenceReportTable.item(selected, "values")
        if not values or len(values) < 7:
            return

        self.attendenceId_entry.delete(0, END)
        self.attendenceId_entry.insert(0, values[0])

        self.roll_entry.delete(0, END)
        self.roll_entry.insert(0, values[1])

        self.name_entry.delete(0, END)
        self.name_entry.insert(0, values[2])

        self.dep_entry.delete(0, END)
        self.dep_entry.insert(0, values[3])

        self.time_entry.delete(0, END)
        self.time_entry.insert(0, values[4])

        self.date_entry.delete(0, END)
        self.date_entry.insert(0, values[5])

        if values[6] in ("Status", "Present", "Absent", "Late"):
            self.attendence_combo.set(values[6])
        else:
            self.attendence_combo.set("Present")

    def update_row(self):
        global mydata
        sel = self.AttendenceReportTable.focus()
        if not sel:
            messagebox.showwarning("No Selection", "Please select a row to update.", parent=self.root)
            return

        sel_vals = self.AttendenceReportTable.item(sel, "values")
        if not sel_vals:
            return
        sel_id = sel_vals[0]

        idx = None
        for i, row in enumerate(mydata):
            if row and str(row[0]) == str(sel_id):
                idx = i
                break

        if idx is None:
            messagebox.showerror("Not Found", "Selected record not found in cache.", parent=self.root)
            return

        new_row = [
            self.attendenceId_entry.get().strip(),
            self.roll_entry.get().strip(),
            self.name_entry.get().strip(),
            self.dep_entry.get().strip(),
            self.time_entry.get().strip(),
            self.date_entry.get().strip(),
            self.attendence_combo.get()
        ]
        mydata[idx] = new_row
        self.fetchData(mydata)
        messagebox.showinfo("Updated", "Record updated successfully!", parent=self.root)

    def reset_fields(self):
        self.attendenceId_entry.delete(0, END)
        self.roll_entry.delete(0, END)
        self.name_entry.delete(0, END)
        self.dep_entry.delete(0, END)
        self.time_entry.delete(0, END)
        self.date_entry.delete(0, END)
        self.attendence_combo.set("Present")


if __name__ == "__main__":
    root = Tk()
    obj = attendence(root)
    root.mainloop()
