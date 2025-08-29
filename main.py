# /// script
# requires-python = ">=3.13"
# dependencies = [
#     "pillow",
#     "ttkbootstrap",
# ]
# ///

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import ttkbootstrap as tb
import json
import os
import shutil
from PIL import Image, ImageTk

def center_window(win, width: int, height: int) -> None:
    win.update_idletasks()
    screen_w = win.winfo_screenwidth()
    screen_h = win.winfo_screenheight()
    x = int((screen_w - width) / 2)
    y = int((screen_h - height) / 2.5)
    win.geometry(f"{width}x{height}+{x}+{y}")

if os.path.exists("users.json"):
    with open("users.json", "r") as f:
        ALLOWED_USERS = json.load(f)
else:
    ALLOWED_USERS = {
        "admin": "admin123"  # Default admin account
    }
    with open("users.json", "w") as f:
        json.dump(ALLOWED_USERS, f)

class PesananApp(tk.Toplevel):
    def __init__(self, parent, menu_list):
        super().__init__(parent)
        self.parent = parent
        self.menu_list = menu_list
        self.title("Pesanan Baru")
        self.resizable(False, False)
        center_window(self, 350, 350)  # Increased height for drink options

        self.frame = ttk.Frame(self, padding=5)
        self.frame.pack(fill="both", expand=True)

        ttk.Label(self.frame, text="Input Pesanan", style="Title.TLabel").pack(pady=(0, 10))

        # Menu selection
        ttk.Label(self.frame, text="Nama Menu").pack(anchor="w")
        self.menu_var = tk.StringVar()
        self.menu_combo = ttk.Combobox(self.frame, textvariable=self.menu_var, values=self.menu_list, state="readonly")
        self.menu_combo.pack(fill="x", pady=(0, 8))
        if self.menu_list:
            self.menu_combo.set(self.menu_list[0])
        else:
            self.menu_combo.set("")

        # Quantity
        ttk.Label(self.frame, text="Jumlah").pack(anchor="w")
        self.jumlah_var = tk.StringVar()
        self.jumlah_entry = ttk.Entry(self.frame, textvariable=self.jumlah_var)
        self.jumlah_entry.pack(fill="x", pady=(0, 12))

        # Drink options
        ttk.Label(self.frame, text="Pilih Minuman:").pack(anchor="w")
        self.minum_var = tk.StringVar(value="none")
        
        drinks_frame = ttk.LabelFrame(self.frame, text="Minuman", padding=(10, 5))
        drinks_frame.pack(fill="x", pady=(0, 12))

        # Dictionary of drinks and their prices
        self.drinks = {
            "none": ("Tanpa Minuman", 0),
            "es_teh": ("Es Teh", 3000),
            "es_jeruk": ("Es Jeruk", 4000),
            "teh_hangat": ("Teh Hangat", 2500),
            "jeruk_hangat": ("Jeruk Hangat", 3500),
            "kopi": ("Kopi", 4000)
        }

        # Create radio buttons for each drink option
        for value, (text, price) in self.drinks.items():
            ttk.Radiobutton(
                drinks_frame,
                text=f"{text} " + (f"(Rp {price:,})" if price > 0 else ""),
                variable=self.minum_var,
                value=value
            ).pack(anchor="w", pady=2)

        # Buttons
        button_frame = ttk.Frame(self.frame)
        button_frame.pack(fill="x", pady=(8, 0))
        
        self.simpan_btn = ttk.Button(button_frame, text="Simpan", command=self.simpan_pesanan)
        self.simpan_btn.pack(side="left", padx=(0, 5), expand=True)
        
        self.batal_btn = ttk.Button(button_frame, text="Batal", command=self.destroy)
        self.batal_btn.pack(side="left", expand=True)

    def simpan_pesanan(self):
        menu = self.menu_var.get().strip()
        try:
            jumlah = int(self.jumlah_var.get())
        except ValueError:
            messagebox.showerror("Error", "Jumlah harus berupa angka.")
            return
        
        if not menu or jumlah <= 0:
            messagebox.showwarning("Peringatan", "Nama menu dan jumlah wajib diisi.")
            return

        # Get menu price from parent's menu_list
        menu_item = next((item for item in self.parent.menu_list if item["nama"] == menu), None)
        if not menu_item:
            messagebox.showerror("Error", "Menu tidak ditemukan.")
            return

        harga_per_item = menu_item["harga"]
        subtotal = harga_per_item * jumlah

        # Add drink if selected
        selected_drink = self.minum_var.get()
        drink_name, drink_price = self.drinks[selected_drink]
        
        if selected_drink != "none":
            # Add drink as separate order
            self.parent.orders.append({
                "menu": drink_name,
                "jumlah": 1,
                "harga": drink_price,
                "subtotal": drink_price
            })
            subtotal += drink_price

        # Add main menu order
        pesanan = {
            "menu": menu,
            "jumlah": jumlah,
            "harga": harga_per_item,
            "subtotal": subtotal - drink_price  # Subtract drink price from subtotal
        }
        self.parent.orders.append(pesanan)
        
        pesan = f"Pesanan '{menu}' sejumlah {jumlah}"
        if selected_drink != "none":
            pesan += f" dengan {drink_name}"
        pesan += " berhasil disimpan."
        
        messagebox.showinfo("Sukses", pesan)
        self.destroy()
        self.parent._update_order_tree()

class LoginApp(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Login - Warung Bakso")
        self.resizable(False, False)
        center_window(self, 400, 550)
        
        # Initialize variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()
        self.login_attempts = 0
        self.show_password = False
        
        # Initialize menu_images dictionary
        self.menu_images = {}
        
        # Initialize menu list
        self.menu_list = [
            {
                "nama": "Bakso Biasa",
                "harga": 15000,
                "image": "bakso_biasa.jpg",
                "deskripsi": "Bakso daging sapi pilihan dengan kuah kaldu"
            },
            {
                "nama": "Bakso Urat",
                "harga": 20000,
                "image": "bakso_urat.jpg",
                "deskripsi": "Bakso dengan tambahan urat sapi yang kenyal"
            },
            {
                "nama": "Bakso Telur",
                "harga": 18000,
                "image": "bakso_telur.jpg",
                "deskripsi": "Bakso dengan isi telur puyuh special"
            },
            {
                "nama": "Mie Ayam",
                "harga": 12000,
                "image": "mie_ayam.jpg",
                "deskripsi": "Mie ayam dengan topping ayam cincang"
            }
        ]
        
        # Initialize orders list
        self.orders = []
        
        # Initialize riwayat pesanan
        self.riwayat_pesanan = []
        
        # Load menu from JSON if exists
        if os.path.exists("menu.json"):
            with open("menu.json", "r") as f:
                self.menu_list = json.load(f)
        else:
            # Save default menu to JSON
            with open("menu.json", "w") as f:
                json.dump(self.menu_list, f, indent=2)
        
        # Configure styles
        style = ttk.Style()
        style.configure("MenuName.TLabel", 
                       font=("Helvetica", 12, "bold"),
                       padding=2)
        style.configure("MenuPrice.TLabel",
                       font=("Helvetica", 10),
                       foreground="#27ae60",
                       padding=2)
        style.configure("MenuDesc.TLabel",
                       font=("Helvetica", 9),
                       foreground="#666666",
                       padding=2)
        
        self._build_ui()

    def attempt_login(self):
        """Handle login attempt"""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            messagebox.showwarning("Peringatan", "Username dan password wajib diisi.")
            return

        if username in ALLOWED_USERS and ALLOWED_USERS[username] == password:
            self.login_attempts = 0  # Reset counter on successful login
            self._open_dashboard(username)
        else:
            self.login_attempts += 1
            remaining = 3 - self.login_attempts
            
            if self.login_attempts >= 3:
                messagebox.showerror("Login Gagal", "Anda telah mencoba login 3 kali.\nAplikasi akan ditutup.")
                self.quit()
            else:
                messagebox.showerror("Login Gagal", 
                    f"Username atau password salah.\nSisa percobaan: {remaining}x")
            
            self.password_var.set("")  # Clear password field
            self.password_entry.focus()  # Set focus to password field
            if username not in ALLOWED_USERS:
                self.username_var.set("")  # Clear username field
                self.username_entry.select_range(0, tk.END)  # Select username for easy re-entry
                messagebox.showerror("Login Gagal", "Username tidak terdaftar.")

    def _build_ui(self):
        container = ttk.Frame(self, padding=30)
        container.pack(fill="both", expand=True)
        
        # Header
        header_frame = ttk.Frame(container)
        header_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(
            header_frame,
            font=("Helvetica", 25, "italic"),
            text="Login untuk mengakses Warung Bakso",
            style="Title.TLabel"
        ).pack()
        
        # Login form
        form_frame = ttk.Frame(container)
        form_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(form_frame, text="Username:").pack(anchor="w")
        self.username_entry = ttk.Entry(
            form_frame,
            textvariable=self.username_var
        )
        self.username_entry.pack(fill="x", pady=(0, 10))
        
        ttk.Label(form_frame, text="Password:").pack(anchor="w")
        self.password_entry = ttk.Entry(
            form_frame,
            textvariable=self.password_var,
            show="*"
        )
        self.password_entry.pack(fill="x", pady=(0, 5))
        
        # Show/Hide password
        show_pass = ttk.Checkbutton(
            form_frame,
            text="Show password",
            command=self._toggle_password
        )
        show_pass.pack(anchor="w", pady=(0, 10))
        
        # Login button
        ttk.Button(
            form_frame,
            text="Login",
            style="Primary.TButton",
            command=self.attempt_login
        ).pack(fill="x", pady=(10, 0))
        
        # Register button for new users
        ttk.Button(
            form_frame,
            text="Register New User",
            command=self._show_register
        ).pack(fill="x", pady=(10, 0))
        
        self.bind("<Return>", lambda e: self.attempt_login())

        #nama Ownernya
        ttk.Label(container,
                  text="Nama Owner: Arzu"
        ).pack(anchor="w", pady=(15, 0),side="bottom")

    def _toggle_password(self):
        """Toggle password visibility"""
        self.show_password = not self.show_password
        self.password_entry.configure(
            show="" if self.show_password else "*"
        )

    def _show_register(self):
        register = tk.Toplevel(self)
        register.title("Register New User")
        register.geometry("300x250")
        center_window(register, 300, 250)
        
        container = ttk.Frame(register, padding=20)
        container.pack(fill="both", expand=True)
        
        label_username = ttk.Label(
            container,
            text="Username:"
        )
        label_username.pack(anchor="w")
        username = ttk.Entry(container)
        username.pack(fill="x", pady=(0, 10))
        
        ttk.Label(
            container,
            text="Password:"
        ).pack(anchor="w")
        password = ttk.Entry(container, show="*")
        password.pack(fill="x", pady=(0, 10))
        
        ttk.Label(
            container,
            text="Confirm Password:"
        ).pack(anchor="w")
        confirm = ttk.Entry(container, show="*")
        confirm.pack(fill="x", pady=(0, 10))
        
        def save_user():
            user = username.get().strip()
            pwd = password.get()
            conf = confirm.get()
            
            if not user or not pwd or not conf:
                messagebox.showwarning(
                    "Error",
                    "Semua field harus diisi!"
                )
                return
                
            if pwd != conf:
                messagebox.showerror(
                    "Error",
                    "Password tidak cocok!"
                )
                return
                
            if user in ALLOWED_USERS:
                messagebox.showerror(
                    "Error",
                    "Username sudah digunakan!"
                )
                return
            
            # Don't allow registering as admin
            if user.lower() == "admin":
                messagebox.showerror(
                    "Error",
                    "Username tidak diperbolehkan!"
                )
                return
                
            ALLOWED_USERS[user] = pwd
            with open("users.json", "w") as f:
                json.dump(ALLOWED_USERS, f)
                
            messagebox.showinfo(
                "Sukses",
                "Registrasi berhasil!\nSilakan login dengan akun baru Anda."
            )
            register.destroy()
        
        ttk.Button(
            container,
            text="Register",
            command=save_user
        ).pack(fill="x", pady=(10, 0))

    def _open_dashboard(self, username):
        self.withdraw()
        dash = tk.Toplevel(self)
        dash.title("Dashboard - Warung Bakso")
        dash.geometry("900x650")
        
        container = ttk.Frame(dash)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header dengan sambutan
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        ttk.Label(
            header, 
            text=f"Selamat datang, {username}!", 
            font=("Helvetica", 16, "bold")
        ).pack()

        # Menu Frame
        menu_container = ttk.Frame(container)
        menu_container.pack(fill="both", expand=True, pady=(0, 20))
        
        ttk.Label(
            menu_container,
            text="Menu Tersedia",
            font=("Helvetica", 14, "bold")
        ).pack(pady=(0, 10))

        # Create canvas for scrolling
        canvas = tk.Canvas(menu_container, height=200)
        scrollbar = ttk.Scrollbar(menu_container, orient="horizontal", command=canvas.xview)
        scrollbar.pack(side="bottom", fill="x")
        canvas.pack(fill="x", expand=True)
        canvas.configure(xscrollcommand=scrollbar.set)

        # Frame untuk menu items
        menu_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=menu_frame, anchor="nw")
        # Load and display menu items
        for menu in self.menu_list:
            item_frame = ttk.Frame(menu_frame, padding=5)
            item_frame.pack(side="left", padx=10, pady=5)

            try:
                image_path = os.path.join("images", menu["image"])
                if not os.path.exists(image_path):
                    raise FileNotFoundError(f"Image not found: {image_path}")
                    
                img = Image.open(image_path)
                img = img.resize((120, 120), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.menu_images[menu["nama"]] = photo
                
                # Use tk.Label for images instead of ttk.Label
                img_label = tk.Label(
                    item_frame,
                    image=photo,
                    bd=2,
                    relief="solid",
                    background="#ffffff",
                    cursor="hand2"
                )
                img_label.pack(padx=5, pady=5)
                
                # Menu details with ttkbootstrap styles
                details_frame = ttk.Frame(item_frame)
                details_frame.pack(fill="x", padx=5)
                
                # Menu name with primary color
                name_label = ttk.Label(
                    details_frame,
                    text=menu["nama"],
                    bootstyle="primary",
                    font=("Helvetica", 12, "bold")
                )
                name_label.pack(fill="x", anchor="center")
                
                # Price with success color
                price_label = ttk.Label(
                    details_frame,
                    text=f"Rp {menu['harga']:,}",
                    bootstyle="success",
                    font=("Helvetica", 10)
                )
                price_label.pack(fill="x", anchor="center")
                
                # Description with secondary color
                if "deskripsi" in menu and menu["deskripsi"]:
                    desc_label = ttk.Label(
                        details_frame,
                        text=menu["deskripsi"],
                        bootstyle="secondary",
                        font=("Helvetica", 9),
                        wraplength=150
                    )
                    desc_label.pack(fill="x", anchor="center", pady=(2, 0))
            
                # Hover effects
                def on_enter(e, label=img_label):
                    label.configure(
                        background="#e1e1e1",
                        bd=3,
                        relief="raised"
                    )
                
                def on_leave(e, label=img_label):
                    label.configure(
                        background="#ffffff",
                        bd=2,
                        relief="solid"
                    )
                
                img_label.bind("<Enter>", on_enter)
                img_label.bind("<Leave>", on_leave)
                img_label.bind("<Button-1>", lambda e, m=menu: self._pilih_menu(m))

            except Exception as e:
                print(f"Error loading image for {menu['nama']}: {e}")
                error_label = ttk.Label(
                    item_frame,
                    text=f"Image not found\n{menu['nama']}",
                    bootstyle="danger",
                    font=("Helvetica", 10)
                )
                error_label.pack(pady=20)

        # Update scroll region
        menu_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # Order Frame
        order_frame = ttk.LabelFrame(container, text="Order")
        order_frame.pack(fill="both", expand=True)

        self.order_tree = ttk.Treeview(
            order_frame,
            columns=("menu", "jumlah", "harga", "subtotal"),
            show="headings",
            height=8
        )
        self.order_tree.heading("menu", text="Menu")
        self.order_tree.heading("jumlah", text="Jumlah")
        self.order_tree.heading("harga", text="Harga")
        self.order_tree.heading("subtotal", text="Subtotal")
        self.order_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Total Frame
        total_frame = ttk.Frame(order_frame)
        total_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.total_var = tk.StringVar(value="Rp 0")
        ttk.Label(
            total_frame,
            text="Total:",
            font=("Helvetica", 12, "bold")
        ).pack(side="left")
        ttk.Label(
            total_frame,
            textvariable=self.total_var,
            font=("Helvetica", 12, "bold")
        ).pack(side="left", padx=(5, 0))

        # Buttons Frame
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill="x", pady=(20, 0))

        self.pesanan_btn = ttk.Button(
            buttons_frame,
            text="Pesanan Baru",
            command=self._open_pesanan_window
        )
        self.pesanan_btn.pack(side="left", padx=(0, 5))

        self.riwayat_btn = ttk.Button(
            buttons_frame,
            text="Riwayat Pesanan",
            command=self._tampilkan_riwayat_pesanan
        )
        self.riwayat_btn.pack(side="left", padx=5)

        self.print_btn = ttk.Button(
            buttons_frame,
            text="Print Struk",
            command=self._print_struk
        )
        self.print_btn.pack(side="left", padx=5)

        self.logout_btn = ttk.Button(
            buttons_frame,
            text="Logout",
            command=self._logout
        )
        self.logout_btn.pack(side="right")

        # Only show product management for admin
        if username == "admin":
            product_btn = ttk.Button(
                buttons_frame,
                text="Manajemen Produk",
                command=lambda: ProductManager(dash)
            )
            product_btn.pack(side="left", padx=5)

        # Bindings
        # self.order_tree.bind("<Double-1>", self._remove_from_order)
        # dash.bind("<F5>", self._refresh_menu)
        # dash.bind("<Control-q>", lambda e: self._logout())

        # Initialize data
        self._refresh_menu()
        self._update_order_tree()

        print("Dashboard berhasil dibuat.")
        self.withdraw()

    def _logout(self):
        if messagebox.askyesno("Logout", "Anda yakin ingin logout?"):
            self.orders = []  # Clear orders
            self.deiconify()  # Show login window
            self._reset_form()

    def _tampilkan_riwayat_pesanan(self):
        riwayat_window = tk.Toplevel(self)
        riwayat_window.title("Riwayat Pesanan")
        riwayat_window.geometry("600x400")
        center_window(riwayat_window, 600, 400)

        # Create main container
        container = ttk.Frame(riwayat_window)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Add Treeview
        tree = ttk.Treeview(
            container,
            columns=("tanggal", "menu", "jumlah", "total"),
            show="headings",
            height=15
        )
        tree.heading("tanggal", text="Tanggal")
        tree.heading("menu", text="Menu")
        tree.heading("jumlah", text="Jumlah")
        tree.heading("total", text="Total")
        tree.pack(fill="both", expand=True, pady=(0, 10))

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        # Add Hapus Riwayat button
        hapus_btn = ttk.Button(
            button_frame,
            text="Hapus Semua Riwayat",
            command=lambda: self._hapus_riwayat(tree)
        )
        hapus_btn.pack(side="right")

        # Load and display riwayat
        if os.path.exists("riwayat.json"):
            with open("riwayat.json", "r") as f:
                self.riwayat_pesanan = json.load(f)
        
        for pesanan in self.riwayat_pesanan:
            tree.insert("", "end", values=(
                pesanan["tanggal"],
                pesanan["menu"],
                pesanan["jumlah"],
                f"Rp {pesanan['total']:,}"
            ))

    def _hapus_riwayat(self, tree):
        if not messagebox.askyesno("Konfirmasi", "Anda yakin ingin menghapus semua riwayat?"):
            return

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Clear riwayat list
        self.riwayat_pesanan = []

        # Save empty riwayat to JSON
        with open("riwayat.json", "w") as f:
            json.dump(self.riwayat_pesanan, f)

        messagebox.showinfo("Sukses", "Riwayat pesanan berhasil dihapus!")

    def _print_struk(self):
        if not self.orders:
            messagebox.showwarning("Peringatan", "Tidak ada pesanan untuk dicetak!")
            return

        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create struk content
        struk = f"""
        ===== WARUNG BAKSO MAREM =====
        Tanggal: {current_time}
        ---------------------------
        """
        total = 0
        for order in self.orders:
            struk += f"\n{order['menu']}"
            struk += f"\n{order['jumlah']} x Rp {order['harga']:,} = Rp {order['subtotal']:,}"
            total += order['subtotal']
        
        struk += f"\n---------------------------"
        struk += f"\nTotal: Rp {total:,}"
        struk += f"\n===== Terima Kasih ====="

        # Create preview window
        preview = tk.Toplevel(self)
        preview.title("Print Preview")
        center_window(preview, 400, 500)
        preview.resizable(False, False)

        # Add preview content
        container = ttk.Frame(preview, padding=20)
        container.pack(fill="both", expand=True)

        # Preview text
        text_area = tk.Text(
            container,
            wrap="word",
            width=40,
            height=20,
            font=("Courier", 10),
            relief="solid",
            padx=10,
            pady=10
        )
        text_area.pack(fill="both", expand=True, pady=(0, 20))
        text_area.insert("1.0", struk)
        text_area.configure(state="disabled")

        def confirm_print():
            # Save to riwayat
            for order in self.orders:
                self.riwayat_pesanan.append({
                    "tanggal": current_time,
                    "menu": order["menu"],
                    "jumlah": order["jumlah"],
                    "total": order["subtotal"]
                })
            
            # Save riwayat to JSON
            with open("riwayat.json", "w") as f:
                json.dump(self.riwayat_pesanan, f)

            # Create struk directory if it doesn't exist
            struk_dir = os.path.join(os.path.dirname(__file__), "struk")
            if not os.path.exists(struk_dir):
                os.makedirs(struk_dir)

            # Save struk to file in struk directory
            struk_path = os.path.join(struk_dir, f"struk_{current_time.replace(':', '-')}.txt")
            with open(struk_path, "w") as f:
                f.write(struk)

            messagebox.showinfo("Print Struk", f"Struk berhasil dicetak dan disimpan di folder 'struk'!")
            self.orders = []  # Clear orders after printing
            self._update_order_tree()
            preview.destroy()

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        ttk.Button(
            button_frame,
            text="Print & Simpan",
            command=confirm_print
        ).pack(side="left", expand=True, padx=5)

        ttk.Button(
            button_frame,
            text="Batal",
            command=preview.destroy
        ).pack(side="left", expand=True, padx=5)

    def _open_pesanan_window(self):
        PesananApp(self, self.menu_list)

    def _open_dashboard(self, username):
        self.withdraw()
        dash = tk.Toplevel(self)
        dash.title("Dashboard - Warung Bakso")
        dash.geometry("900x650")
        
        container = ttk.Frame(dash)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header dengan sambutan
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        ttk.Label(
            header, 
            text=f"Selamat datang, {username}!", 
            font=("Helvetica", 16, "bold")
        ).pack()

        # Menu Frame
        menu_container = ttk.Frame(container)
        menu_container.pack(fill="both", expand=True, pady=(0, 20))
        
        ttk.Label(
            menu_container,
            text="Menu Tersedia",
            font=("Helvetica", 14, "bold")
        ).pack(pady=(0, 10))

        # Create canvas for scrolling
        canvas = tk.Canvas(menu_container, height=200)
        scrollbar = ttk.Scrollbar(menu_container, orient="horizontal", command=canvas.xview)
        scrollbar.pack(side="bottom", fill="x")
        canvas.pack(fill="x", expand=True)
        canvas.configure(xscrollcommand=scrollbar.set)

        # Frame untuk menu items
        menu_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=menu_frame, anchor="nw")
        # Load and display menu items
        for menu in self.menu_list:
            item_frame = ttk.Frame(menu_frame, padding=5)
            item_frame.pack(side="left", padx=10, pady=5)

            try:
                image_path = os.path.join("images", menu["image"])
                if not os.path.exists(image_path):
                    raise FileNotFoundError(f"Image not found: {image_path}")
                    
                img = Image.open(image_path)
                img = img.resize((120, 120), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.menu_images[menu["nama"]] = photo
                
                # Use tk.Label for images instead of ttk.Label
                img_label = tk.Label(
                    item_frame,
                    image=photo,
                    bd=2,
                    relief="solid",
                    background="#ffffff",
                    cursor="hand2"
                )
                img_label.pack(padx=5, pady=5)
                
                # Menu details with ttkbootstrap styles
                details_frame = ttk.Frame(item_frame)
                details_frame.pack(fill="x", padx=5)
                
                # Menu name with primary color
                name_label = ttk.Label(
                    details_frame,
                    text=menu["nama"],
                    bootstyle="primary",
                    font=("Helvetica", 12, "bold")
                )
                name_label.pack(fill="x", anchor="center")
                
                # Price with success color
                price_label = ttk.Label(
                    details_frame,
                    text=f"Rp {menu['harga']:,}",
                    bootstyle="success",
                    font=("Helvetica", 10)
                )
                price_label.pack(fill="x", anchor="center")
                
                # Description with secondary color
                if "deskripsi" in menu and menu["deskripsi"]:
                    desc_label = ttk.Label(
                        details_frame,
                        text=menu["deskripsi"],
                        bootstyle="secondary",
                        font=("Helvetica", 9),
                        wraplength=150
                    )
                    desc_label.pack(fill="x", anchor="center", pady=(2, 0))
            
                # Hover effects
                def on_enter(e, label=img_label):
                    label.configure(
                        background="#e1e1e1",
                        bd=3,
                        relief="raised"
                    )
                
                def on_leave(e, label=img_label):
                    label.configure(
                        background="#ffffff",
                        bd=2,
                        relief="solid"
                    )
                
                img_label.bind("<Enter>", on_enter)
                img_label.bind("<Leave>", on_leave)
                img_label.bind("<Button-1>", lambda e, m=menu: self._pilih_menu(m))

            except Exception as e:
                print(f"Error loading image for {menu['nama']}: {e}")
                error_label = ttk.Label(
                    item_frame,
                    text=f"Image not found\n{menu['nama']}",
                    bootstyle="danger",
                    font=("Helvetica", 10)
                )
                error_label.pack(pady=20)

        # Update scroll region
        menu_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # Order Frame
        order_frame = ttk.LabelFrame(container, text="Order")
        order_frame.pack(fill="both", expand=True)

        self.order_tree = ttk.Treeview(
            order_frame,
            columns=("menu", "jumlah", "harga", "subtotal"),
            show="headings",
            height=8
        )
        self.order_tree.heading("menu", text="Menu")
        self.order_tree.heading("jumlah", text="Jumlah")
        self.order_tree.heading("harga", text="Harga")
        self.order_tree.heading("subtotal", text="Subtotal")
        self.order_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Total Frame
        total_frame = ttk.Frame(order_frame)
        total_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.total_var = tk.StringVar(value="Rp 0")
        ttk.Label(
            total_frame,
            text="Total:",
            font=("Helvetica", 12, "bold")
        ).pack(side="left")
        ttk.Label(
            total_frame,
            textvariable=self.total_var,
            font=("Helvetica", 12, "bold")
        ).pack(side="left", padx=(5, 0))

        # Buttons Frame
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill="x", pady=(20, 0))

        self.pesanan_btn = ttk.Button(
            buttons_frame,
            text="Pesanan Baru",
            command=self._open_pesanan_window
        )
        self.pesanan_btn.pack(side="left", padx=(0, 5))

        self.riwayat_btn = ttk.Button(
            buttons_frame,
            text="Riwayat Pesanan",
            command=self._tampilkan_riwayat_pesanan
        )
        self.riwayat_btn.pack(side="left", padx=5)

        self.print_btn = ttk.Button(
            buttons_frame,
            text="Print Struk",
            command=self._print_struk
        )
        self.print_btn.pack(side="left", padx=5)

        self.logout_btn = ttk.Button(
            buttons_frame,
            text="Logout",
            command=self._logout
        )
        self.logout_btn.pack(side="right")

        # Only show product management for admin
        if username == "admin":
            product_btn = ttk.Button(
                buttons_frame,
                text="Manajemen Produk",
                command=lambda: ProductManager(dash)
            )
            product_btn.pack(side="left", padx=5)

        # Bindings
        self.order_tree.bind("<Double-1>", self._remove_from_order)
        dash.bind("<F5>", lambda e: self._refresh_menu())
        dash.bind("<Control-q>", lambda e: self._logout())

        # Initialize data
        self._refresh_menu()
        self._update_order_tree()

        print("Dashboard berhasil dibuat.")
        self.withdraw()

    def _logout(self):
        if messagebox.askyesno("Logout", "Anda yakin ingin logout?"):
            self.orders = []  # Clear orders
            self.deiconify()  # Show login window
            self._reset_form()

    def _tampilkan_riwayat_pesanan(self):
        riwayat_window = tk.Toplevel(self)
        riwayat_window.title("Riwayat Pesanan")
        riwayat_window.geometry("600x400")
        center_window(riwayat_window, 600, 400)

        # Create main container
        container = ttk.Frame(riwayat_window)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Add Treeview
        tree = ttk.Treeview(
            container,
            columns=("tanggal", "menu", "jumlah", "total"),
            show="headings",
            height=15
        )
        tree.heading("tanggal", text="Tanggal")
        tree.heading("menu", text="Menu")
        tree.heading("jumlah", text="Jumlah")
        tree.heading("total", text="Total")
        tree.pack(fill="both", expand=True, pady=(0, 10))

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        # Add Hapus Riwayat button
        hapus_btn = ttk.Button(
            button_frame,
            text="Hapus Semua Riwayat",
            command=lambda: self._hapus_riwayat(tree)
        )
        hapus_btn.pack(side="right")

        # Load and display riwayat
        if os.path.exists("riwayat.json"):
            with open("riwayat.json", "r") as f:
                self.riwayat_pesanan = json.load(f)
        
        for pesanan in self.riwayat_pesanan:
            tree.insert("", "end", values=(
                pesanan["tanggal"],
                pesanan["menu"],
                pesanan["jumlah"],
                f"Rp {pesanan['total']:,}"
            ))

    def _hapus_riwayat(self, tree):
        if not messagebox.askyesno("Konfirmasi", "Anda yakin ingin menghapus semua riwayat?"):
            return

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Clear riwayat list
        self.riwayat_pesanan = []

        # Save empty riwayat to JSON
        with open("riwayat.json", "w") as f:
            json.dump(self.riwayat_pesanan, f)

        messagebox.showinfo("Sukses", "Riwayat pesanan berhasil dihapus!")

    def _print_struk(self):
        if not self.orders:
            messagebox.showwarning("Peringatan", "Tidak ada pesanan untuk dicetak!")
            return

        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create struk content
        struk = f"""
        ===== WARUNG BAKSO MAREM =====
        Tanggal: {current_time}
        ---------------------------
        """
        total = 0
        for order in self.orders:
            struk += f"\n{order['menu']}"
            struk += f"\n{order['jumlah']} x Rp {order['harga']:,} = Rp {order['subtotal']:,}"
            total += order['subtotal']
        
        struk += f"\n---------------------------"
        struk += f"\nTotal: Rp {total:,}"
        struk += f"\n===== Terima Kasih ====="

        # Create preview window
        preview = tk.Toplevel(self)
        preview.title("Print Preview")
        center_window(preview, 400, 500)
        preview.resizable(False, False)

        # Add preview content
        container = ttk.Frame(preview, padding=20)
        container.pack(fill="both", expand=True)

        # Preview text
        text_area = tk.Text(
            container,
            wrap="word",
            width=40,
            height=20,
            font=("Courier", 10),
            relief="solid",
            padx=10,
            pady=10
        )
        text_area.pack(fill="both", expand=True, pady=(0, 20))
        text_area.insert("1.0", struk)
        text_area.configure(state="disabled")

        def confirm_print():
            # Save to riwayat
            for order in self.orders:
                self.riwayat_pesanan.append({
                    "tanggal": current_time,
                    "menu": order["menu"],
                    "jumlah": order["jumlah"],
                    "total": order["subtotal"]
                })
            
            # Save riwayat to JSON
            with open("riwayat.json", "w") as f:
                json.dump(self.riwayat_pesanan, f)

            # Create struk directory if it doesn't exist
            struk_dir = os.path.join(os.path.dirname(__file__), "struk")
            if not os.path.exists(struk_dir):
                os.makedirs(struk_dir)

            # Save struk to file in struk directory
            struk_path = os.path.join(struk_dir, f"struk_{current_time.replace(':', '-')}.txt")
            with open(struk_path, "w") as f:
                f.write(struk)

            messagebox.showinfo("Print Struk", f"Struk berhasil dicetak dan disimpan di folder 'struk'!")
            self.orders = []  # Clear orders after printing
            self._update_order_tree()
            preview.destroy()

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        ttk.Button(
            button_frame,
            text="Print & Simpan",
            command=confirm_print
        ).pack(side="left", expand=True, padx=5)

        ttk.Button(
            button_frame,
            text="Batal",
            command=preview.destroy
        ).pack(side="left", expand=True, padx=5)

    def _open_pesanan_window(self):
        PesananApp(self, self.menu_list)

    def _open_dashboard(self, username):
        self.withdraw()
        dash = tk.Toplevel(self)
        dash.title("Dashboard - Warung Bakso")
        dash.geometry("900x650")
        
        container = ttk.Frame(dash)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Header dengan sambutan
        header = ttk.Frame(container)
        header.pack(fill="x", pady=(0, 20))
        
        ttk.Label(
            header, 
            text=f"Selamat datang, {username}!", 
            font=("Helvetica", 16, "bold")
        ).pack()

        # Menu Frame
        menu_container = ttk.Frame(container)
        menu_container.pack(fill="both", expand=True, pady=(0, 20))
        
        ttk.Label(
            menu_container,
            text="Menu Tersedia",
            font=("Helvetica", 14, "bold")
        ).pack(pady=(0, 10))

        # Create canvas for scrolling
        canvas = tk.Canvas(menu_container, height=200)
        scrollbar = ttk.Scrollbar(menu_container, orient="horizontal", command=canvas.xview)
        scrollbar.pack(side="bottom", fill="x")
        canvas.pack(fill="x", expand=True)
        canvas.configure(xscrollcommand=scrollbar.set)

        # Frame untuk menu items
        menu_frame = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=menu_frame, anchor="nw")
        # Load and display menu items
        for menu in self.menu_list:
            item_frame = ttk.Frame(menu_frame, padding=5)
            item_frame.pack(side="left", padx=10, pady=5)

            try:
                image_path = os.path.join("images", menu["image"])
                if not os.path.exists(image_path):
                    raise FileNotFoundError(f"Image not found: {image_path}")
                    
                img = Image.open(image_path)
                img = img.resize((120, 120), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.menu_images[menu["nama"]] = photo
                
                # Use tk.Label for images instead of ttk.Label
                img_label = tk.Label(
                    item_frame,
                    image=photo,
                    bd=2,
                    relief="solid",
                    background="#ffffff",
                    cursor="hand2"
                )
                img_label.pack(padx=5, pady=5)
                
                # Menu details with ttkbootstrap styles
                details_frame = ttk.Frame(item_frame)
                details_frame.pack(fill="x", padx=5)
                
                # Menu name with primary color
                name_label = ttk.Label(
                    details_frame,
                    text=menu["nama"],
                    bootstyle="primary",
                    font=("Helvetica", 12, "bold")
                )
                name_label.pack(fill="x", anchor="center")
                
                # Price with success color
                price_label = ttk.Label(
                    details_frame,
                    text=f"Rp {menu['harga']:,}",
                    bootstyle="success",
                    font=("Helvetica", 10)
                )
                price_label.pack(fill="x", anchor="center")
                
                # Description with secondary color
                if "deskripsi" in menu and menu["deskripsi"]:
                    desc_label = ttk.Label(
                        details_frame,
                        text=menu["deskripsi"],
                        bootstyle="secondary",
                        font=("Helvetica", 9),
                        wraplength=150
                    )
                    desc_label.pack(fill="x", anchor="center", pady=(2, 0))
            
                # Hover effects
                def on_enter(e, label=img_label):
                    label.configure(
                        background="#e1e1e1",
                        bd=3,
                        relief="raised"
                    )
                
                def on_leave(e, label=img_label):
                    label.configure(
                        background="#ffffff",
                        bd=2,
                        relief="solid"
                    )
                
                img_label.bind("<Enter>", on_enter)
                img_label.bind("<Leave>", on_leave)
                img_label.bind("<Button-1>", lambda e, m=menu: self._pilih_menu(m))

            except Exception as e:
                print(f"Error loading image for {menu['nama']}: {e}")
                error_label = ttk.Label(
                    item_frame,
                    text=f"Image not found\n{menu['nama']}",
                    bootstyle="danger",
                    font=("Helvetica", 10)
                )
                error_label.pack(pady=20)

        # Update scroll region
        menu_frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # Order Frame
        order_frame = ttk.LabelFrame(container, text="Order")
        order_frame.pack(fill="both", expand=True)

        self.order_tree = ttk.Treeview(
            order_frame,
            columns=("menu", "jumlah", "harga", "subtotal"),
            show="headings",
            height=8
        )
        self.order_tree.heading("menu", text="Menu")
        self.order_tree.heading("jumlah", text="Jumlah")
        self.order_tree.heading("harga", text="Harga")
        self.order_tree.heading("subtotal", text="Subtotal")
        self.order_tree.pack(fill="both", expand=True, padx=10, pady=10)

        # Total Frame
        total_frame = ttk.Frame(order_frame)
        total_frame.pack(fill="x", padx=10, pady=(0, 10))

        self.total_var = tk.StringVar(value="Rp 0")
        ttk.Label(
            total_frame,
            text="Total:",
            font=("Helvetica", 12, "bold")
        ).pack(side="left")
        ttk.Label(
            total_frame,
            textvariable=self.total_var,
            font=("Helvetica", 12, "bold")
        ).pack(side="left", padx=(5, 0))

        # Buttons Frame
        buttons_frame = ttk.Frame(container)
        buttons_frame.pack(fill="x", pady=(20, 0))

        self.pesanan_btn = ttk.Button(
            buttons_frame,
            text="Pesanan Baru",
            command=self._open_pesanan_window
        )
        self.pesanan_btn.pack(side="left", padx=(0, 5))

        self.riwayat_btn = ttk.Button(
            buttons_frame,
            text="Riwayat Pesanan",
            command=self._tampilkan_riwayat_pesanan
        )
        self.riwayat_btn.pack(side="left", padx=5)

        self.print_btn = ttk.Button(
            buttons_frame,
            text="Print Struk",
            command=self._print_struk
        )
        self.print_btn.pack(side="left", padx=5)

        self.logout_btn = ttk.Button(
            buttons_frame,
            text="Logout",
            command=self._logout
        )
        self.logout_btn.pack(side="right")

        # Only show product management for admin
        if username == "admin":
            product_btn = ttk.Button(
                buttons_frame,
                text="Manajemen Produk",
                command=lambda: ProductManager(dash)
            )
            product_btn.pack(side="left", padx=5)

        # Bindings
        self.order_tree.bind("<Double-1>", self._remove_from_order)
        dash.bind("<F5>", lambda e: self._refresh_menu())
        dash.bind("<Control-q>", lambda e: self._logout())

        # Initialize data
        self._refresh_menu()
        self._update_order_tree()

        print("Dashboard berhasil dibuat.")
        self.withdraw()

    def _logout(self):
        if messagebox.askyesno("Logout", "Anda yakin ingin logout?"):
            self.orders = []  # Clear orders
            self.deiconify()  # Show login window
            self._reset_form()

    def _tampilkan_riwayat_pesanan(self):
        riwayat_window = tk.Toplevel(self)
        riwayat_window.title("Riwayat Pesanan")
        riwayat_window.geometry("600x400")
        center_window(riwayat_window, 600, 400)

        # Create main container
        container = ttk.Frame(riwayat_window)
        container.pack(fill="both", expand=True, padx=10, pady=10)

        # Add Treeview
        tree = ttk.Treeview(
            container,
            columns=("tanggal", "menu", "jumlah", "total"),
            show="headings",
            height=15
        )
        tree.heading("tanggal", text="Tanggal")
        tree.heading("menu", text="Menu")
        tree.heading("jumlah", text="Jumlah")
        tree.heading("total", text="Total")
        tree.pack(fill="both", expand=True, pady=(0, 10))

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        # Add Hapus Riwayat button
        hapus_btn = ttk.Button(
            button_frame,
            text="Hapus Semua Riwayat",
            command=lambda: self._hapus_riwayat(tree)
        )
        hapus_btn.pack(side="right")

        # Load and display riwayat
        if os.path.exists("riwayat.json"):
            with open("riwayat.json", "r") as f:
                self.riwayat_pesanan = json.load(f)
        
        for pesanan in self.riwayat_pesanan:
            tree.insert("", "end", values=(
                pesanan["tanggal"],
                pesanan["menu"],
                pesanan["jumlah"],
                f"Rp {pesanan['total']:,}"
            ))

    def _hapus_riwayat(self, tree):
        if not messagebox.askyesno("Konfirmasi", "Anda yakin ingin menghapus semua riwayat?"):
            return

        # Clear treeview
        for item in tree.get_children():
            tree.delete(item)

        # Clear riwayat list
        self.riwayat_pesanan = []

        # Save empty riwayat to JSON
        with open("riwayat.json", "w") as f:
            json.dump(self.riwayat_pesanan, f)

        messagebox.showinfo("Sukses", "Riwayat pesanan berhasil dihapus!")

    def _print_struk(self):
        if not self.orders:
            messagebox.showwarning("Peringatan", "Tidak ada pesanan untuk dicetak!")
            return

        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Create struk content
        struk = f"""
        ===== WARUNG BAKSO MAREM =====
        Tanggal: {current_time}
        ---------------------------
        """
        total = 0
        for order in self.orders:
            struk += f"\n{order['menu']}"
            struk += f"\n{order['jumlah']} x Rp {order['harga']:,} = Rp {order['subtotal']:,}"
            total += order['subtotal']
        
        struk += f"\n---------------------------"
        struk += f"\nTotal: Rp {total:,}"
        struk += f"\n===== Terima Kasih ====="

        # Create preview window
        preview = tk.Toplevel(self)
        preview.title("Print Preview")
        center_window(preview, 400, 500)
        preview.resizable(False, False)

        # Add preview content
        container = ttk.Frame(preview, padding=20)
        container.pack(fill="both", expand=True)

        # Preview text
        text_area = tk.Text(
            container,
            wrap="word",
            width=40,
            height=20,
            font=("Courier", 10),
            relief="solid",
            padx=10,
            pady=10
        )
        text_area.pack(fill="both", expand=True, pady=(0, 20))
        text_area.insert("1.0", struk)
        text_area.configure(state="disabled")

        def confirm_print():
            # Save to riwayat
            for order in self.orders:
                self.riwayat_pesanan.append({
                    "tanggal": current_time,
                    "menu": order["menu"],
                    "jumlah": order["jumlah"],
                    "total": order["subtotal"]
                })
            
            # Save riwayat to JSON
            with open("riwayat.json", "w") as f:
                json.dump(self.riwayat_pesanan, f)

            # Create struk directory if it doesn't exist
            struk_dir = os.path.join(os.path.dirname(__file__), "struk")
            if not os.path.exists(struk_dir):
                os.makedirs(struk_dir)

            # Save struk to file in struk directory
            struk_path = os.path.join(struk_dir, f"struk_{current_time.replace(':', '-')}.txt")
            with open(struk_path, "w") as f:
                f.write(struk)

            messagebox.showinfo("Print Struk", f"Struk berhasil dicetak dan disimpan di folder 'struk'!")
            self.orders = []  # Clear orders after printing
            self._update_order_tree()
            preview.destroy()

        # Button frame
        button_frame = ttk.Frame(container)
        button_frame.pack(fill="x")

        ttk.Button(
            button_frame,
            text="Print & Simpan",
            command=confirm_print
        ).pack(side="left", expand=True, padx=5)

        ttk.Button(
            button_frame,
            text="Batal",
            command=preview.destroy
        ).pack(side="left", expand=True, padx=5)

    def _open_pesanan_window(self):
        PesananApp(self, self.menu_list)

    def _refresh_menu(self):
    # def _refresh_menu(self):
        """Refresh menu display"""
        pass  # No menu_tree to refresh, handled by menu_frame above

    def _emergency_admin_registration(self):
        if os.path.exists("users.json"):
            messagebox.showwarning(
                "Peringatan",
                "Fitur ini hanya tersedia saat belum ada admin terdaftar!"
            )
            return
            
        self.admin_window = tk.Toplevel(self)
        self.admin_window.title("Emergency Admin Registration")
        center_window(self.admin_window, 300, 250)
        
        container = ttk.Frame(self.admin_window, padding=20)
        container.pack(fill="both", expand=True)
        
        ttk.Label(
            container,
            text="Create Admin Account",
            style="Title.TLabel"
        ).pack(pady=(0, 20))
        
        ttk.Label(container, text="Username:").pack(anchor="w")
        admin_username = ttk.Entry(container)
        admin_username.pack(fill="x", pady=(0, 10))
        
        ttk.Label(container, text="Password:").pack(anchor="w")
        admin_password = ttk.Entry(container, show="*")
        admin_password.pack(fill="x", pady=(0, 10))
        
        ttk.Label(container, text="Confirm Password:").pack(anchor="w")
        admin_confirm = ttk.Entry(container, show="*")
        admin_confirm.pack(fill="x", pady=(0, 20))
        
        def save_admin():
            username = admin_username.get().strip()
            password = admin_password.get()
            confirm = admin_confirm.get()
            
            if not username or not password or not confirm:
                messagebox.showwarning(
                    "Error",
                    "Semua field harus diisi!"
                )
                return
                
            if password != confirm:
                messagebox.showerror(
                    "Error",
                    "Password tidak cocok!"
                )
                return
                
            ALLOWED_USERS["admin"] = password
            with open("users.json", "w") as f:
                json.dump(ALLOWED_USERS, f)
                
            messagebox.showinfo(
                "Sukses",
                "Admin account berhasil dibuat!\nSilakan login dengan credentials yang baru dibuat."
            )
            self.admin_window.destroy()
        
        ttk.Button(
            container,
            text="Create Admin",
            command=save_admin
        ).pack(fill="x")

class ProductManager(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Product Management")
        self.geometry("800x600")
        center_window(self, 800, 600)
        
        # Load products
        self.products = self.load_products()
        
        # Main container
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Product list
        list_frame = ttk.LabelFrame(container, text="Daftar Produk", padding=10)
        list_frame.pack(fill="both", expand=True, pady=(0, 20))
        
        # Treeview for products
        columns = ("id", "nama", "harga", "kategori", "image")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings")
        
        # Configure columns
        self.tree.heading("id", text="ID")
        self.tree.heading("nama", text="Nama Produk")
        self.tree.heading("harga", text="Harga")
        self.tree.heading("kategori", text="Kategori")
        self.tree.heading("image", text="Image")
        
        self.tree.column("id", width=50)
        self.tree.column("nama", width=200)
        self.tree.column("harga", width=100)
        self.tree.column("kategori", width=100)
        self.tree.column("image", width=200)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Buttons frame
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Button(btn_frame, text="Tambah Produk", command=self.add_product).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Edit Produk", command=self.edit_product).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Hapus Produk", command=self.delete_product).pack(side="left", padx=5)
        
        # Refresh product list
        self.refresh_products()

    def load_products(self):
        try:
            with open("products.json", "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {"products": []}

    def save_products(self):
        with open("products.json", "w") as f:
            json.dump(self.products, f, indent=2)

    def refresh_products(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Add products to tree
        for product in self.products["products"]:
            self.tree.insert("", "end", values=(
                product["id"],
                product["nama"],
                f"Rp {product['harga']:,}",
                product["kategori"],
                product["image"]
            ))

    def add_product(self):
        dialog = ProductDialog(self, "Tambah Produk")
        if dialog.result:
            # Generate new ID
            new_id = str(len(self.products["products"]) + 1)
            
            # Add new product
            self.products["products"].append({
                "id": new_id,
                **dialog.result
            })
            
            self.save_products()
            self.refresh_products()

    def edit_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih produk yang akan diedit!")
            return
            
        item = self.tree.item(selected[0])
        product_id = item["values"][0]
        
        # Find product in list
        product = next(
            (p for p in self.products["products"] if p["id"] == product_id),
            None
        )
        
        if product:
            dialog = ProductDialog(self, "Edit Produk", product)
            if dialog.result:
                # Update product
                product.update(dialog.result)
                self.save_products()
                self.refresh_products()

    def delete_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Peringatan", "Pilih produk yang akan dihapus!")
            return
            
        if not messagebox.askyesno("Konfirmasi", "Yakin ingin menghapus produk ini?"):
            return
            
        item = self.tree.item(selected[0])
        product_id = item["values"][0]
        
        # Remove product
        self.products["products"] = [
            p for p in self.products["products"] if p["id"] != product_id
        ]
        
        self.save_products()
        self.refresh_products()

class ProductDialog(tk.Toplevel):
    def __init__(self, parent, title, product=None):
        super().__init__(parent)
        self.title(title)
        self.geometry("400x600")  # Increased height for description
        center_window(self, 400, 600)
        
        self.result = None
        self.image_path = None
        
        container = ttk.Frame(self, padding=20)
        container.pack(fill="both", expand=True)
        
        # Form fields
        ttk.Label(container, text="Nama Produk:").pack(anchor="w")
        self.nama = ttk.Entry(container)
        self.nama.pack(fill="x", pady=(0, 10))
        
        ttk.Label(container, text="Harga:").pack(anchor="w")
        self.harga = ttk.Entry(container)
        self.harga.pack(fill="x", pady=(0, 10))
        
        ttk.Label(container, text="Kategori:").pack(anchor="w")
        self.kategori = ttk.Combobox(container, values=["Makanan", "Minuman"])
        self.kategori.pack(fill="x", pady=(0, 10))
        
        ttk.Label(container, text="Deskripsi:").pack(anchor="w")
        self.deskripsi = ttk.Entry(container)
        self.deskripsi.pack(fill="x", pady=(0, 10))
        
        # Image preview
        self.preview_frame = ttk.LabelFrame(container, text="Preview Gambar", padding=10)
        self.preview_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        self.preview_label = ttk.Label(self.preview_frame)
        self.preview_label.pack(expand=True)
        
        ttk.Button(
            container,
            text="Upload Gambar",
            command=self.upload_image
        ).pack(fill="x", pady=(0, 20))
        
        # Buttons
        btn_frame = ttk.Frame(container)
        btn_frame.pack(fill="x")
        
        ttk.Button(
            btn_frame,
            text="Simpan",
            command=self.save
        ).pack(side="left", expand=True, padx=5)
        
        ttk.Button(
            btn_frame,
            text="Batal",
            command=self.cancel
        ).pack(side="left", expand=True, padx=5)
        
        # If editing, fill form with existing data
        if product:
            self.nama.insert(0, product["nama"])
            self.harga.insert(0, str(product["harga"]))
            self.kategori.set(product["kategori"])
            self.deskripsi.insert(0, product.get("deskripsi", ""))
            self.load_preview(product["image"])

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp")]
        )
        
        if file_path:
            # Create images directory if it doesn't exist
            if not os.path.exists("images"):
                os.makedirs("images")
            
            # Copy file to images directory
            file_name = os.path.basename(file_path)
            destination = os.path.join("images", file_name)
            
            try:
                # Check if source and destination are different
                if os.path.abspath(file_path) != os.path.abspath(destination):
                    shutil.copy2(file_path, destination)
                # If file is already in images folder, just use it
                self.image_path = file_name
                self.load_preview(file_name)
            except Exception as e:
                messagebox.showerror("Error", f"Gagal mengupload gambar: {str(e)}")

    def load_preview(self, image_name):
        try:
            image_path = os.path.join("images", image_name)
            image = Image.open(image_path)
            image = image.resize((150, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            self.preview_label.configure(image=photo)
            self.preview_label.image = photo
            self.image_path = image_name
        except Exception as e:
            print(f"Error loading preview: {e}")

    def save(self):
        try:
            harga = int(self.harga.get())
        except ValueError:
            messagebox.showerror("Error", "Harga harus berupa angka!")
            return
        
        if not all([self.nama.get(), harga, self.kategori.get(), self.image_path]):
            messagebox.showwarning("Peringatan", "Semua field harus diisi!")
            return
        
        self.result = {
            "nama": self.nama.get(),
            "harga": harga,
            "kategori": self.kategori.get(),
            "image": self.image_path,
            "deskripsi": self.deskripsi.get()
        }
        
        self.destroy()

    def cancel(self):
        self.destroy()
    
    # Removed _reset_form method as it is not relevant to ProductDialog
if __name__ == "__main__":
    app = LoginApp()
    app.mainloop()
