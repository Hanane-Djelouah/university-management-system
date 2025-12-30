import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import re
from db import cursor, conn, DEPARTMENTS


# ================= EMAIL VALIDATION =================
def valid_email(email):
    pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
    return re.match(pattern, email) is not None


# ================= DATE VALIDATION =================
def valid_date(d):
    try:
        datetime.strptime(d, "%Y-%m-%d")
        return True
    except:
        return False


# ================= DASHBOARD =================
def dashboard():
    win = tk.Toplevel()
    win.title("Dashboard")
    win.geometry("500x400")

    cursor.execute("SELECT COUNT(*) FROM Student")
    students = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Teacher")
    teachers = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Course")
    courses = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM Enrollment")
    enrollments = cursor.fetchone()[0]

    tk.Label(win, text="Dashboard Overview",
             font=("Arial", 20, "bold")).pack(pady=10)

    info = [
        f"Total Students      :  {students}",
        f"Total Teachers      :  {teachers}",
        f"Total Courses       :  {courses}",
        f"Total Enrollments   :  {enrollments}",
    ]

    for i in info:
        tk.Label(win, text=i, font=("Arial", 16)).pack(pady=5)


# ===================== STUDENT MANAGEMENT =====================
def add_student():
    win = tk.Toplevel()
    win.title("Add Student")
    win.geometry("430x470")

    fn = tk.Entry(win)
    ln = tk.Entry(win)
    gender = ttk.Combobox(win, values=["Male", "Female"], state="readonly")
    bd = tk.Entry(win)
    email = tk.Entry(win)
    dep = ttk.Combobox(win, values=DEPARTMENTS, state="readonly")

    for t, w in zip(
        ["First Name", "Last Name", "Gender", "Birth YYYY-MM-DD", "Email", "Department"],
        [fn, ln, gender, bd, email, dep]
    ):
        tk.Label(win, text=t).pack()
        w.pack()

    def save():
        if "" in [fn.get(), ln.get(), gender.get(), bd.get(), email.get(), dep.get()]:
            return messagebox.showerror("Error", "All fields required")

        if not valid_date(bd.get()):
            return messagebox.showerror("Error", "Invalid Date Format")

        if not valid_email(email.get()):
            return messagebox.showerror("Error", "Invalid Email")

        try:
            cursor.execute("""
            INSERT INTO Student(first_name,last_name,gender,date_of_birth,email,department_name)
            VALUES(?,?,?,?,?,?)
            """, (fn.get(), ln.get(), gender.get(), bd.get(), email.get(), dep.get()))
            conn.commit()
            messagebox.showinfo("Done", "Student Added")
            win.destroy()
            student_management()
        except:
            messagebox.showerror("Error", "Email already exists")

    tk.Button(win, text="Save", bg="green", fg="white",
              width=20, height=2, command=save).pack(pady=20)


def student_management():
    win = tk.Toplevel()
    win.title("Student Management")
    win.geometry("950x540")

    search = tk.Entry(win, width=40)
    search.pack()

    table = ttk.Treeview(win,
                         columns=("id", "fn", "ln", "g", "bd", "email", "dep"),
                         show="headings")
    for c, h in zip(
        table["columns"],
        ["ID", "First", "Last", "Gender", "Birth", "Email", "Department"]
    ):
        table.heading(c, text=h)
    table.pack(fill="both", expand=True)

    def load(q=""):
        table.delete(*table.get_children())
        cursor.execute(f"SELECT * FROM Student {q}")
        for r in cursor.fetchall():
            table.insert("", tk.END, values=r)

    load()

    def do_search():
        t = search.get()
        load(f"WHERE first_name LIKE '%{t}%' OR last_name LIKE '%{t}%' ")

    def delete():
        if not table.selection():
            return
        sid = table.item(table.selection())["values"][0]
        if not messagebox.askyesno("Confirm", "Delete student?"):
            return
        cursor.execute("DELETE FROM Student WHERE student_id=?", (sid,))
        conn.commit()
        load()

    def edit():
        if not table.selection():
            return
        data = table.item(table.selection())["values"]

        ew = tk.Toplevel(win)
        ew.title("Edit Student")
        ew.geometry("430x430")

        fn = tk.Entry(ew); fn.insert(0, data[1])
        ln = tk.Entry(ew); ln.insert(0, data[2])
        gender = ttk.Combobox(ew, values=["Male", "Female"], state="readonly"); gender.set(data[3])
        bd = tk.Entry(ew); bd.insert(0, data[4])
        email = tk.Entry(ew); email.insert(0, data[5])
        dep = ttk.Combobox(ew, values=DEPARTMENTS, state="readonly"); dep.set(data[6])

        for t, w in zip(
            ["First", "Last", "Gender", "Birth", "Email", "Department"],
            [fn, ln, gender, bd, email, dep]
        ):
            tk.Label(ew, text=t).pack()
            w.pack()

        def save():
            if not valid_date(bd.get()):
                return messagebox.showerror("Error", "Invalid Date")

            if not valid_email(email.get()):
                return messagebox.showerror("Error", "Invalid Email")

            cursor.execute("""
            UPDATE Student
            SET first_name=?, last_name=?, gender=?, date_of_birth=?, email=?, department_name=?
            WHERE student_id=?
            """, (fn.get(), ln.get(), gender.get(), bd.get(),
                  email.get(), dep.get(), data[0]))
            conn.commit()
            messagebox.showinfo("Done", "Updated Successfully")
            ew.destroy()
            load()

        tk.Button(ew, text="Save", bg="green", fg="white", command=save).pack(pady=20)

    tk.Button(win, text="Search", bg="orange", command=do_search).pack()
    tk.Button(win, text="Add Student", bg="green", fg="white", command=add_student).pack()
    tk.Button(win, text="Edit", bg="blue", fg="white", command=edit).pack()
    tk.Button(win, text="Delete", bg="red", fg="white", command=delete).pack()


# ===================== TEACHER MANAGEMENT =====================
def teacher_management():
    win = tk.Toplevel()
    win.title("Teacher Management")
    win.geometry("940x530")

    search = tk.Entry(win, width=40)
    search.pack()

    table = ttk.Treeview(win,
                         columns=("id", "fn", "ln", "email", "dep"),
                         show="headings")
    for c, h in zip(table["columns"],
                    ["ID", "First", "Last", "Email", "Department"]):
        table.heading(c, text=h)
    table.pack(fill="both", expand=True)

    def load(q=""):
        table.delete(*table.get_children())
        cursor.execute(f"SELECT * FROM Teacher {q}")
        for r in cursor.fetchall():
            table.insert("", tk.END, values=r)

    load()

    def do_search():
        t = search.get()
        load(f"WHERE first_name LIKE '%{t}%' OR last_name LIKE '%{t}%' ")

    def delete():
        if not table.selection():
            return
        tid = table.item(table.selection())["values"][0]
        if not messagebox.askyesno("Confirm", "Delete teacher?"):
            return
        cursor.execute("DELETE FROM Teacher WHERE teacher_id=?", (tid,))
        conn.commit()
        load()

    def add():
        w = tk.Toplevel(win)
        w.title("Add Teacher")
        w.geometry("420x360")

        fn = tk.Entry(w)
        ln = tk.Entry(w)
        email = tk.Entry(w)
        dep = ttk.Combobox(w, values=DEPARTMENTS, state="readonly")

        for t, f in zip(["First Name", "Last Name", "Email", "Department"],
                        [fn, ln, email, dep]):
            tk.Label(w, text=t).pack()
            f.pack()

        def save():
            if not valid_email(email.get()):
                return messagebox.showerror("Error", "Invalid Email")

            cursor.execute("""
            INSERT INTO Teacher(first_name,last_name,email,department_name)
            VALUES(?,?,?,?)
            """, (fn.get(), ln.get(), email.get(), dep.get()))
            conn.commit()
            messagebox.showinfo("Done", "Teacher Added Successfully")
            w.destroy()
            load()

        tk.Button(w, text="Save", bg="green", fg="white", command=save).pack(pady=25)

    def edit():
        if not table.selection():
            return
        data = table.item(table.selection())["values"]

        ew = tk.Toplevel(win)
        ew.title("Edit Teacher")
        ew.geometry("430x360")

        fn = tk.Entry(ew); fn.insert(0, data[1])
        ln = tk.Entry(ew); ln.insert(0, data[2])
        email = tk.Entry(ew); email.insert(0, data[3])
        dep = ttk.Combobox(ew, values=DEPARTMENTS, state="readonly"); dep.set(data[4])

        for t, w in zip(
            ["First Name", "Last Name", "Email", "Department"],
            [fn, ln, email, dep]
        ):
            tk.Label(ew, text=t).pack()
            w.pack()

        def save():
            if not valid_email(email.get()):
                return messagebox.showerror("Error", "Invalid Email")

            cursor.execute("""
            UPDATE Teacher
            SET first_name=?, last_name=?, email=?, department_name=?
            WHERE teacher_id=?
            """, (fn.get(), ln.get(), email.get(), dep.get(), data[0]))
            conn.commit()
            messagebox.showinfo("Done", "Teacher Updated Successfully")
            ew.destroy()
            load()

        tk.Button(ew, text="Save", bg="green", fg="white", command=save).pack(pady=20)

    tk.Button(win, text="Search", bg="orange", command=do_search).pack()
    tk.Button(win, text="Add Teacher", bg="green", fg="white", command=add).pack()
    tk.Button(win, text="Edit", bg="blue", fg="white", command=edit).pack()
    tk.Button(win, text="Delete", bg="red", fg="white", command=delete).pack()


# ===================== COURSE MANAGEMENT =====================
def course_management():
    win = tk.Toplevel()
    win.title("Course Management")
    win.geometry("940x530")

    search = tk.Entry(win, width=40)
    search.pack()

    table = ttk.Treeview(win,
                         columns=("id", "name", "credit", "dep"),
                         show="headings")
    for c, h in zip(table["columns"], ["ID", "Course", "Credit", "Department"]):
        table.heading(c, text=h)
    table.pack(fill="both", expand=True)

    def load(q=""):
        table.delete(*table.get_children())
        cursor.execute(f"SELECT * FROM Course {q}")
        for r in cursor.fetchall():
            table.insert("", tk.END, values=r)

    load()

    def do_search():
        t = search.get()
        load(f"WHERE course_name LIKE '%{t}%' ")

    def delete():
        if not table.selection():
            return
        cid = table.item(table.selection())["values"][0]
        cursor.execute("DELETE FROM Course WHERE course_id=?", (cid,))
        conn.commit()
        load()

    def add_course():
        win2 = tk.Toplevel(win)
        win2.title("Add Course")
        win2.geometry("430x300")

        name = tk.Entry(win2)
        credit = tk.Entry(win2)
        dep = ttk.Combobox(win2, values=DEPARTMENTS, state="readonly")

        for t, w in zip(["Course Name", "Credit", "Department"], [name, credit, dep]):
            tk.Label(win2, text=t).pack()
            w.pack()

        def save():
            if not credit.get().isdigit():
                return messagebox.showerror("Error", "Credit must be numeric")
            cursor.execute("""
            INSERT INTO Course(course_name,credit,department_name)
            VALUES(?,?,?)
            """, (name.get(), int(credit.get()), dep.get()))
            conn.commit()
            messagebox.showinfo("Done", "Course Added Successfully")
            win2.destroy()
            load()

        tk.Button(win2, text="Save", bg="green", fg="white", command=save).pack(pady=25)

    def edit():
        if not table.selection():
            return
        data = table.item(table.selection())["values"]

        ew = tk.Toplevel(win)
        ew.title("Edit Course")
        ew.geometry("430x320")

        name = tk.Entry(ew); name.insert(0, data[1])
        credit = tk.Entry(ew); credit.insert(0, data[2])
        dep = ttk.Combobox(ew, values=DEPARTMENTS, state="readonly"); dep.set(data[3])

        for t, w in zip(
            ["Course Name", "Credit", "Department"],
            [name, credit, dep]
        ):
            tk.Label(ew, text=t).pack()
            w.pack()

        def save():
            if not credit.get().isdigit():
                return messagebox.showerror("Error", "Credit must be numeric")

            cursor.execute("""
            UPDATE Course
            SET course_name=?, credit=?, department_name=?
            WHERE course_id=?
            """, (name.get(), int(credit.get()), dep.get(), data[0]))
            conn.commit()
            messagebox.showinfo("Done", "Course Updated Successfully")
            ew.destroy()
            load()

        tk.Button(ew, text="Save", bg="green", fg="white", command=save).pack(pady=20)

    tk.Button(win, text="Search", bg="orange", command=do_search).pack()
    tk.Button(win, text="Add Course", bg="green", fg="white", command=add_course).pack()
    tk.Button(win, text="Edit", bg="blue", fg="white", command=edit).pack()
    tk.Button(win, text="Delete", bg="red", fg="white", command=delete).pack()


# ===================== ENROLLMENT =====================
def enrollment_management():
    win = tk.Toplevel()
    win.title("Enrollment Management")
    win.geometry("960x530")

    search = tk.Entry(win, width=40)
    search.pack()

    table = ttk.Treeview(win,
                         columns=("id", "student", "course", "date"),
                         show="headings")
    for c, h in zip(
        table["columns"], ["ID", "Student", "Course", "Date"]
    ):
        table.heading(c, text=h)

    table.pack(fill="both", expand=True)

    def load(q=""):
        table.delete(*table.get_children())
        cursor.execute(f"""
        SELECT enrollment_id,
               first_name||' '||last_name,
               course_name,
               enrollment_date
        FROM Enrollment
        INNER JOIN Student ON Enrollment.student_id=Student.student_id
        INNER JOIN Course ON Enrollment.course_id=Course.course_id
        {q}
        """)
        for r in cursor.fetchall():
            table.insert("", tk.END, values=r)

    load()

    def do_search():
        t = search.get()
        load(f" WHERE first_name LIKE '%{t}%' OR course_name LIKE '%{t}%' ")

    def delete():
        if not table.selection():
            return
        eid = table.item(table.selection())["values"][0]
        cursor.execute("DELETE FROM Enrollment WHERE enrollment_id=?", (eid,))
        conn.commit()
        load()

    def add_enrollment():
        win2 = tk.Toplevel(win)
        win2.title("Add Enrollment")
        win2.geometry("430x400")

        cursor.execute("SELECT student_id,first_name||' '||last_name FROM Student")
        students = [f"{s[0]} - {s[1]}" for s in cursor.fetchall()]

        cursor.execute("SELECT course_id,course_name FROM Course")
        courses = [f"{c[0]} - {c[1]}" for c in cursor.fetchall()]

        tk.Label(win2, text="Student").pack()
        s = ttk.Combobox(win2, values=students, state="readonly")
        s.pack()

        tk.Label(win2, text="Course").pack()
        c = ttk.Combobox(win2, values=courses, state="readonly")
        c.pack()

        tk.Label(win2, text="Date YYYY-MM-DD").pack()
        d = tk.Entry(win2)
        d.pack()

        def save():
            sid = s.get().split(" - ")[0]
            cid = c.get().split(" - ")[0]

            if not valid_date(d.get()):
                return messagebox.showerror("Error", "Invalid date format")

            cursor.execute("""
            INSERT INTO Enrollment(student_id,course_id,enrollment_date)
            VALUES(?,?,?)
            """, (sid, cid, d.get()))
            conn.commit()
            messagebox.showinfo("Done", "Enrollment Added Successfully")
            win2.destroy()
            load()

        tk.Button(win2, text="Save", bg="green", fg="white", command=save).pack(pady=25)

    tk.Button(win, text="Search", bg="orange", command=do_search).pack()
    tk.Button(win, text="Add Enrollment", bg="green", fg="white", command=add_enrollment).pack()
    tk.Button(win, text="Delete", bg="red", fg="white", command=delete).pack()


# ===================== MAIN MENU =====================
def run_gui():
    root = tk.Tk()
    root.title("University Management System")
    root.geometry("500x600")

    tk.Label(root, text="University Management System",
             font=("Arial", 22, "bold")).pack(pady=20)

    tk.Button(root, text="Dashboard", width=30, height=2,
              bg="#607D8B", fg="white", command=dashboard).pack(pady=6)

    tk.Button(root, text="Student Management", width=30, height=2,
              bg="#2196F3", fg="white", command=student_management).pack(pady=6)

    tk.Button(root, text="Teacher Management", width=30, height=2,
              bg="#9C27B0", fg="white", command=teacher_management).pack(pady=6)

    tk.Button(root, text="Course Management", width=30, height=2,
              bg="#4CAF50", fg="white", command=course_management).pack(pady=6)

    tk.Button(root, text="Enrollment Management", width=30, height=2,
              bg="#FF9800", fg="white", command=enrollment_management).pack(pady=6)

    tk.Button(root, text="Exit", width=30, height=2,
              bg="red", fg="white", command=root.destroy).pack(pady=10)

    root.mainloop()


if __name__ == "__main__":
    run_gui()
