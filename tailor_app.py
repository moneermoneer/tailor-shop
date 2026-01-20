import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import os
import subprocess
from datetime import datetime

# Modern color scheme
COLORS = {
    'primary': '#2563eb',      # Modern blue
    'primary_dark': '#1d4ed8',
    'primary_light': '#3b82f6',
    'secondary': '#64748b',    # Slate gray
    'success': '#10b981',      # Emerald
    'danger': '#ef4444',       # Red
    'warning': '#f59e0b',      # Amber
    'info': '#06b6d4',         # Cyan
    'light': '#f8fafc',        # Very light gray
    'dark': '#1e293b',         # Dark slate
    'gray': '#94a3b8',         # Medium gray
    'white': '#ffffff',
    'background': '#f1f5f9',   # Light background
    'surface': '#ffffff',      # Card/surface color
    'border': '#e2e8f0'        # Light border
}

# ---------- Database ----------
conn = sqlite3.connect("tailor.db")
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS customers (
    phone TEXT PRIMARY KEY,
    name TEXT,
    age INTEGER
)
""")
conn.commit()

# ---------- Functions ----------
def add_customer():
    if name_var.get() == "" or phone_var.get() == "" or age_var.get() == "":
        messagebox.showerror("Error", "All fields are required")
        return
    
    # Check if phone number already exists
    cur.execute("SELECT * FROM customers WHERE phone = ?", (phone_var.get(),))
    existing = cur.fetchone()
    if existing:
        messagebox.showerror("Error", f"Phone number {phone_var.get()} already exists!")
        return

    try:
        cur.execute("INSERT INTO customers (phone, name, age) VALUES (?, ?, ?)",
                    (phone_var.get(), name_var.get(), int(age_var.get())))
        conn.commit()
        clear_fields()
        load_data()
        update_customer_count()
        messagebox.showinfo("Success", "Customer added successfully!")
    except ValueError:
        messagebox.showerror("Error", "Age must be a number!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to add customer: {str(e)}")

def load_data(search_term=""):
    # Clear the treeview
    for item in tree.get_children():
        tree.delete(item)
    
    if search_term:
        # Search only by phone number
        query = "SELECT * FROM customers WHERE phone LIKE ?"
        params = (f"%{search_term}%",)
    else:
        query = "SELECT phone, name, age FROM customers ORDER BY name"
        params = ()
    
    for row in cur.execute(query, params):
        # Format the row for display
        tree.insert("", "end", values=row)

def select_item(event):
    try:
        selected_item = tree.focus()
        if selected_item:
            values = tree.item(selected_item, "values")
            if values:
                phone_var.set(values[0])  # Phone is now first column
                name_var.set(values[1])   # Name is second column
                age_var.set(values[2])    # Age is third column
    except:
        pass

def update_customer():
    if phone_var.get() == "":
        messagebox.showerror("Error", "Please select a customer to update")
        return
    
    try:
        cur.execute("UPDATE customers SET name=?, age=? WHERE phone=?",
                    (name_var.get(), int(age_var.get()), phone_var.get()))
        conn.commit()
        clear_fields()
        load_data()
        update_customer_count()
        messagebox.showinfo("Success", "Customer updated successfully!")
    except ValueError:
        messagebox.showerror("Error", "Age must be a number!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to update customer: {str(e)}")

def delete_customer():
    if phone_var.get() == "":
        messagebox.showerror("Error", "Please select a customer to delete")
        return
    
    # Ask for confirmation
    customer_name = name_var.get()
    customer_phone = phone_var.get()
    response = messagebox.askyesno("Confirm Delete", 
                                   f"Are you sure you want to delete customer:\n\nName: {customer_name}\nPhone: {customer_phone}")
    
    if response:
        cur.execute("DELETE FROM customers WHERE phone=?", (customer_phone,))
        conn.commit()
        clear_fields()
        load_data()
        update_customer_count()
        messagebox.showinfo("Success", "Customer deleted successfully")

def clear_fields():
    phone_var.set("")
    name_var.set("")
    age_var.set("")

def search_customer():
    load_data(search_var.get())

def show_all():
    search_var.set("")
    load_data()

def print_customer():
    # Check if any item is selected
    selected_item = tree.focus()
    if not selected_item:
        messagebox.showerror("Error", 
                            "Please select a customer from the list first.\n\n"
                            "HOW TO PRINT:\n"
                            "1. Click on a customer record in the list below\n"
                            "2. Click the PRINT button")
        return
    
    try:
        values = tree.item(selected_item, "values")
        selected = values
        
        # Create a modern print preview window
        print_window = tk.Toplevel(root)
        print_window.title("Print Customer Details - Perfect Stitch")
        print_window.geometry("500x650")
        print_window.configure(bg=COLORS['background'])
        print_window.resizable(False, False)

        # Modern header
        header_frame = tk.Frame(print_window, bg=COLORS['primary'])
        header_frame.pack(fill="x")

        header_label = tk.Label(header_frame, text="🖨️ PRINT CUSTOMER DETAILS",
                               font=("Arial", 16, "bold"), bg=COLORS['primary'], fg=COLORS['white'])
        header_label.pack(pady=15)

        # Print content frame with modern styling
        content_frame = tk.Frame(print_window, bg=COLORS['surface'], relief="solid", bd=2)
        content_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Shop info
        shop_label = tk.Label(content_frame, text="Perfect Stitch Tailor Shop", 
                             font=("Arial", 12, "bold"), bg="white", fg="#333333")
        shop_label.pack(pady=10)
        
        tk.Label(content_frame, text="123 Fashion Street, City Center", 
                font=("Arial", 10), bg="white", fg="#666666").pack()
        tk.Label(content_frame, text="Phone: (123) 456-7890 | Email: info@perfectstitch.com", 
                font=("Arial", 9), bg="white", fg="#666666").pack(pady=(0, 10))
        
        # Separator
        tk.Frame(content_frame, height=1, bg="#cccccc").pack(fill="x", padx=20, pady=5)
        
        # Customer details
        details_frame = tk.Frame(content_frame, bg="white")
        details_frame.pack(pady=10, padx=20, fill="both")
        
        details = [
            ("PHONE NUMBER:", selected[0]),
            ("NAME:", selected[1]),
            ("AGE:", selected[2]),
            ("REGISTRATION DATE:", datetime.now().strftime("%d-%m-%Y"))
        ]
        
        for i, (label, value) in enumerate(details):
            label_widget = tk.Label(details_frame, text=label, font=("Arial", 11, "bold"), 
                                   bg="white", anchor="w")
            label_widget.grid(row=i, column=0, sticky="w", pady=8)
            
            value_widget = tk.Label(details_frame, text=value, font=("Arial", 11), 
                                   bg="white", anchor="w")
            value_widget.grid(row=i, column=1, sticky="w", pady=8, padx=(10, 0))
        
        # Separator
        tk.Frame(content_frame, height=1, bg="#cccccc").pack(fill="x", padx=20, pady=10)
        
        # Thank you message
        tk.Label(content_frame, text="Thank you for choosing Perfect Stitch Tailor Shop!", 
                font=("Arial", 10, "italic"), bg="white", fg="#666666").pack(pady=5)
        tk.Label(content_frame, text="We promise perfect stitching and timely delivery.", 
                font=("Arial", 9), bg="white", fg="#666666").pack()
        
        # Footer
        tk.Label(content_frame, text="~ This is a computer generated receipt ~", 
                font=("Arial", 8), bg="white", fg="#999999").pack(pady=10)
        
        # Print buttons frame
        button_frame = tk.Frame(print_window, bg="#f0f0f0")
        button_frame.pack(pady=10)
        
        # DIRECT PRINT TO PRINTER function
        def direct_print():
            try:
                # Create HTML content for printing
                html_content = f"""
                <html>
                <head>
                    <title>Customer Details - {selected[1]}</title>
                    <style>
                        body {{ font-family: Arial, sans-serif; margin: 20px; }}
                        .header {{ text-align: center; color: #4a90e2; border-bottom: 2px solid #4a90e2; padding-bottom: 10px; }}
                        .shop-info {{ text-align: center; color: #666; margin: 10px 0; }}
                        .details {{ margin: 20px 0; }}
                        .detail-row {{ margin: 8px 0; }}
                        .label {{ font-weight: bold; }}
                        .footer {{ text-align: center; color: #999; margin-top: 20px; border-top: 1px solid #ccc; padding-top: 10px; }}
                        @media print {{
                            .no-print {{ display: none; }}
                            body {{ margin: 0; }}
                        }}
                    </style>
                </head>
                <body>
                    <div class="header">
                        <h2>PERFECT STITCH TAILOR SHOP</h2>
                        <p>123 Fashion Street, City Center</p>
                        <p>Phone: (123) 456-7890 | Email: info@perfectstitch.com</p>
                    </div>
                    
                    <div class="shop-info">
                        <h3>CUSTOMER DETAILS</h3>
                    </div>
                    
                    <div class="details">
                        <div class="detail-row"><span class="label">PHONE NUMBER:</span> {selected[0]}</div>
                        <div class="detail-row"><span class="label">NAME:</span> {selected[1]}</div>
                        <div class="detail-row"><span class="label">AGE:</span> {selected[2]}</div>
                        <div class="detail-row"><span class="label">REGISTRATION DATE:</span> {datetime.now().strftime("%d-%m-%Y")}</div>
                        <div class="detail-row"><span class="label">PRINTED ON:</span> {datetime.now().strftime("%d-%m-%Y %H:%M:%S")}</div>
                    </div>
                    
                    <div class="footer">
                        <p>Thank you for choosing Perfect Stitch Tailor Shop!</p>
                        <p>We promise perfect stitching and timely delivery.</p>
                        <p>~ This is a computer generated receipt ~</p>
                    </div>
                    
                    <div class="no-print" style="text-align: center; margin-top: 20px;">
                        <button onclick="window.print()">Print Now</button>
                        <button onclick="window.close()">Close</button>
                    </div>
                </body>
                </html>
                """
                
                # Save HTML to a temporary file
                temp_file = "temp_print.html"
                with open(temp_file, "w", encoding="utf-8") as f:
                    f.write(html_content)
                
                # Open in browser and trigger print dialog
                if os.name == 'nt':  # Windows
                    os.startfile(temp_file)
                elif os.name == 'posix':  # Linux/Mac
                    subprocess.call(['open', temp_file] if os.name == 'darwin' else ['xdg-open', temp_file])
                
                messagebox.showinfo("Print", "Print dialog opened in browser.\nPlease use the browser's print function.")
                print_window.destroy()
                
            except Exception as e:
                messagebox.showerror("Print Error", f"Could not open print dialog:\n{str(e)}")
        
        # Print to PDF button
        def print_to_pdf():
            try:
                # Create PDF file
                filename = f"customer_{selected[0]}_{selected[1].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
                c = canvas.Canvas(filename, pagesize=letter)
                width, height = letter
                
                # Title
                c.setFont("Helvetica-Bold", 22)
                c.drawString(100, height - 80, "PERFECT STITCH TAILOR SHOP")
                
                # Shop info
                c.setFont("Helvetica", 10)
                c.drawString(100, height - 110, "123 Fashion Street, City Center")
                c.drawString(100, height - 125, "Phone: (123) 456-7890 | Email: info@perfectstitch.com")
                
                # Line
                c.line(100, height - 135, 500, height - 135)
                
                # Customer details header
                c.setFont("Helvetica-Bold", 14)
                c.drawString(100, height - 160, "CUSTOMER DETAILS")
                
                # Customer details
                c.setFont("Helvetica", 12)
                details = [
                    f"PHONE NUMBER: {selected[0]}",
                    f"NAME: {selected[1]}",
                    f"AGE: {selected[2]}",
                    f"REGISTRATION DATE: {datetime.now().strftime('%d-%m-%Y')}",
                    f"PRINTED ON: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}"
                ]
                
                y_position = height - 190
                for detail in details:
                    c.drawString(100, y_position, detail)
                    y_position -= 25
                
                # Footer
                c.line(100, y_position - 10, 500, y_position - 10)
                c.setFont("Helvetica-Oblique", 10)
                c.drawString(100, y_position - 30, "Thank you for choosing Perfect Stitch Tailor Shop!")
                c.drawString(100, y_position - 45, "We promise perfect stitching and timely delivery.")
                
                c.setFont("Helvetica", 8)
                c.drawString(200, y_position - 65, "~ This is a computer generated receipt ~")
                
                c.save()
                
                messagebox.showinfo("Print Successful", 
                                   f"Customer details saved as PDF:\n{filename}\n\nFile saved in: {os.getcwd()}")
                print_window.destroy()
                
            except Exception as e:
                messagebox.showerror("PDF Error", f"Could not create PDF:\n{str(e)}")
        
        # Simple print to text file
        def print_to_file():
            try:
                filename = f"customer_{selected[0]}_{selected[1].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.txt"
                
                with open(filename, 'w') as f:
                    f.write("=" * 50 + "\n")
                    f.write("       PERFECT STITCH TAILOR SHOP\n")
                    f.write("=" * 50 + "\n")
                    f.write("123 Fashion Street, City Center\n")
                    f.write("Phone: (123) 456-7890\n")
                    f.write("Email: info@perfectstitch.com\n")
                    f.write("-" * 50 + "\n")
                    f.write("CUSTOMER DETAILS\n")
                    f.write("-" * 50 + "\n")
                    f.write(f"PHONE NUMBER: {selected[0]}\n")
                    f.write(f"NAME: {selected[1]}\n")
                    f.write(f"AGE: {selected[2]}\n")
                    f.write(f"REGISTRATION DATE: {datetime.now().strftime('%d-%m-%Y')}\n")
                    f.write(f"PRINTED ON: {datetime.now().strftime('%d-%m-%Y %H:%M:%S')}\n")
                    f.write("-" * 50 + "\n")
                    f.write("Thank you for choosing our services!\n")
                    f.write("We promise perfect stitching and timely delivery.\n")
                    f.write("=" * 50 + "\n")
                
                messagebox.showinfo("Print Successful", 
                                   f"Customer details saved as text file:\n{filename}\n\nYou can print this file from any text editor.")
                print_window.destroy()
                
            except Exception as e:
                messagebox.showerror("File Error", f"Could not create file:\n{str(e)}")
        
        # Add print buttons
        direct_print_button = tk.Button(button_frame, text="🖨️ Print Now", command=direct_print,
                                      bg="#dc3545", fg="white", font=("Arial", 10, "bold"), 
                                      width=15, relief="raised", bd=2, padx=10, pady=5)
        direct_print_button.grid(row=0, column=0, padx=5, pady=5)
        
        pdf_button = tk.Button(button_frame, text="💾 Save as PDF", command=print_to_pdf,
                              bg="#28a745", fg="white", font=("Arial", 10, "bold"), 
                              width=15, relief="raised", bd=2, padx=10, pady=5)
        pdf_button.grid(row=0, column=1, padx=5, pady=5)
        
        file_button = tk.Button(button_frame, text="📝 Save as Text", command=print_to_file,
                               bg="#17a2b8", fg="white", font=("Arial", 10, "bold"), 
                               width=15, relief="raised", bd=2, padx=10, pady=5)
        file_button.grid(row=1, column=0, padx=5, pady=5)
        
        close_button = tk.Button(button_frame, text="❌ Close", command=print_window.destroy,
                                bg="#6c757d", fg="white", font=("Arial", 10, "bold"), 
                                width=15, relief="raised", bd=2, padx=10, pady=5)
        close_button.grid(row=1, column=1, padx=5, pady=5)
        
    except Exception as e:
        messagebox.showerror("Error", f"An error occurred: {str(e)}")

# ---------- UI ----------
root = tk.Tk()
root.title("Perfect Stitch - Tailor Shop Management System")
root.geometry("1100x750")
root.configure(bg=COLORS['background'])

# Set modern theme
style = ttk.Style()
style.theme_use('clam')

# Variables
phone_var = tk.StringVar()
name_var = tk.StringVar()
age_var = tk.StringVar()
search_var = tk.StringVar()

# Main frame
main_frame = tk.Frame(root, bg=COLORS['background'])
main_frame.pack(pady=20, padx=20, fill="both", expand=True)

# Header - Modern gradient-style header
header_frame = tk.Frame(main_frame, bg=COLORS['primary'], relief="raised", bd=2)
header_frame.pack(fill="x", pady=(0, 10))

# Header content frame for better centering
header_content = tk.Frame(header_frame, bg=COLORS['primary'])
header_content.pack(pady=20, padx=20)

# Shop icon and title
icon_label = tk.Label(header_content, text="✂️", font=("Arial", 28), bg=COLORS['primary'], fg=COLORS['white'])
icon_label.pack(side="left", padx=(0, 15))

title_frame = tk.Frame(header_content, bg=COLORS['primary'])
title_frame.pack(side="left")

header_title = tk.Label(title_frame, text="PERFECT STITCH", font=("Arial", 22, "bold"),
                       bg=COLORS['primary'], fg=COLORS['white'])
header_title.pack(anchor="w")

header_subtitle = tk.Label(title_frame, text="Tailor Shop Management System",
                          font=("Arial", 12), bg=COLORS['primary'], fg=COLORS['light'])
header_subtitle.pack(anchor="w")

# Version info on the right
version_label = tk.Label(header_content, text="v3.0", font=("Arial", 10, "bold"),
                        bg=COLORS['primary'], fg=COLORS['light'])
version_label.pack(side="right")

# Input frame - Modern card-style design
input_frame = tk.Frame(main_frame, bg=COLORS['surface'], relief="solid", bd=1)
input_frame.pack(pady=15, padx=10, fill="x")

# Title for input section with modern styling
title_frame = tk.Frame(input_frame, bg=COLORS['primary'])
title_frame.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 15))

tk.Label(title_frame, text="👤 CUSTOMER INFORMATION", font=("Arial", 14, "bold"),
         bg=COLORS['primary'], fg=COLORS['white']).pack(pady=8, padx=15)

# Input fields with modern styling - CHANGED ORDER: Phone first
# Phone Number field
tk.Label(input_frame, text="Phone Number*:", font=("Arial", 12, "bold"),
         bg=COLORS['surface'], fg=COLORS['dark']).grid(row=1, column=0, sticky="w", pady=8, padx=15)
phone_entry = tk.Entry(input_frame, textvariable=phone_var, font=("Arial", 12), width=45,
                      relief="solid", bd=2, highlightbackground=COLORS['border'],
                      highlightcolor=COLORS['primary'], highlightthickness=1)
phone_entry.grid(row=1, column=1, pady=8, padx=(5, 15), sticky="ew")

# Name field
tk.Label(input_frame, text="Full Name:", font=("Arial", 12, "bold"),
         bg=COLORS['surface'], fg=COLORS['dark']).grid(row=2, column=0, sticky="w", pady=8, padx=15)
name_entry = tk.Entry(input_frame, textvariable=name_var, font=("Arial", 12), width=45,
                     relief="solid", bd=2, highlightbackground=COLORS['border'],
                     highlightcolor=COLORS['primary'], highlightthickness=1)
name_entry.grid(row=2, column=1, pady=8, padx=(5, 15), sticky="ew")

# Age field
tk.Label(input_frame, text="Age:", font=("Arial", 12, "bold"),
         bg=COLORS['surface'], fg=COLORS['dark']).grid(row=3, column=0, sticky="w", pady=8, padx=15)
age_entry = tk.Entry(input_frame, textvariable=age_var, font=("Arial", 12), width=45,
                    relief="solid", bd=2, highlightbackground=COLORS['border'],
                    highlightcolor=COLORS['primary'], highlightthickness=1)
age_entry.grid(row=3, column=1, pady=8, padx=(5, 15), sticky="ew")

# Search section separator
tk.Frame(input_frame, height=1, bg=COLORS['border']).grid(row=4, column=0, columnspan=3, sticky="ew", pady=15, padx=15)

# Search by Phone Only
tk.Label(input_frame, text="🔍 Search by Phone:", font=("Arial", 12, "bold"),
         bg=COLORS['surface'], fg=COLORS['dark']).grid(row=5, column=0, sticky="w", pady=8, padx=15)
search_entry = tk.Entry(input_frame, textvariable=search_var, font=("Arial", 12), width=45,
                       relief="solid", bd=2, highlightbackground=COLORS['border'],
                       highlightcolor=COLORS['primary'], highlightthickness=1)
search_entry.grid(row=5, column=1, pady=8, padx=(5, 15), sticky="ew")
search_entry.bind('<Return>', lambda event: search_customer())  # Search on Enter key

# Configure column weights for proper expansion
input_frame.grid_columnconfigure(1, weight=1)

# Button frame
button_frame = tk.Frame(main_frame, bg="#f0f0f0")
button_frame.pack(pady=15)

# Buttons with icons
add_button = tk.Button(button_frame, text="➕ Add Customer", command=add_customer, 
                       bg="#28a745", fg="white", font=("Arial", 11, "bold"), 
                       width=12, height=1, relief="raised", bd=2, cursor="hand2")
add_button.grid(row=0, column=0, padx=5, pady=5)

update_button = tk.Button(button_frame, text="✏️ Update Customer", command=update_customer, 
                          bg="#007bff", fg="white", font=("Arial", 11, "bold"), 
                          width=12, height=1, relief="raised", bd=2, cursor="hand2")
update_button.grid(row=0, column=1, padx=5, pady=5)

delete_button = tk.Button(button_frame, text="🗑️ Delete Customer", command=delete_customer, 
                          bg="#dc3545", fg="white", font=("Arial", 11, "bold"), 
                          width=12, height=1, relief="raised", bd=2, cursor="hand2")
delete_button.grid(row=0, column=2, padx=5, pady=5)

search_button = tk.Button(button_frame, text="🔍 Search", command=search_customer, 
                          bg="#17a2b8", fg="white", font=("Arial", 11, "bold"), 
                          width=12, height=1, relief="raised", bd=2, cursor="hand2")
search_button.grid(row=0, column=3, padx=5, pady=5)

show_all_button = tk.Button(button_frame, text="📋 Show All", command=show_all, 
                            bg="#6c757d", fg="white", font=("Arial", 11, "bold"), 
                            width=18, height=1, relief="raised", bd=2, cursor="hand2")
show_all_button.grid(row=0, column=4, padx=5, pady=5)

print_button = tk.Button(button_frame, text="🖨️ Print Details", command=print_customer, 
                         bg="#ffc107", fg="black", font=("Arial", 11, "bold"), 
                         width=12, height=1, relief="raised", bd=2, cursor="hand2")
print_button.grid(row=0, column=5, padx=5, pady=5)

# List frame - Modern card-style design
list_frame = tk.Frame(main_frame, bg=COLORS['surface'], relief="solid", bd=1)
list_frame.pack(pady=10, fill="both", expand=True)

# List header with modern styling
list_header = tk.Frame(list_frame, bg=COLORS['primary'])
list_header.pack(fill="x")

tk.Label(list_header, text="📋 CUSTOMER DATABASE", font=("Arial", 14, "bold"),
         bg=COLORS['primary'], fg=COLORS['white']).pack(side="left", pady=10, padx=15)

# Status label with modern styling
status_label = tk.Label(list_header, text="📊 Sorted by Name | 🔑 Phone = Primary Key",
                       font=("Arial", 10), bg=COLORS['primary'], fg=COLORS['light'])
status_label.pack(side="right", padx=15)

# Treeview container with modern styling
tree_container = tk.Frame(list_frame, bg=COLORS['surface'])
tree_container.pack(pady=10, padx=15, fill="both", expand=True)

# Modern scrollbars
scrollbar_y = ttk.Scrollbar(tree_container)
scrollbar_y.pack(side="right", fill="y")

scrollbar_x = ttk.Scrollbar(tree_container, orient="horizontal")
scrollbar_x.pack(side="bottom", fill="x")

# Treeview - CHANGED COLUMNS: Phone first
tree = ttk.Treeview(tree_container,
                    columns=("Phone", "Name", "Age"),
                    show="headings",
                    yscrollcommand=scrollbar_y.set,
                    xscrollcommand=scrollbar_x.set,
                    selectmode="browse")

# Define column headings with modern styling
tree.heading("Phone", text="📞 Phone Number*", anchor="w")
tree.heading("Name", text="👤 Full Name", anchor="w")
tree.heading("Age", text="🎂 Age", anchor="w")

# Define column widths
tree.column("Phone", width=180, minwidth=140)
tree.column("Name", width=250, minwidth=200)
tree.column("Age", width=100, minwidth=80)

# Pack treeview
tree.pack(fill="both", expand=True)

# Configure scrollbars
scrollbar_y.config(command=tree.yview)
scrollbar_x.config(command=tree.xview)

# Bind selection event
tree.bind("<<TreeviewSelect>>", select_item)

# Modern treeview styling with alternating row colors
style.configure("Treeview",
                background=COLORS['surface'],
                foreground=COLORS['dark'],
                rowheight=28,
                fieldbackground=COLORS['surface'],
                borderwidth=0,
                font=("Arial", 11))

style.configure("Treeview.Heading",
                background=COLORS['gray'],
                foreground=COLORS['dark'],
                font=("Arial", 11, "bold"),
                borderwidth=0,
                relief="flat")

style.map('Treeview',
          background=[('selected', COLORS['primary'])],
          foreground=[('selected', COLORS['white'])])

# Add alternating row colors
def alternate_row_colors():
    for i, item in enumerate(tree.get_children()):
        if i % 2 == 0:
            tree.item(item, tags=('even',))
        else:
            tree.item(item, tags=('odd',))

    style.configure("Treeview",
                    background=[('even', COLORS['surface']),
                               ('odd', COLORS['light'])])

# Apply alternating colors after loading data
def load_data_with_styling(search_term=""):
    # Clear the treeview
    for item in tree.get_children():
        tree.delete(item)

    if search_term:
        # Search only by phone number
        query = "SELECT * FROM customers WHERE phone LIKE ?"
        params = (f"%{search_term}%",)
    else:
        query = "SELECT phone, name, age FROM customers ORDER BY name"
        params = ()

    for row in cur.execute(query, params):
        # Format the row for display
        tree.insert("", "end", values=row)

    # Apply alternating row colors
    alternate_row_colors()

# Override the original load_data function
def load_data(search_term=""):
    load_data_with_styling(search_term)

# Footer
footer_frame = tk.Frame(main_frame, bg="#f0f0f0")
footer_frame.pack(pady=10)

tk.Label(footer_frame, text="Perfect Stitch Tailor Shop Management System v2.0", 
         font=("Arial", 9), bg="#f0f0f0", fg="#666666").pack()
tk.Label(footer_frame, text="Phone number is the primary key | * = Required field", 
         font=("Arial", 8), bg="#f0f0f0", fg="#999999", padx=10, pady=2).pack(pady=2)

# Function to update customer count
def update_customer_count():
    cur.execute("SELECT COUNT(*) FROM customers")
    count = cur.fetchone()[0]
    # Update the footer label
    for widget in footer_frame.winfo_children():
        if "Total Customers:" in str(widget.cget("text")):
            widget.destroy()
    
    tk.Label(footer_frame, text=f"Total Customers: {count}", font=("Arial", 9), 
             bg="#f0f0f0", fg="#666666", relief="solid", bd=1, padx=10, pady=2).pack(pady=5)

# Clear button
clear_button = tk.Button(footer_frame, text="🧹 Clear Fields", command=clear_fields,
                         bg="#6c757d", fg="white", font=("Arial", 9, "bold"), 
                         width=10, relief="raised", bd=1, padx=5, pady=2)
clear_button.pack(pady=5)

# Load initial data
load_data()
update_customer_count()

# Focus on phone field by default
phone_entry.focus_set()

# Start the main event loop
root.mainloop()

# Close database connection when app closes
conn.close()