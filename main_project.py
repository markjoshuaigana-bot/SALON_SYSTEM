import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime, timedelta
import random
import sqlite3
import os
import calendar

# =====================================================
#                DATABASE HANDLER
# =====================================================
class DatabaseHandler:
    def __init__(self, db_name="salon_database.db"):  
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Create and return a database connection"""
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                appointment_number INTEGER PRIMARY KEY AUTOINCREMENT,
                customer TEXT NOT NULL,
                gender TEXT NOT NULL,
                age INTEGER NOT NULL,
                contact TEXT NOT NULL,
                service TEXT NOT NULL,
                price REAL NOT NULL,
                stylist TEXT NOT NULL,
                stylist_role TEXT NOT NULL,
                product TEXT NOT NULL,
                date TEXT NOT NULL,
                weekday TEXT NOT NULL,
                time TEXT NOT NULL,
                start_dt TEXT NOT NULL,
                end_dt TEXT NOT NULL,
                duration_hours REAL NOT NULL,
                schedule TEXT NOT NULL,
                notes TEXT,
                status TEXT DEFAULT 'Scheduled',
                created_at TEXT NOT NULL,
                type TEXT NOT NULL
            )
        ''')
        
        # Create services table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS services (
                service_name TEXT PRIMARY KEY,
                price REAL NOT NULL,
                duration_hours REAL NOT NULL
            )
        ''')
        
        # Create stylists table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stylists (
                stylist_name TEXT PRIMARY KEY,
                role TEXT NOT NULL,
                availability_days TEXT NOT NULL,
                max_per_day INTEGER NOT NULL
            )
        ''')
        
        # Create service_stylist_mapping table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_stylist_mapping (
                service_name TEXT NOT NULL,
                stylist_name TEXT NOT NULL,
                PRIMARY KEY (service_name, stylist_name)
            )
        ''')
        
        # Create service_products table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS service_products (
                service_name TEXT NOT NULL,
                product_name TEXT NOT NULL,
                PRIMARY KEY (service_name, product_name)
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert initial data if tables are empty
        self.insert_initial_data()
    
    def insert_initial_data(self):
        """Insert initial data into the database"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if services table is empty
        cursor.execute("SELECT COUNT(*) FROM services")
        if cursor.fetchone()[0] == 0:
            # Insert services
            services = [
                ("Haircut (Men)", 200, 1.0),
                ("Haircut (Women)", 250, 1.0),
                ("Hair Color", 500, 2.0),
                ("Hair Treatment", 700, 2.0),
                ("Manicure", 250, 1.0),
                ("Pedicure", 300, 1.0),
                ("Makeup", 800, 1.5),
                ("Facial Spa", 600, 1.5),
                ("Eyelash Extension", 900, 2.0)
            ]
            cursor.executemany("INSERT INTO services VALUES (?, ?, ?)", services)
            
            # Insert stylists
            stylists = [
                ("Dyosay Dyibinay", "Senior Stylist", "Monday,Tuesday,Friday", 3),
                ("Amiellita", "Color Specialist", "Wednesday,Thursday,Saturday", 2),
                ("Markalou", "Nail & Makeup Artist", "Monday,Thursday,Sunday", 3),
                ("Juan Dela Cruz", "Junior Stylist", "Tuesday,Wednesday,Saturday,Sunday", 4),
                ("Maria Santos", "Spa Specialist", "Monday,Wednesday,Friday,Sunday", 3),
                ("Carlos Reyes", "Hair Treatment Expert", "Tuesday,Thursday,Saturday", 3)
            ]
            cursor.executemany("INSERT INTO stylists VALUES (?, ?, ?, ?)", stylists)
            
            # Insert service-stylist mappings
            mappings = [
                ("Haircut (Men)", "Dyosay Dyibinay"),
                ("Haircut (Men)", "Juan Dela Cruz"),
                ("Haircut (Women)", "Dyosay Dyibinay"),
                ("Haircut (Women)", "Juan Dela Cruz"),
                ("Hair Color", "Amiellita"),
                ("Hair Color", "Carlos Reyes"),
                ("Hair Treatment", "Carlos Reyes"),
                ("Hair Treatment", "Amiellita"),
                ("Manicure", "Markalou"),
                ("Manicure", "Maria Santos"),
                ("Pedicure", "Markalou"),
                ("Pedicure", "Maria Santos"),
                ("Makeup", "Markalou"),
                ("Facial Spa", "Maria Santos"),
                ("Eyelash Extension", "Markalou")
            ]
            cursor.executemany("INSERT INTO service_stylist_mapping VALUES (?, ?)", mappings)
            
            # Insert service products
            products = [
                ("Haircut (Men)", "Shampoo"),
                ("Haircut (Men)", "Conditioner"),
                ("Haircut (Women)", "Shampoo"),
                ("Haircut (Women)", "Conditioner"),
                ("Hair Color", "Hair Dye"),
                ("Hair Color", "Developer Cream"),
                ("Hair Color", "Color Protect Shampoo"),
                ("Hair Treatment", "Keratin Treatment"),
                ("Hair Treatment", "Hair Spa Cream"),
                ("Manicure", "Nail Polish"),
                ("Manicure", "Cuticle Oil"),
                ("Pedicure", "Nail Polish"),
                ("Pedicure", "Foot Scrub"),
                ("Makeup", "Makeup Kit"),
                ("Makeup", "Setting Spray"),
                ("Facial Spa", "Facial Cleanser"),
                ("Facial Spa", "Facial Mask"),
                ("Eyelash Extension", "Lash Extension Kit"),
                ("Eyelash Extension", "Lash Adhesive")
            ]
            cursor.executemany("INSERT INTO service_products VALUES (?, ?)", products)
        
        conn.commit()
        conn.close()

# =====================================================
#                SALON LOGIC
# =====================================================
class Salon:
    def __init__(self):
        self.db = DatabaseHandler()
        
    def _parse_datetime(self, date_str, time_str):
        """Parse date and time into a datetime object"""
        date_str = date_str.strip()
        time_str = time_str.strip()
        date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
        time_formats = ["%H:%M", "%I:%M %p", "%I:%M%p"]
        dt = None

        for dfmt in date_formats:
            for tfmt in time_formats:
                try:
                    dt = datetime.strptime(f"{date_str} {time_str}", f"{dfmt} {tfmt}")
                    return dt
                except Exception:
                    continue
        raise ValueError("Date/time format not recognized. Use e.g. YYYY-MM-DD and 14:30 (24h) or 02:30 PM.")

    def get_weekday_from_date(self, date_str):
        """Get weekday from date string"""
        date_formats = ["%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y"]
        for dfmt in date_formats:
            try:
                date_obj = datetime.strptime(date_str, dfmt)
                return date_obj.strftime("%A")
            except ValueError:
                continue
        return None

    def get_services(self):
        """Get all services from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT service_name, price FROM services")
        services = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        return services

    def get_service_duration(self, service):
        """Get duration for a specific service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT duration_hours FROM services WHERE service_name = ?", (service,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 1.0

    def get_stylists_for_service(self, service):
        """Get available stylists for a specific service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.stylist_name 
            FROM service_stylist_mapping ssm
            JOIN stylists s ON ssm.stylist_name = s.stylist_name
            WHERE ssm.service_name = ?
        ''', (service,))
        stylists = [row[0] for row in cursor.fetchall()]
        conn.close()
        return stylists

    def get_available_stylist_for_service(self, service, date, time):
        """Get the first available stylist for the given service, date, and time"""
        stylists = self.get_stylists_for_service(service)
        duration_hours = self.get_service_duration(service)
        weekday = self.get_weekday_from_date(date)
        
        for stylist in stylists:
            stylist_info = self.get_stylist_availability(stylist)
            if not stylist_info:
                continue
                
            # Check if stylist is available on the weekday
            if weekday not in stylist_info["days"]:
                continue
                
            # Count appointments for the day
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist, date))
            count_for_day = cursor.fetchone()[0]
            conn.close()

            if count_for_day >= stylist_info["max_per_day"]:
                continue

            # Check if time slot is available
            if self.is_time_slot_available(stylist, date, time, duration_hours):
                return stylist
        
        return None

    def get_stylist_availability(self, stylist):
        """Get availability information for a stylist"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT availability_days, max_per_day FROM stylists WHERE stylist_name = ?", (stylist,))
        result = cursor.fetchone()
        conn.close()
        if result:
            return {
                "days": result[0].split(","),
                "max_per_day": result[1]
            }
        return None

    def is_time_slot_available(self, stylist, date, time, duration_hours):
        """Check if a time slot is available for a stylist"""
        try:
            start_dt = self._parse_datetime(date, time)
            end_dt = start_dt + timedelta(hours=duration_hours)
        except ValueError:
            return False

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT start_dt, end_dt FROM appointments 
            WHERE stylist = ? AND date = ? AND status != 'Cancelled'
        ''', (stylist, date))
        
        appointments = cursor.fetchall()
        conn.close()

        for appt_start_str, appt_end_str in appointments:
            existing_start = datetime.fromisoformat(appt_start_str)
            existing_end = datetime.fromisoformat(appt_end_str)
            
            # Check for time overlap
            if (start_dt < existing_end and end_dt > existing_start):
                return False
        return True

    def get_available_time_slots(self, stylist, date, service):
        """Get available time slots for a stylist on a specific date"""
        duration_hours = self.get_service_duration(service)
        # Time slots from 9:00 AM to 5:00 PM in 12-hour format
        all_slots = ["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"]
        available_slots = []
        
        for time_slot in all_slots:
            if self.is_time_slot_available(stylist, date, time_slot, duration_hours):
                available_slots.append(time_slot)
        
        return available_slots

    def is_time_slot_booked(self, date, time):
        """Check if a time slot is already booked by any customer"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Get all appointments for the given date
        cursor.execute('''
            SELECT time, start_dt, end_dt, duration_hours, customer, stylist 
            FROM appointments 
            WHERE date = ? AND status != 'Cancelled'
        ''', (date,))
        
        appointments = cursor.fetchall()
        conn.close()

        try:
            requested_start = self._parse_datetime(date, time)
        except ValueError:
            return True  # If time format is invalid, consider it booked

        for appt_time, appt_start_str, appt_end_str, duration, customer, stylist in appointments:
            try:
                existing_start = datetime.fromisoformat(appt_start_str)
                existing_end = datetime.fromisoformat(appt_end_str)
                
                # Check for exact time match
                if appt_time == time:
                    return True, customer, stylist
                    
                # Check for time overlap
                if (requested_start < existing_end and 
                    requested_start + timedelta(hours=duration) > existing_start):
                    return True, customer, stylist
            except:
                continue
        
        return False, None, None

    def add_appointment(self, customer, gender, age, contact, service,
                        stylist, product, date, weekday, time, notes, appointment_type):
        """Add a new appointment to the database"""
        try:
            if int(age) < 12:
                return "Error: Customer must be at least 12 years old."
        except ValueError:
            return "Error: Age must be a number."

        # Check if time slot is already booked
        is_booked, booked_customer, booked_stylist = self.is_time_slot_booked(date, time)
        if is_booked:
            return f"Error: Time slot {time} is already booked by {booked_customer} with {booked_stylist}."

        # Get service price and duration
        services = self.get_services()
        price = services.get(service, 0)
        duration_hours = self.get_service_duration(service)

        # Get stylist role
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return "Error: Stylist not found."
        stylist_role = result[0]
        conn.close()

        # For appointments, check stylist availability and time slots
        if appointment_type == "Appointment":
            stylist_info = self.get_stylist_availability(stylist)
            if not stylist_info:
                return "Error: Stylist not found."

            if weekday not in stylist_info["days"]:
                # Try to find an available stylist
                available_stylist = self.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    # Update to use the available stylist
                    stylist = available_stylist
                    # Get the new stylist's role
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
                    result = cursor.fetchone()
                    if result:
                        stylist_role = result[0]
                    conn.close()
                else:
                    return f"Error: No stylists available for {service} on {weekday}."

            # Count appointments for the day
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT COUNT(*) FROM appointments 
                WHERE stylist = ? AND date = ? AND type = 'Appointment'
            ''', (stylist, date))
            count_for_day = cursor.fetchone()[0]
            conn.close()

            if count_for_day >= stylist_info["max_per_day"]:
                # Try to find another available stylist
                available_stylist = self.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    # Update to use the available stylist
                    stylist = available_stylist
                    # Get the new stylist's role
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
                    result = cursor.fetchone()
                    if result:
                        stylist_role = result[0]
                    conn.close()
                else:
                    return f"Error: All stylists are fully booked on {date}."

            # Check if time slot is available
            if not self.is_time_slot_available(stylist, date, time, duration_hours):
                # Try to find another available stylist
                available_stylist = self.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    # Update to use the available stylist
                    stylist = available_stylist
                    # Get the new stylist's role
                    conn = self.db.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("SELECT role FROM stylists WHERE stylist_name = ?", (stylist,))
                    result = cursor.fetchone()
                    if result:
                        stylist_role = result[0]
                    conn.close()
                else:
                    return f"Error: Time slot {time} is not available for any stylist on {date}."

        # Parse start datetime and calculate end datetime
        try:
            start_dt = self._parse_datetime(date, time)
        except ValueError as e:
            return f"Error: {str(e)}"

        end_dt = start_dt + timedelta(hours=duration_hours)
        schedule = f"{date} ({weekday}) at {time}"
        created_at = datetime.now()

        # Insert into database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO appointments (
                customer, gender, age, contact, service, price, stylist, stylist_role,
                product, date, weekday, time, start_dt, end_dt, duration_hours,
                schedule, notes, created_at, type
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            customer, gender, age, contact, service, price, stylist, stylist_role,
            product, date, weekday, time, start_dt.isoformat(), end_dt.isoformat(), duration_hours,
            schedule, notes, created_at.isoformat(), appointment_type
        ))
        conn.commit()
        conn.close()

        return {
            "AppointmentNumber": cursor.lastrowid,
            "Customer": customer,
            "Gender": gender,
            "Age": age,
            "Contact": contact,
            "Service": service,
            "Price": price,
            "Stylist": stylist,
            "StylistRole": stylist_role,
            "Product": product,
            "Date": date,
            "Weekday": weekday,
            "Time": time,
            "StartDT": start_dt,
            "EndDT": end_dt,
            "DurationHours": duration_hours,
            "Schedule": schedule,
            "Notes": notes,
            "Status": "Scheduled",
            "CreatedAt": created_at,
            "Type": appointment_type
        }

    def remove_appointment(self, appointment_number):
        """Remove an appointment from the database"""
        try:
            appointment_number = int(appointment_number)
        except ValueError:
            return "Error: Invalid appointment number."

        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM appointments WHERE appointment_number = ?", (appointment_number,))
        deleted_rows = cursor.rowcount
        conn.commit()
        conn.close()

        if deleted_rows > 0:
            return "Success"
        else:
            return "Error: Appointment not found."

    def get_all_appointments(self):
        """Get all appointments from the database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                appointment_number, customer, gender, age, contact, service, price,
                stylist, stylist_role, product, date, weekday, time, start_dt, end_dt,
                duration_hours, schedule, notes, status, created_at, type
            FROM appointments
            ORDER BY created_at DESC
        ''')
        
        appointments = []
        for row in cursor.fetchall():
            appointments.append({
                "AppointmentNumber": row[0],
                "Customer": row[1],
                "Gender": row[2],
                "Age": row[3],
                "Contact": row[4],
                "Service": row[5],
                "Price": row[6],
                "Stylist": row[7],
                "StylistRole": row[8],
                "Product": row[9],
                "Date": row[10],
                "Weekday": row[11],
                "Time": row[12],
                "StartDT": datetime.fromisoformat(row[13]),
                "EndDT": datetime.fromisoformat(row[14]),
                "DurationHours": row[15],
                "Schedule": row[16],
                "Notes": row[17],
                "Status": row[18],
                "CreatedAt": datetime.fromisoformat(row[19]),
                "Type": row[20]
            })
        
        conn.close()
        return appointments

    def get_service_products(self):
        """Get products for each service"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT service_name, product_name FROM service_products ORDER BY service_name")
        
        service_products = {}
        for service, product in cursor.fetchall():
            if service not in service_products:
                service_products[service] = []
            service_products[service].append(product)
        
        conn.close()
        return service_products

    def get_currently_serving(self):
        """Get the customer currently being served (Present status)"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT customer, service, stylist 
            FROM appointments 
            WHERE status = 'Present' 
            ORDER BY start_dt DESC 
            LIMIT 1
        ''')
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                "customer": result[0],
                "service": result[1],
                "stylist": result[2]
            }
        return None

# =====================================================
#                SALON GUI (BLUE & GOLD THEME)
# =====================================================
class SalonGUI:
    def __init__(self, root, salon):
        BLUE = "#000080"      # Navy blue
        GOLD = "#FFD700"      # Gold

        self.salon = salon
        self.root = root

        self.root.title("HAIR TODAY, DYE TOMORROW Salon Appointment System")
        self.root.state('zoomed')
        self.root.configure(bg="white")

        # Header (Blue & Gold Theme)
        self.header = tk.Frame(root, bg=BLUE, height=110)
        self.header.pack(fill="x")

        # Salon title on the left
        tk.Label(self.header, text="HAIR TODAY, DYE TOMORROW", fg=GOLD, bg=BLUE,
                 font=("Helvetica", 32, "bold")).place(x=40, y=25)

        tk.Label(self.header, text="Beauty • Glow • Style",
                 fg="white", bg=BLUE, font=("Segoe UI", 12)).place(x=40, y=70)

        # Clock display at the top right (bigger and moved to right side)
        self.clock_var = tk.StringVar()
        self.update_clock()  # Initialize clock
        clock_label = tk.Label(self.header, textvariable=self.clock_var, bg=BLUE, 
                              fg=GOLD, font=("Segoe UI", 24, "bold"))
        clock_label.place(relx=0.95, rely=0.5, anchor="e")

        # Wrapper
        wrapper = tk.Frame(root, bg="white")
        wrapper.pack(fill="both", expand=True, padx=20, pady=10)

        # Left card
        card = tk.Frame(wrapper, bg="white", bd=1, relief="solid")
        card.place(relx=0.05, rely=0.05, relwidth=0.46, relheight=0.85)

        tk.Label(card, text="Appointment Details", bg="white",
                 fg=BLUE, font=("Segoe UI", 18, "bold")).pack(pady=(15,5))

        form_frame = tk.Frame(card, bg="white")
        form_frame.pack(padx=15, pady=5, fill="both", expand=True)

        labels = [
            "Customer Name:", "Contact Number:", "Gender:", "Age:",
            "Service:", "Stylist:", "Product Used:", "Date:",
            "Weekday:", "Time:", "Type:", "Notes:"
        ]

        for i, text in enumerate(labels):
            tk.Label(form_frame, text=text, bg="white", fg=BLUE,
                     font=("Segoe UI", 10, "bold")).grid(row=i, column=0, sticky="w", pady=4)

        # Inputs
        self.entry_customer = tk.Entry(form_frame, width=32)
        self.entry_contact = tk.Entry(form_frame, width=32)
        self.entry_gender = ttk.Combobox(form_frame, values=["Male", "Female"], width=30)
        self.entry_age = tk.Entry(form_frame, width=32)

        self.entry_service = ttk.Combobox(form_frame, values=list(self.salon.get_services().keys()), width=30)
        self.entry_stylist = ttk.Combobox(form_frame, width=30)

        self.service_products = self.salon.get_service_products()
        self.entry_product = ttk.Combobox(form_frame, values=[], width=30, state="readonly")
        
        # Bind events
        self.entry_service.bind("<<ComboboxSelected>>", self.on_service_selected)
        self.entry_stylist.bind("<<ComboboxSelected>>", self.on_stylist_selected)
        
        # Date selection with custom calendar
        date_frame = tk.Frame(form_frame, bg="white")
        date_frame.grid(row=7, column=1, padx=(8,0), pady=4, sticky="w")
        
        self.entry_date = tk.Entry(date_frame, width=24)
        self.entry_date.pack(side="left")
        # Set today's date as default
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        
        # Calendar button
        self.calendar_btn = tk.Button(date_frame, text="📅", bg=GOLD, fg=BLUE, 
                                     font=("Segoe UI", 9), width=2,
                                     command=self.show_calendar)
        self.calendar_btn.pack(side="left", padx=(5,0))
        
        # Update weekday when date changes
        self.entry_date.bind("<KeyRelease>", self.on_date_changed)
        
        self.entry_weekday = ttk.Combobox(form_frame,
                                          values=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"],
                                          width=30, state="readonly")
        # Set today's weekday as default
        self.entry_weekday.set(datetime.now().strftime("%A"))
        
        # Time slots from 9:00 AM to 5:00 PM in 12-hour format
        self.entry_time = ttk.Combobox(form_frame, 
                                      values=["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", 
                                              "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"],
                                      width=30)
        
        # Appointment type selection
        self.entry_type = ttk.Combobox(form_frame, values=["Appointment", "Walk-in"], width=30, state="readonly")
        self.entry_type.set("Appointment")
        self.entry_type.bind("<<ComboboxSelected>>", self.on_type_changed)
        
        self.entry_notes = tk.Entry(form_frame, width=32)

        fields = [
            self.entry_customer, self.entry_contact, self.entry_gender, self.entry_age,
            self.entry_service, self.entry_stylist, self.entry_product, None,  # Date field handled separately
            self.entry_weekday, self.entry_time, self.entry_type, self.entry_notes
        ]

        for i, field in enumerate(fields):
            if field and i != 7:  # Skip date field (index 7)
                field.grid(row=i, column=1, padx=(8,0), pady=4, sticky="w")

        # Buttons
        btn_frame = tk.Frame(card, bg="white")
        btn_frame.pack(pady=8)

        def styled_btn(parent, text, cmd, width=18):
            b = tk.Button(parent, text=text, fg="white", bg=BLUE,
                          font=("Segoe UI", 9, "bold"), width=width,
                          height=1, bd=0, command=cmd)
            b.bind("<Enter>", lambda e: b.config(bg="#000060"))
            b.bind("<Leave>", lambda e: b.config(bg=BLUE))
            return b

        row1_frame = tk.Frame(btn_frame, bg="white")
        row1_frame.pack(pady=2)
        
        row2_frame = tk.Frame(btn_frame, bg="white")
        row2_frame.pack(pady=2)

        self.add_btn = styled_btn(row1_frame, "Add Appointment", self.add_appointment, width=20)
        self.add_btn.grid(row=0, column=0, padx=4)

        self.view_btn = styled_btn(row1_frame, "Refresh View", self.refresh_table_and_statuses, width=20)
        self.view_btn.grid(row=0, column=1, padx=4)

        self.remove_btn = styled_btn(row2_frame, "Remove Appointment", self.remove_appointment_window, width=20)
        self.remove_btn.grid(row=0, column=0, padx=4)

        self.clear_btn = styled_btn(row2_frame, "Clear Form", self.clear_form, width=20)
        self.clear_btn.grid(row=0, column=1, padx=4)

        # Right Log Area
        log_card = tk.Frame(wrapper, bg="white", bd=1, relief="solid")
        log_card.place(relx=0.53, rely=0.05, relwidth=0.42, relheight=0.85)

        tk.Label(log_card, text="Appointment Log", bg="white",
                 fg=BLUE, font=("Segoe UI", 16, "bold")).pack(pady=8)

        # Status top area
        status_frame = tk.Frame(log_card, bg="white")
        status_frame.pack(fill="x", padx=8)

        # Create status labels with better layout
        self.present_var = tk.StringVar(value="Currently Serving: —")
        self.next_var = tk.StringVar(value="Next: —")
        self.waiting_var = tk.StringVar(value="Waiting: 0")
        self.done_var = tk.StringVar(value="Done: 0")

        # Present label (top row, full width) - Enhanced to show more details
        self.present_label = tk.Label(status_frame, textvariable=self.present_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 12, "bold"))
        self.present_label.grid(row=0, column=0, sticky="w", columnspan=3, pady=(0,5))
        
        # Next, Waiting, Done labels (second row, three columns)
        tk.Label(status_frame, textvariable=self.next_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 10)).grid(row=1, column=0, sticky="w")
        tk.Label(status_frame, textvariable=self.waiting_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 10)).grid(row=1, column=1, sticky="w", padx=(20,0))
        tk.Label(status_frame, textvariable=self.done_var, bg="white", fg=BLUE,
                 font=("Segoe UI", 10)).grid(row=1, column=2, sticky="w", padx=(20,0))

        # Treeview for appointments
        tree_frame = tk.Frame(log_card, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=8, pady=(10,8))

        cols = ("#","Customer","Service","Date","Time","Type","Status")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="browse")
        
        column_widths = {
            "#": 40, "Customer": 90, "Service": 90, 
            "Date": 70, "Time": 50, "Type": 60, "Status": 60
        }
        
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=column_widths.get(c, 80), anchor="center")
        
        # Configure tags for highlighting
        self.tree.tag_configure('present', background='#90EE90')  # Light green for present
        self.tree.tag_configure('next', background='#87CEEB')     # Light blue for next
        self.tree.tag_configure('waiting', background='white')    # White for waiting
        self.tree.tag_configure('done', background=GOLD)          # Gold for done
        
        self.tree.pack(side="left", fill="both", expand=True)

        tree_scroll = tk.Scrollbar(tree_frame, command=self.tree.yview)
        tree_scroll.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=tree_scroll.set)

        # Buttons below tree
        tree_btn_frame = tk.Frame(log_card, bg="white")
        tree_btn_frame.pack(pady=8)

        ttk.Button(tree_btn_frame, text="Show Details", 
                  command=self.show_selected_details, width=12).grid(row=0, column=0, padx=2)
        ttk.Button(tree_btn_frame, text="Mark as Present", 
                  command=self.mark_selected_present, width=12).grid(row=0, column=1, padx=2)
        ttk.Button(tree_btn_frame, text="Mark as Done", 
                  command=self.mark_selected_done, width=12).grid(row=0, column=2, padx=2)

        tk.Label(root, text="Tip: Click an appointment and press 'Show Details' to view it individually.",
                 bg="white", font=("Segoe UI", 8)).pack(side="bottom", pady=(4,8))

        # Kick off initial refresh and periodic updates
        self.refresh_table_and_statuses()
        self.root.after(30000, self.periodic_refresh)

    def update_clock(self):
        """Update the clock display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.clock_var.set(current_time)
        self.root.after(1000, self.update_clock)  # Update every second

    def show_calendar(self):
        """Show a simple calendar for date selection"""
        def set_date(day):
            selected_date = f"{current_year}-{current_month:02d}-{day:02d}"
            self.entry_date.delete(0, tk.END)
            self.entry_date.insert(0, selected_date)
            
            weekday = self.salon.get_weekday_from_date(selected_date)
            if weekday:
                self.entry_weekday.set(weekday)
            
            self.update_available_time_slots()
            top.destroy()

        def change_month(delta):
            nonlocal current_year, current_month
            current_month += delta
            if current_month > 12:
                current_month = 1
                current_year += 1
            elif current_month < 1:
                current_month = 12
                current_year -= 1
            update_calendar()

        def update_calendar():
            # Clear previous calendar
            for widget in cal_frame.winfo_children():
                widget.destroy()
            
            # Month and year header
            month_year_label.config(text=f"{calendar.month_name[current_month]} {current_year}")
            
            # Day headers
            days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
            for i, day in enumerate(days):
                tk.Label(cal_frame, text=day, bg="white", fg=BLUE, 
                        font=("Segoe UI", 9, "bold")).grid(row=0, column=i, padx=2, pady=2)
            
            # Get the calendar for the current month
            cal = calendar.monthcalendar(current_year, current_month)
            
            # Create day buttons
            for week_num, week in enumerate(cal):
                for day_num, day in enumerate(week):
                    if day != 0:
                        btn = tk.Button(cal_frame, text=str(day), bg="white", fg=BLUE,
                                      font=("Segoe UI", 9), width=3,
                                      command=lambda d=day: set_date(d))
                        btn.grid(row=week_num+1, column=day_num, padx=2, pady=2)
                        
                        # Highlight today
                        today = datetime.now()
                        if (current_year == today.year and 
                            current_month == today.month and 
                            day == today.day):
                            btn.config(bg=GOLD, fg=BLUE)

        BLUE = "#000080"
        GOLD = "#FFD700"
        
        top = tk.Toplevel(self.root)
        top.title("Select Date")
        top.geometry("300x280")
        top.configure(bg="white")
        top.transient(self.root)
        top.grab_set()
        
        # Navigation frame
        nav_frame = tk.Frame(top, bg="white")
        nav_frame.pack(pady=10)
        
        prev_btn = tk.Button(nav_frame, text="◀", bg=BLUE, fg="white",
                           font=("Segoe UI", 10), command=lambda: change_month(-1))
        prev_btn.pack(side="left", padx=10)
        
        month_year_label = tk.Label(nav_frame, text="", bg="white", fg=BLUE,
                                  font=("Segoe UI", 12, "bold"))
        month_year_label.pack(side="left", padx=20)
        
        next_btn = tk.Button(nav_frame, text="▶", bg=BLUE, fg="white",
                           font=("Segoe UI", 10), command=lambda: change_month(1))
        next_btn.pack(side="left", padx=10)
        
        # Calendar frame
        cal_frame = tk.Frame(top, bg="white")
        cal_frame.pack(pady=10)
        
        # Initialize with current month and year
        today = datetime.now()
        current_year = today.year
        current_month = today.month
        
        update_calendar()

    def on_date_changed(self, event=None):
        """Update weekday when date changes"""
        date_str = self.entry_date.get()
        if date_str:
            weekday = self.salon.get_weekday_from_date(date_str)
            if weekday:
                self.entry_weekday.set(weekday)
                self.update_available_time_slots()

    def on_service_selected(self, event=None):
        """When service is selected, update products and stylists"""
        service = self.entry_service.get()
        
        self.entry_product["values"] = self.service_products.get(service, [])
        if self.service_products.get(service):
            self.entry_product.set(self.service_products[service][0])
        
        stylists = self.salon.get_stylists_for_service(service)
        self.entry_stylist["values"] = stylists
        if stylists:
            # Set the first available stylist based on current date and time
            date = self.entry_date.get()
            time = self.entry_time.get()
            if date and time:
                available_stylist = self.salon.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    self.entry_stylist.set(available_stylist)
                else:
                    self.entry_stylist.set(stylists[0])
            else:
                self.entry_stylist.set(stylists[0])
            
        self.update_available_time_slots()

    def on_stylist_selected(self, event=None):
        """When stylist is selected, update available time slots"""
        self.update_available_time_slots()

    def on_type_changed(self, event=None):
        """When appointment type changes, update available time slots"""
        self.update_available_time_slots()

    def update_available_time_slots(self):
        """Update available time slots based on selected service, stylist, date and type"""
        service = self.entry_service.get()
        stylist = self.entry_stylist.get()
        date = self.entry_date.get()
        appointment_type = self.entry_type.get()
        
        if service and stylist and date and appointment_type == "Appointment":
            available_slots = self.salon.get_available_time_slots(stylist, date, service)
            self.entry_time["values"] = available_slots
            if available_slots:
                self.entry_time.set(available_slots[0])
            else:
                self.entry_time.set("")
                # Try to find an available stylist
                time = self.entry_time.get() or "09:00 AM"
                available_stylist = self.salon.get_available_stylist_for_service(service, date, time)
                if available_stylist:
                    self.entry_stylist.set(available_stylist)
                    messagebox.showinfo("Stylist Changed", 
                                      f"Original stylist not available. Changed to {available_stylist}.")
                    # Update time slots for the new stylist
                    available_slots = self.salon.get_available_time_slots(available_stylist, date, service)
                    self.entry_time["values"] = available_slots
                    if available_slots:
                        self.entry_time.set(available_slots[0])
                else:
                    messagebox.showwarning("No Slots", f"No available time slots for any stylist on {date}")
        else:
            # Time slots from 9:00 AM to 5:00 PM in 12-hour format
            self.entry_time["values"] = ["09:00 AM", "10:00 AM", "11:00 AM", "12:00 PM", 
                                        "01:00 PM", "02:00 PM", "03:00 PM", "04:00 PM", "05:00 PM"]

    def add_appointment(self):
        data = {
            "customer": self.entry_customer.get().strip(),
            "contact": self.entry_contact.get().strip(),
            "gender": self.entry_gender.get().strip(),
            "age": self.entry_age.get().strip(),
            "service": self.entry_service.get().strip(),
            "stylist": self.entry_stylist.get().strip(),
            "product": self.entry_product.get().strip(),
            "date": self.entry_date.get().strip(),
            "weekday": self.entry_weekday.get().strip(),
            "time": self.entry_time.get().strip(),
            "notes": self.entry_notes.get().strip(),
            "appointment_type": self.entry_type.get().strip(),
        }

        if "" in data.values():
            messagebox.showerror("Error", "Please complete all fields.")
            return

        result = self.salon.add_appointment(**data)

        if isinstance(result, dict):
            messagebox.showinfo("Success", f"{data['appointment_type']} added with {result['Stylist']}!")
            self.clear_form()
            self.refresh_table_and_statuses()
        else:
            messagebox.showerror("Error", result)

    def clear_form(self):
        for f in [
            self.entry_customer, self.entry_contact, self.entry_age,
            self.entry_date, self.entry_time, self.entry_notes
        ]:
            f.delete(0, tk.END)

        self.entry_gender.set("")
        self.entry_service.set("")
        self.entry_stylist.set("")
        self.entry_product.set("")
        self.entry_weekday.set("")
        self.entry_type.set("Appointment")
        
        # Reset to today's date
        self.entry_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.entry_weekday.set(datetime.now().strftime("%A"))

    def refresh_table_and_statuses(self):
        # Clear tree
        for row in self.tree.get_children():
            self.tree.delete(row)

        appts = self.salon.get_all_appointments()

        # Determine statuses relative to now
        now = datetime.now()

        present = None
        next_appt = None
        waiting = []
        done = []

        for a in appts:
            start = a["StartDT"]
            end = a["EndDT"]
            if start <= now < end and a.get("Status") != "Done":
                a["Status"] = "Present"
                if present is None:
                    present = a
            elif now < start and a.get("Status") != "Done":
                a["Status"] = "Waiting"
                waiting.append(a)
            elif a.get("Status") == "Done":
                a["Status"] = "Done"
                done.append(a)
            else:
                a["Status"] = "Done"
                done.append(a)

        # Determine "Next" as the earliest waiting
        if waiting:
            next_appt = min(waiting, key=lambda x: x["StartDT"])
            next_appt["Status"] = "Next"

        # Update treeview rows with appropriate tags
        for a in appts:
            status = a.get("Status", "Scheduled")
            time_display = a["StartDT"].strftime("%H:%M")
            date_display = a["StartDT"].strftime("%m/%d")
            
            # Determine tag based on status
            tag = ""
            if status == "Present":
                tag = "present"
            elif status == "Next":
                tag = "next"
            elif status == "Done":
                tag = "done"
            else:
                tag = "waiting"
            
            self.tree.insert("", "end", values=(
                a["AppointmentNumber"],
                a["Customer"],
                a["Service"],
                date_display,
                time_display,
                a["Type"],
                status
            ), tags=(tag,))

        # Update status labels with enhanced present information
        if present:
            current_serving = self.salon.get_currently_serving()
            if current_serving:
                present_text = f"Currently Serving: {current_serving['customer']} - {current_serving['service']} with {current_serving['stylist']}"
            else:
                present_text = f"Currently Serving: {present['Customer']} - {present['Service']} with {present['Stylist']}"
            self.present_var.set(present_text)
            # Highlight the present label
            self.present_label.config(fg="#FF0000", font=("Segoe UI", 12, "bold"))
        else:
            self.present_var.set("Currently Serving: —")
            self.present_label.config(fg=BLUE, font=("Segoe UI", 12, "bold"))

        if next_appt:
            self.next_var.set(f"Next: {next_appt['Customer']} at {next_appt['StartDT'].strftime('%H:%M')}")
        else:
            self.next_var.set("Next: —")

        # Fix waiting count - exclude the "Next" appointment from waiting count
        waiting_count = len(waiting)
        if next_appt and waiting_count > 0:
            waiting_count -= 1
            
        self.waiting_var.set(f"Waiting: {waiting_count}")
        self.done_var.set(f"Done: {len(done)}")

    def show_selected_details(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        if not vals:
            messagebox.showerror("Error", "Unable to read selection.")
            return

        appt_num = vals[0]
        appts = self.salon.get_all_appointments()
        appt = next((a for a in appts if str(a["AppointmentNumber"]) == str(appt_num)), None)
        if not appt:
            messagebox.showerror("Error", "Appointment not found.")
            return

        self.show_appointment_details(appt)

    def show_all_appointments(self):
        """Show all appointments in a detailed view"""
        appts = self.salon.get_all_appointments()
        if not appts:
            messagebox.showinfo("Info", "No appointments found.")
            return
            
        appts_sorted = sorted(appts, key=lambda x: x["StartDT"], reverse=True)
        
        win = tk.Toplevel(self.root)
        win.title("All Appointments")
        win.geometry("800x600")
        win.configure(bg="white")

        tk.Label(win, text="All Appointments", font=("Segoe UI", 18, "bold"), bg="white", fg="#000080").pack(pady=10)
        
        tree_frame = tk.Frame(win, bg="white")
        tree_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        cols = ("#", "Customer", "Service", "Stylist", "Date", "Time", "Type", "Status", "Price")
        tree = ttk.Treeview(tree_frame, columns=cols, show="headings", height=20)
        
        for col in cols:
            tree.heading(col, text=col)
            if col in ["Customer", "Service"]:
                tree.column(col, width=100)
            elif col == "Stylist":
                tree.column(col, width=100)
            else:
                tree.column(col, width=80)
                
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        for appt in appts_sorted:
            tree.insert("", "end", values=(
                appt["AppointmentNumber"],
                appt["Customer"],
                appt["Service"],
                appt["Stylist"],
                appt["StartDT"].strftime("%Y-%m-%d"),
                appt["StartDT"].strftime("%H:%M"),
                appt["Type"],
                appt.get("Status", "Scheduled"),
                f"₱{appt['Price']}"
            ))
            
        tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Button(win, text="Close", bg="#000080", fg="white", 
                 font=("Segoe UI", 12, "bold"), command=win.destroy).pack(pady=10)

    def show_appointment_details(self, appt):
        """Show appointment details in a popup"""
        win = tk.Toplevel(self.root)
        win.title(f"Appointment #{appt['AppointmentNumber']} Details")
        win.geometry("480x440")
        win.configure(bg="white")

        tk.Label(win, text=f"Appointment #{appt['AppointmentNumber']}", 
                font=("Segoe UI", 16, "bold"), bg="white", fg="#000080").pack(pady=10)
        
        info_frame = tk.Frame(win, bg="white")
        info_frame.pack(padx=12, pady=6, fill="both", expand=True)

        def make_row(parent, label, value, row):
            tk.Label(parent, text=label, bg="white", font=("Segoe UI", 11, "bold"), fg="#000080").grid(row=row, column=0, sticky="w", pady=6)
            tk.Label(parent, text=value, bg="white", font=("Segoe UI", 11)).grid(row=row, column=1, sticky="w", pady=6)

        start_str = appt["StartDT"].strftime("%Y-%m-%d %H:%M")
        end_str = appt["EndDT"].strftime("%Y-%m-%d %H:%M")

        make_row(info_frame, "Customer:", appt["Customer"], 0)
        make_row(info_frame, "Contact:", appt["Contact"], 1)
        make_row(info_frame, "Gender:", appt["Gender"], 2)
        make_row(info_frame, "Age:", appt["Age"], 3)
        make_row(info_frame, "Service:", appt["Service"], 4)
        make_row(info_frame, "Duration (hrs):", str(appt["DurationHours"]), 5)
        make_row(info_frame, "Price:", f"PHP {appt['Price']}", 6)
        make_row(info_frame, "Stylist:", f"{appt['Stylist']} ({appt.get('StylistRole', 'Stylist')})", 7)
        make_row(info_frame, "Product:", appt["Product"], 8)
        make_row(info_frame, "Type:", appt["Type"], 9)
        make_row(info_frame, "Start:", start_str, 10)
        make_row(info_frame, "End:", end_str, 11)
        make_row(info_frame, "Status:", appt.get("Status", "Scheduled"), 12)
        
        tk.Label(info_frame, text="Notes:", bg="white", font=("Segoe UI", 11, "bold"), fg="#000080").grid(row=13, column=0, sticky="nw", pady=6)
        notes_txt = tk.Text(info_frame, height=4, width=40, bg="white", bd=0, font=("Segoe UI", 10))
        notes_txt.grid(row=13, column=1, sticky="w", pady=6)
        notes_txt.insert("1.0", appt["Notes"])
        notes_txt.configure(state="disabled")

        tk.Button(win, text="Close", bg="#000080", fg="white", font=("Segoe UI", 12, "bold"),
                  command=win.destroy).pack(pady=12)

    def mark_selected_present(self):
        """Mark the selected appointment as Present"""
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        appt_num = vals[0]
        
        # Update the appointment status to "Present" in the database
        conn = self.salon.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE appointments SET status = 'Present' WHERE appointment_number = ?
        ''', (appt_num,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Marked", f"Appointment #{appt_num} marked as Present.")
        self.refresh_table_and_statuses()

    def mark_selected_done(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Info", "Please select an appointment in the list.")
            return
        vals = self.tree.item(sel[0], "values")
        appt_num = vals[0]
        appts = self.salon.get_all_appointments()
        appt = next((a for a in appts if str(a["AppointmentNumber"]) == str(appt_num)), None)
        if not appt:
            messagebox.showerror("Error", "Appointment not found.")
            return

        # Update the appointment status to "Done" in the database
        conn = self.salon.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE appointments SET status = 'Done' WHERE appointment_number = ?
        ''', (appt_num,))
        conn.commit()
        conn.close()

        messagebox.showinfo("Marked", f"Appointment #{appt['AppointmentNumber']} marked as Done.")
        self.refresh_table_and_statuses()

    def remove_appointment_window(self):
        BLUE = "#000080"
        GOLD = "#FFD700"
        win = tk.Toplevel(self.root)
        win.title("Remove Appointment")
        win.geometry("420x260")
        win.configure(bg="white")

        tk.Label(win, text="Remove Appointment",
                 font=("Segoe UI", 16, "bold"), bg="white", fg=BLUE).pack(pady=14)

        tk.Label(win, text="Enter Appointment Number:",
                 font=("Segoe UI", 12), bg="white", fg=BLUE).pack()

        entry = tk.Entry(win, width=20, font=("Segoe UI", 12))
        entry.pack(pady=10)

        def remove_now():
            number = entry.get().strip()
            if not number.isdigit():
                messagebox.showerror("Error", "Please enter a valid number.")
                return

            result = self.salon.remove_appointment(number)

            if result == "Success":
                messagebox.showinfo("Removed", "Appointment deleted successfully!")
                win.destroy()
                self.refresh_table_and_statuses()
            else:
                messagebox.showerror("Error", result)

        tk.Button(win, text="Remove",
                  bg=BLUE, fg="white", font=("Segoe UI", 12, "bold"),
                  width=18, command=remove_now).pack(pady=16)

    def periodic_refresh(self):
        self.refresh_table_and_statuses()
        self.root.after(30000, self.periodic_refresh)

# =====================================================
# LOGIN WINDOW (Blue & Gold Theme)
# =====================================================
class LoginWindow:
    def __init__(self, root, salon):
        BLUE = "#000080"      # Navy blue
        GOLD = "#FFD700"      # Gold
        
        self.root = root
        self.salon = salon
        root.title("Login")

        self.root.state("zoomed")
        self.root.configure(bg="white")

        tk.Label(root, text="Login to HAIR TODAY, DYE TOMORROW", font=("Segoe UI", 30, "bold"),
                 bg="white", fg=BLUE).pack(pady=60)

        tk.Label(root, text="Email:", font=("Segoe UI", 14),
                 bg="white", fg=BLUE).pack(pady=6)
        self.email_entry = tk.Entry(root, width=36, font=("Segoe UI", 12))
        self.email_entry.pack()

        tk.Label(root, text="Password:", font=("Segoe UI", 14),
                 bg="white", fg=BLUE).pack(pady=6)
        self.password_entry = tk.Entry(root, width=36, font=("Segoe UI", 12), show="*")
        self.password_entry.pack()

        login_btn = tk.Button(root, text="Login", width=20, bg=BLUE, fg="white",
                              font=("Segoe UI", 12, "bold"),
                              command=self.login)
        login_btn.pack(pady=30)

        root.bind("<Return>", lambda event: self.login())
        self.email_entry.bind("<Return>", lambda event: self.login())
        self.password_entry.bind("<Return>", lambda event: self.login())

    def login(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()

        if email == "amielsalon@gmail.com" and password == "salon2025":
            messagebox.showinfo("Success", "Login Successful!")
            self.root.destroy()
            main = tk.Tk()
            SalonGUI(main, self.salon)
            main.mainloop()
        else:
            messagebox.showerror("Error", "Invalid email or password.")

# =====================================================
# MAIN
# =====================================================
if __name__ == "__main__":
    salon_instance = Salon()
    root = tk.Tk()
    LoginWindow(root, salon_instance)
    root.mainloop()