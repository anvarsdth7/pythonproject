import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg # Used for embedding plots

# --- CONFIGURATION ---
DB_NAME = 'BloodDonation.db'
BG_COLOR = '#F0F0F0' # Light gray background
PRIMARY_COLOR = '#C93756' # Red/Maroon - A common primary color for blood donation
SECONDARY_COLOR = '#264348' # Dark blue-gray for frames
TEXT_COLOR = '#333333'

# --- DATABASE SETUP ---

def create_db_tables():
    """Ensures the necessary database tables exist."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Create Sign_Up Table
        cursor.execute('''CREATE TABLE IF NOT EXISTS Sign_Up (
            First_Name TEXT NOT NULL,
            Last_Name TEXT NOT NULL,
            Email TEXT NOT NULL UNIQUE,
            Password TEXT NOT NULL,
            Confim_Password TEXT NOT NULL
        );''')
        
        # Create Donors Table
        cursor.execute('''CREATE TABLE IF NOT EXISTS Donors(
            First_Name TEXT,
            Last_Name TEXT,
            Blood_Group TEXT,
            Age INTEGER,
            Weight INTEGER,
            Donation_Interval INTEGER,
            Haemoglobin REAL,
            Gender TEXT,
            Question_1 TEXT,
            Question_2 TEXT,
            Question_3 TEXT
        );''')
        
        # Create Verification Table (Assuming it needs to be pre-populated for checks)
        cursor.execute('''CREATE TABLE IF NOT EXISTS Verification(
            Min_Weight INTEGER, Max_Weight INTEGER, Min_Age INTEGER, Max_Age INTEGER, 
            Min_Haemoglobin REAL, Max_Haemoglobin REAL, Min_Donation_Interval INTEGER, 
            Max_Donation_Interval INTEGER, Q1 TEXT, Q2 TEXT, Q3 TEXT
        );''')
        
        # Check if Verification table has data, if not, insert defaults
        cursor.execute('SELECT COUNT(*) FROM Verification')
        if cursor.fetchone()[0] == 0:
            # Example standard eligibility values
            cursor.execute('''INSERT INTO Verification VALUES 
                (50, 150, 17, 65, 12.5, 18.0, 8, 52, 'good', 'no', 'no')''')
            
        conn.commit()
    except sqlite3.Error as e:
        print(f"Database error during setup: {e}")
    finally:
        if conn:
            conn.close()

# --- HELPER FUNCTIONS ---

def Blood_Percentage():
    """Displays the blood type distribution chart."""
    y = [38.67, 27.42, 22.02, 5.88, 2.55, 1.99, 1.11, 0.36]
    x = ['O+', 'A+', 'B+', 'AB+', 'O-', 'A-', 'B-', 'AB-']
    colors = ['#C93756', '#FFB3A7', '#F7CA18', '#1F4788', '#7A942E', '#049372', '#6C7A89', '#8D608C']

    plt.figure(figsize=(8, 6))
    plt.bar(x, y, color=colors)
    plt.ylabel("Percentage (%)")
    plt.xlabel("Blood Group")
    plt.title("Blood Type Distribution in the World")
    plt.show()

# --- MAIN APPLICATION CLASS ---

class BloodDonationApp:
    def __init__(self, master):
        self.master = master
        master.title("Blood Donation System")
        master.configure(bg=BG_COLOR)
        
        # Fullscreen setup (optional, adjust as needed)
        # master.attributes('-fullscreen', True) 
        master.geometry("1024x768")

        # --- APPLY MODERN STYLES ---
        self.style = ttk.Style()
        self.style.theme_use('clam') # Use 'clam' for a flat, modern look

        # Configure styles
        self.style.configure('TFrame', background=BG_COLOR)
        self.style.configure('TLabel', background=BG_COLOR, foreground=TEXT_COLOR, font=('Arial', 10))
        self.style.configure('TButton', font=('Arial', 10, 'bold'), borderwidth=0, relief='flat', 
                             background=PRIMARY_COLOR, foreground='white')
        self.style.map('TButton', background=[('active', '#AA304A')])
        self.style.configure('Header.TLabel', font=('Arial', 16, 'bold'), background=SECONDARY_COLOR, foreground='white')
        self.style.configure('TEntry', fieldbackground='white', foreground=TEXT_COLOR, borderwidth=1)
        self.style.configure('Treeview.Heading', font=('Arial', 10, 'bold'), background=SECONDARY_COLOR, foreground='white')
        self.style.configure('Treeview', background='white', fieldbackground='white', foreground=TEXT_COLOR)

        # --- PAGE MANAGEMENT ---
        self.current_frame = None
        self.show_login_page()

    def switch_frame(self, frame_class):
        """Destroys current frame and shows a new one."""
        if self.current_frame:
            self.current_frame.destroy()
        
        # Instantiate the new frame, passing 'self' (the app object) for access to other methods
        new_frame = frame_class(self.master, self)
        new_frame.pack(fill='both', expand=True)
        self.current_frame = new_frame

    def show_login_page(self):
        self.switch_frame(LoginPage)

    def show_signup_page(self):
        self.switch_frame(SignUpPage)

    def show_eligibility_page(self):
        self.switch_frame(EligibilityPage)
        
    def show_donors_list(self):
        # Separate window for simplicity, but could also be a switch_frame call
        DonorsListPage(self.master)


# --- PAGE CLASSES (FRAMES) ---

class LoginPage(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app

        # Header Frame
        header_frame = ttk.Frame(self, style='TFrame')
        header_frame.pack(side='top', fill='x', pady=20)
        ttk.Label(header_frame, text="System Login", style='Header.TLabel', background=PRIMARY_COLOR, foreground='white').pack(fill='x', ipady=10)

        # Main Content Frame (Center aligned)
        content_frame = ttk.Frame(self, padding="30 20 30 20", relief='groove')
        content_frame.place(relx=0.5, rely=0.5, anchor='center')

        # Variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        # Widgets
        ttk.Label(content_frame, text="Email (Username):", font=('Arial', 10, 'bold')).pack(pady=(10, 0), anchor='w')
        ttk.Entry(content_frame, textvariable=self.username_var, width=40).pack(pady=(0, 10))

        ttk.Label(content_frame, text="Password:", font=('Arial', 10, 'bold')).pack(pady=(10, 0), anchor='w')
        ttk.Entry(content_frame, textvariable=self.password_var, show="*", width=40).pack(pady=(0, 20))

        # Buttons
        ttk.Button(content_frame, text="Login", command=self.login_check).pack(fill='x', pady=5)
        ttk.Label(content_frame, text="or", background=BG_COLOR).pack(pady=5)
        ttk.Button(content_frame, text="Sign Up", command=self.app.show_signup_page, style='Secondary.TButton').pack(fill='x', pady=5)
        
        # Apply a different style to the Sign Up button to distinguish it
        self.app.style.configure('Secondary.TButton', background=SECONDARY_COLOR)
        self.app.style.map('Secondary.TButton', background=[('active', '#1A3337')])

    def login_check(self):
        user = self.username_var.get()
        password = self.password_var.get()

        if not user or not password:
            messagebox.showerror("Login Failed", "Please enter both username and password.")
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        
        # Use Email for login check
        result = cursor.execute('SELECT * FROM SIGN_UP WHERE EMAIL = ? AND PASSWORD = ?', (user, password)).fetchall()
        
        conn.close()

        if result:
            messagebox.showinfo("Login Success", "Valid user. Proceeding to Eligibility Check.")
            self.app.show_eligibility_page()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")

class SignUpPage(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app

        # Header Frame
        header_frame = ttk.Frame(self, style='TFrame')
        header_frame.pack(side='top', fill='x', pady=20)
        ttk.Label(header_frame, text="Create an Account", style='Header.TLabel', background=SECONDARY_COLOR, foreground='white').pack(fill='x', ipady=10)

        # Main Content Frame
        content_frame = ttk.Frame(self, padding="30 20 30 20", relief='groove')
        content_frame.place(relx=0.5, rely=0.5, anchor='center')

        # Variables
        self.fn_var = tk.StringVar()
        self.ln_var = tk.StringVar()
        self.email_var = tk.StringVar()
        self.pass_var = tk.StringVar()
        self.confirm_pass_var = tk.StringVar()

        # Widgets
        fields = [
            ("First Name", self.fn_var, False),
            ("Last Name", self.ln_var, False),
            ("Email (Username)", self.email_var, False),
            ("Password", self.pass_var, True),
            ("Confirm Password", self.confirm_pass_var, True)
        ]

        for label_text, var, is_password in fields:
            ttk.Label(content_frame, text=f"{label_text}:", font=('Arial', 10)).pack(pady=(5, 0), anchor='w')
            ttk.Entry(content_frame, textvariable=var, show="*" if is_password else "", width=40).pack(pady=(0, 5))

        # Buttons
        ttk.Button(content_frame, text="Sign Up", command=self.sign_up_function).pack(fill='x', pady=10)
        ttk.Button(content_frame, text="Back to Login", command=self.app.show_login_page, style='Secondary.TButton').pack(fill='x', pady=5)
        
    def sign_up_function(self):
        first_name = self.fn_var.get().strip()
        last_name = self.ln_var.get().strip()
        email = self.email_var.get().strip()
        password = self.pass_var.get()
        confirm_password = self.confirm_pass_var.get()

        if not all([first_name, last_name, email, password, confirm_password]):
            messagebox.showerror("Sign Up Failed", "All fields are required.")
            return

        if password != confirm_password:
            messagebox.showerror("Sign Up Failed", "Password and Confirm Password must match.")
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        try:
            cursor.execute('''INSERT INTO Sign_Up (First_Name, Last_Name, Email, Password, Confim_Password) 
                              VALUES (?, ?, ?, ?, ?)''',
                           (first_name, last_name, email, password, confirm_password))
            conn.commit()
            messagebox.showinfo("Sign Up Success", "You have signed up successfully! Please log in.")
            self.app.show_login_page()
        except sqlite3.IntegrityError:
            messagebox.showerror("Sign Up Failed", "Email already registered. Please use a different one.")
        except Exception as e:
            messagebox.showerror("Sign Up Failed", f"An unexpected error occurred: {e}")
        finally:
            conn.close()

class EligibilityPage(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        
        # State variables to store successful donor data for reporting
        self.donor_data = {} 

        # Header Frame
        header_frame = ttk.Frame(self, style='TFrame')
        header_frame.pack(side='top', fill='x')
        ttk.Label(header_frame, text="Blood Donor Eligibility Check", style='Header.TLabel', background=SECONDARY_COLOR, foreground='white').pack(fill='x', ipady=10)

        # Main Content Area
        main_content_frame = ttk.Frame(self)
        main_content_frame.pack(fill='both', expand=True, padx=20, pady=10)

        # Left Column for Input Fields
        input_frame = ttk.Frame(main_content_frame, padding="15", relief='groove')
        input_frame.pack(side='left', fill='both', expand=True, padx=10, pady=10)

        # Right Column for Donor List (Treeview)
        list_frame = ttk.Frame(main_content_frame, padding="15", relief='groove')
        list_frame.pack(side='right', fill='y', padx=10, pady=10)
        
        # --- INPUT WIDGETS ---
        
        self.vars = {
            'firstname': tk.StringVar(), 'lastname': tk.StringVar(), 'bloodgroup': tk.StringVar(), 
            'gender': tk.StringVar(), 'weight': tk.StringVar(), 'age': tk.StringVar(), 
            'Haemoglobin': tk.StringVar(), 'Donation_interval': tk.StringVar(), 
            'Question_one': tk.StringVar(), 'Question_two': tk.StringVar(), 'Question_three': tk.StringVar()
        }

        # Simplified layout loop for fields
        fields = [
            ("First name", 'firstname'), ("Last name", 'lastname'), ("Blood Group", 'bloodgroup'),
            ("Gender (M/F)", 'gender'), ("Weight (Kgs)", 'weight'), ("Age (17-60)", 'age'), 
            ("Haemoglobin (g/dL)", 'Haemoglobin'), ("Donation Interval (Weeks)", 'Donation_interval')
        ]
        
        for i, (label_text, var_key) in enumerate(fields):
            ttk.Label(input_frame, text=label_text).grid(row=i, column=0, padx=5, pady=2, sticky='w')
            ttk.Entry(input_frame, textvariable=self.vars[var_key], width=30).grid(row=i, column=1, padx=5, pady=2, sticky='ew')
            
        # Questions 
        q_fields = [
            ("General health (Good/Bad)?", 'Question_one'), 
            ("Fever in last 3 weeks (Yes/No)?", 'Question_two'), 
            ("Infection symptoms (Yes/No)?", 'Question_three')
        ]

        ttk.Label(input_frame, text="Health Questions:", font=('Arial', 10, 'bold')).grid(row=len(fields), column=0, columnspan=2, pady=(10, 5), sticky='w')
        
        for i, (label_text, var_key) in enumerate(q_fields):
            ttk.Label(input_frame, text=label_text).grid(row=len(fields) + i + 1, column=0, padx=5, pady=2, sticky='w')
            ttk.Entry(input_frame, textvariable=self.vars[var_key], width=30).grid(row=len(fields) + i + 1, column=1, padx=5, pady=2, sticky='ew')
            
        # --- BUTTONS ---
        button_frame = ttk.Frame(input_frame)
        button_frame.grid(row=len(fields) + len(q_fields) + 1, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="Submit Check", command=self.eligibility_submit).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Report", command=self.show_eligibility_report).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Blood Distrbution", command=Blood_Percentage).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Logout", command=self.app.show_login_page, style='Secondary.TButton').pack(side='left', padx=5)
        
        # --- DONOR LIST WIDGET ---
        ttk.Label(list_frame, text="Recent Donors", font=('Arial', 10, 'bold')).pack(pady=(0, 5))
        self.tree = ttk.Treeview(list_frame, height=27, columns=("first", "last", "blood"), show='headings')
        self.tree.heading("first", text="First Name")
        self.tree.column("first", width=100)
        self.tree.heading("last", text="Last Name")
        self.tree.column("last", width=100)
        self.tree.heading("blood", text="Blood Group")
        self.tree.column("blood", width=100)
        self.tree.pack(fill='both', expand=True)

        ttk.Button(list_frame, text="Full Details", command=self.app.show_donors_list, style='Secondary.TButton').pack(pady=5)

        self.read_donors_list()

    def read_donors_list(self):
        """Populates the small Treeview with basic donor data."""
        for row in self.tree.get_children():
            self.tree.delete(row)

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        # Fetch only required columns
        cursor.execute('SELECT First_Name, Last_Name, Blood_Group FROM Donors ORDER BY rowid DESC LIMIT 20')
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def eligibility_submit(self):
        """Checks eligibility and saves data if successful."""
        data = {k: v.get().strip() for k, v in self.vars.items()}
        
        try:
            # Type conversions and basic validation
            data['weight'] = int(data['weight'])
            data['age'] = int(data['age'])
            data['Haemoglobin'] = float(data['Haemoglobin'])
            data['Donation_interval'] = int(data['Donation_interval'])
            
            # Case normalization for questions
            data['Question_one'] = data['Question_one'].lower()
            data['Question_two'] = data['Question_two'].lower()
            data['Question_three'] = data['Question_three'].lower()

        except ValueError:
            messagebox.showerror("Validation Error", "Please ensure Weight, Age, Haemoglobin, and Interval are correct numbers.")
            return
        
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        # Fetch verification values
        cursor.execute("SELECT Min_Weight, Max_Weight, Min_Age, Max_Age, Min_Haemoglobin, Max_Haemoglobin, Min_Donation_Interval, Max_Donation_Interval, Q1, Q2, Q3 FROM Verification")
        values = cursor.fetchone()
        
        if not values:
             messagebox.showerror("System Error", "Verification rules not found in database.")
             conn.close()
             return

        min_w, max_w, min_a, max_a, min_h, max_h, min_di, max_di, q1_val, q2_val, q3_val = values

        is_eligible = (
            min_w <= data['weight'] <= max_w and
            min_a <= data['age'] <= max_a and
            min_h <= data['Haemoglobin'] <= max_h and
            min_di <= data['Donation_interval'] <= max_di and
            q1_val.lower() == data['Question_one'] and
            q2_val.lower() == data['Question_two'] and
            q3_val.lower() == data['Question_three']
        )
        
        if is_eligible:
            messagebox.showinfo("Eligibility Result", "Congratulations, You are Eligible to Donate blood!")
            
            # Save to Donors Table
            try:
                cursor.execute('''INSERT INTO Donors (First_Name, Last_Name, Blood_Group, Age, Weight, Donation_Interval, 
                                 Haemoglobin, Gender, Question_1, Question_2, Question_3)
                                 VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                              (data['firstname'], data['lastname'], data['bloodgroup'], data['age'], 
                               data['weight'], data['Donation_interval'], data['Haemoglobin'], 
                               data['gender'], data['Question_one'], data['Question_two'], data['Question_three']))
                conn.commit()
                self.donor_data = data # Store for report
                self.read_donors_list() # Refresh the list
            except Exception as e:
                messagebox.showerror("Database Error", f"Failed to save donor data: {e}")
        else:
            messagebox.showinfo("Eligibility Result", "Invalid! You are not Eligible to Donate blood.")

        conn.close()

    def show_eligibility_report(self):
        """Displays the report in a new, modern-styled window."""
        if not self.donor_data:
            messagebox.showinfo("Report Error", "Please successfully submit an eligibility check first.")
            return

        report_window = tk.Toplevel(self.master)
        report_window.title("Eligibility Report")
        report_window.geometry("500x700")
        report_window.configure(bg=BG_COLOR)

        # Apply a consistent style to the Toplevel window
        style = ttk.Style(report_window)
        style.theme_use('clam')
        style.configure('ReportHeader.TLabel', font=('Arial', 14, 'bold'), background=PRIMARY_COLOR, foreground='white')
        style.configure('ReportLabel.TLabel', font=('Arial', 10, 'bold'), background=BG_COLOR, foreground=SECONDARY_COLOR)
        style.configure('ReportValue.TLabel', font=('Arial', 10), background=BG_COLOR, foreground=TEXT_COLOR)

        # Header
        ttk.Label(report_window, text="DONOR ELIGIBILITY REPORT", style='ReportHeader.TLabel').pack(fill='x', ipady=10, pady=(0, 10))

        # Content Frame with Padding
        content_frame = ttk.Frame(report_window, padding="20")
        content_frame.pack(fill='both', expand=True)

        # Report Fields (using grid for alignment)
        report_fields = [
            ("Name:", f"{self.donor_data['firstname']} {self.donor_data['lastname']}"),
            ("Age:", self.donor_data['age']),
            ("Gender:", self.donor_data['gender']),
            ("Blood Group:", self.donor_data['bloodgroup']),
            ("Weight (Kgs):", self.donor_data['weight']),
            ("Haemoglobin (g/dL):", self.donor_data['Haemoglobin']),
            ("Donation Interval (Weeks):", self.donor_data['Donation_interval']),
            ("General Health:", self.donor_data['Question_one']),
            ("Fever (3 Weeks):", self.donor_data['Question_two']),
            ("Infection Symptoms:", self.donor_data['Question_three']),
        ]

        for i, (label_text, value) in enumerate(report_fields):
            ttk.Label(content_frame, text=label_text, style='ReportLabel.TLabel').grid(row=i, column=0, padx=5, pady=5, sticky='w')
            ttk.Label(content_frame, text=value, style='ReportValue.TLabel').grid(row=i, column=1, padx=5, pady=5, sticky='w')

        # Footer Button
        ttk.Button(report_window, text="Close Report", command=report_window.destroy, style='Secondary.TButton').pack(pady=10)
        
class DonorsListPage:
    """Class to manage the separate window for the full donors list."""
    def __init__(self, master):
        self.donorslist = tk.Toplevel(master)
        self.donorslist.title("Full Donor's List")
        self.donorslist.geometry("790x600")
        self.donorslist.configure(bg=BG_COLOR)

        # Frame for Treeview and Scrollbars
        frame = ttk.Frame(self.donorslist)
        frame.pack(fill='both', expand=True, padx=10, pady=10)

        # Setup Scrollbars
        vsb = ttk.Scrollbar(frame, orient="vertical")
        hsb = ttk.Scrollbar(frame, orient="horizontal")

        self.tree = ttk.Treeview(frame, 
                                 columns=("first", "last", "blood", "age", "weight", "interval", "haemo", "gender", "q1", "q2", "q3"), 
                                 show='headings', 
                                 yscrollcommand=vsb.set, 
                                 xscrollcommand=hsb.set)

        vsb.config(command=self.tree.yview)
        hsb.config(command=self.tree.xview)

        # Grid layout for scrollbars
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        # Headings and Columns
        columns = [
            ("first", "First Name", 70), ("last", "Last Name", 70), ("blood", "Blood Group", 80),
            ("age", "Age", 60), ("weight", "Weight", 80), ("interval", "Donation Interval", 70),
            ("haemo", "Haemoglobin", 80), ("gender", "Gender", 65), ("q1", "Question 1", 70),
            ("q2", "Question 2", 70), ("q3", "Question 3", 70)
        ]
        
        for i, (id, text, width) in enumerate(columns):
            self.tree.heading(id, text=text)
            self.tree.column(id, minwidth=0, width=width)

        self.load_data()

    def load_data(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM Donors')
        rows = cursor.fetchall()
        conn.close()

        for row in rows:
            self.tree.insert("", tk.END, values=row)

# --- APPLICATION STARTUP ---

if __name__ == '__main__':
    create_db_tables() # Initialize database structure
    root = tk.Tk()
    app = BloodDonationApp(root)
    root.mainloop()