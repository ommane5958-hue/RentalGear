"""
RentalGear - Equipment Rental and Return System
Subject: Programming Using Python (CSE90D)
Roll No.: RJ1P24K1B58

Run:
    python rentalgear.py

This beginner-friendly console project uses:
- Lists and dictionaries
- Functions and classes
- JSON file handling
- datetime for rental dates
- try/except for input validation
"""

import json
import os
from datetime import datetime, date

DATA_FILE = "rentalgear_data.json"
DATE_FORMAT = "%Y-%m-%d"
LATE_FEE_PER_DAY = 100  # Example late fee; change if your faculty specifies another rate.


class RentalGear:
    def __init__(self):
        self.data = self.load_data()

    def default_data(self):
        return {
            "equipment": [
                {"id": 1, "name": "Laptop", "daily_rate": 500, "condition": "Good"},
                {"id": 2, "name": "Camera", "daily_rate": 300, "condition": "Good"},
                {"id": 3, "name": "Projector", "daily_rate": 400, "condition": "Good"},
                {"id": 4, "name": "Speaker", "daily_rate": 200, "condition": "Good"}
            ],
            "renters": [],
            "rentals": []
        }

    def load_data(self):
        if not os.path.exists(DATA_FILE):
            data = self.default_data()
            with open(DATA_FILE, "w", encoding="utf-8") as file:
                json.dump(data, file, indent=4)
            return data

        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
            # Ensure required sections exist.
            for key in ("equipment", "renters", "rentals"):
                data.setdefault(key, [])
            return data
        except (json.JSONDecodeError, OSError):
            print("Data file could not be read. Starting with sample data.")
            return self.default_data()

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(self.data, file, indent=4)

    @staticmethod
    def read_date(prompt):
        while True:
            value = input(prompt).strip()
            try:
                return datetime.strptime(value, DATE_FORMAT).date()
            except ValueError:
                print("Invalid date. Please use YYYY-MM-DD format, for example 2026-11-24.")

    @staticmethod
    def read_positive_number(prompt, number_type=int):
        while True:
            try:
                value = number_type(input(prompt).strip())
                if value <= 0:
                    print("Please enter a number greater than zero.")
                    continue
                return value
            except ValueError:
                print("Invalid input. Please enter a valid number.")

    def find_equipment(self, equipment_id):
        for item in self.data["equipment"]:
            if item["id"] == equipment_id:
                return item
        return None

    def list_equipment(self):
        print("\n--- EQUIPMENT LIST ---")
        if not self.data["equipment"]:
            print("No equipment found.")
            return

        print(f"{'ID':<5}{'Equipment':<18}{'Daily Rate':<15}{'Condition'}")
        print("-" * 55)
        for item in self.data["equipment"]:
            print(f"{item['id']:<5}{item['name']:<18}Rs. {item['daily_rate']:<11}{item['condition']}")

    def add_equipment(self):
        print("\n--- ADD EQUIPMENT ---")
        name = input("Equipment name: ").strip()
        if not name:
            print("Name cannot be empty.")
            return

        rate = self.read_positive_number("Daily rental rate (Rs.): ", float)
        new_id = max((item["id"] for item in self.data["equipment"]), default=0) + 1

        self.data["equipment"].append({
            "id": new_id,
            "name": name,
            "daily_rate": rate,
            "condition": "Good"
        })
        self.save_data()
        print(f"Equipment added successfully. Equipment ID: {new_id}")

    def is_available(self, equipment_id, start_date, end_date):
        for rental in self.data["rentals"]:
            if rental["equipment_id"] != equipment_id:
                continue
            if rental["status"] == "Returned":
                continue

            booked_start = datetime.strptime(rental["start_date"], DATE_FORMAT).date()
            booked_end = datetime.strptime(rental["due_date"], DATE_FORMAT).date()

            # Inclusive date overlap check prevents double booking.
            if start_date <= booked_end and end_date >= booked_start:
                return False
        return True

    def rent_equipment(self):
        print("\n--- RENT EQUIPMENT ---")
        self.list_equipment()

        try:
            equipment_id = self.read_positive_number("Enter equipment ID: ")
            equipment = self.find_equipment(equipment_id)
            if equipment is None:
                print("Equipment ID not found.")
                return

            renter_name = input("Renter name: ").strip()
            if not renter_name:
                print("Renter name cannot be empty.")
                return

            phone = input("Mobile number: ").strip()
            if not phone:
                print("Mobile number cannot be empty.")
                return

            start_date = self.read_date("Rental start date (YYYY-MM-DD): ")
            due_date = self.read_date("Expected return date (YYYY-MM-DD): ")

            if due_date < start_date:
                print("Return date cannot be before start date.")
                return
            if start_date < date.today():
                print("Start date cannot be in the past.")
                return

            if not self.is_available(equipment_id, start_date, due_date):
                print("Sorry! This equipment is already booked for these dates.")
                return

            days = (due_date - start_date).days + 1
            total_rent = days * float(equipment["daily_rate"])
            renter_id = max((r["id"] for r in self.data["renters"]), default=0) + 1
            rental_id = max((r["id"] for r in self.data["rentals"]), default=0) + 1

            self.data["renters"].append({
                "id": renter_id,
                "name": renter_name,
                "phone": phone
            })

            self.data["rentals"].append({
                "id": rental_id,
                "equipment_id": equipment_id,
                "renter_id": renter_id,
                "start_date": start_date.strftime(DATE_FORMAT),
                "due_date": due_date.strftime(DATE_FORMAT),
                "daily_rate": float(equipment["daily_rate"]),
                "rental_days": days,
                "total_rent": total_rent,
                "status": "Booked",
                "return_date": None,
                "return_condition": None,
                "late_fee": 0
            })

            self.save_data()
            print("\nBooking successful!")
            print(f"Rental ID: {rental_id}")
            print(f"Equipment: {equipment['name']}")
            print(f"Renter: {renter_name}")
            print(f"Rental days: {days}")
            print(f"Total rent: Rs. {total_rent:.2f}")

        except (ValueError, KeyError) as error:
            print(f"Could not complete booking: {error}")

    def return_equipment(self):
        print("\n--- RETURN EQUIPMENT ---")
        active = [r for r in self.data["rentals"] if r["status"] == "Booked"]
        if not active:
            print("There are no active rentals.")
            return

        self.show_rentals(active)
        rental_id = self.read_positive_number("Enter Rental ID to return: ")
        rental = next((r for r in active if r["id"] == rental_id), None)

        if rental is None:
            print("Active Rental ID not found.")
            return

        return_date = self.read_date("Actual return date (YYYY-MM-DD): ")
        due_date = datetime.strptime(rental["due_date"], DATE_FORMAT).date()

        if return_date < datetime.strptime(rental["start_date"], DATE_FORMAT).date():
            print("Return date cannot be before the rental start date.")
            return

        condition = input("Condition at return (Good/Damaged/Needs Repair): ").strip()
        if not condition:
            print("Please enter the equipment condition.")
            return

        late_days = max(0, (return_date - due_date).days)
        late_fee = late_days * LATE_FEE_PER_DAY

        rental["status"] = "Returned"
        rental["return_date"] = return_date.strftime(DATE_FORMAT)
        rental["return_condition"] = condition
        rental["late_fee"] = late_fee
        self.save_data()

        print("\nReturn recorded successfully!")
        print(f"Late days: {late_days}")
        print(f"Late fee: Rs. {late_fee:.2f}")
        print(f"Total amount: Rs. {float(rental['total_rent']) + late_fee:.2f}")
        print(f"Condition at return: {condition}")

    def show_rentals(self, rentals=None):
        if rentals is None:
            rentals = self.data["rentals"]

        print("\n--- RENTAL RECORDS ---")
        if not rentals:
            print("No rental records found.")
            return

        for rental in rentals:
            equipment = self.find_equipment(rental["equipment_id"])
            renter = next(
                (r for r in self.data["renters"] if r["id"] == rental["renter_id"]),
                {"name": "Unknown", "phone": "Unknown"}
            )
            equipment_name = equipment["name"] if equipment else "Deleted equipment"
            print("-" * 50)
            print(f"Rental ID: {rental['id']}")
            print(f"Equipment: {equipment_name}")
            print(f"Renter: {renter['name']} | Phone: {renter['phone']}")
            print(f"From: {rental['start_date']}  Due: {rental['due_date']}")
            print(f"Rent: Rs. {float(rental['total_rent']):.2f}")
            print(f"Status: {rental['status']}")
            if rental["status"] == "Returned":
                print(f"Returned on: {rental['return_date']}")
                print(f"Return condition: {rental['return_condition']}")
                print(f"Late fee: Rs. {float(rental['late_fee']):.2f}")

    def search_equipment(self):
        keyword = input("Enter equipment name to search: ").strip().lower()
        results = [
            item for item in self.data["equipment"]
            if keyword in item["name"].lower()
        ]
        if not results:
            print("No matching equipment found.")
            return
        print("\nSearch results:")
        for item in results:
            print(f"ID: {item['id']} | {item['name']} | Rs. {item['daily_rate']}/day | {item['condition']}")

    def menu(self):
        while True:
            print("\n" + "=" * 48)
            print("       RENTALGEAR - EQUIPMENT RENTAL SYSTEM")
            print("=" * 48)
            print("1. View Equipment")
            print("2. Add Equipment")
            print("3. Search Equipment")
            print("4. Rent Equipment / Book")
            print("5. Return Equipment")
            print("6. View All Rental Records")
            print("7. Exit")

            choice = input("Enter your choice (1-7): ").strip()

            if choice == "1":
                self.list_equipment()
            elif choice == "2":
                self.add_equipment()
            elif choice == "3":
                self.search_equipment()
            elif choice == "4":
                self.rent_equipment()
            elif choice == "5":
                self.return_equipment()
            elif choice == "6":
                self.show_rentals()
            elif choice == "7":
                self.save_data()
                print("Thank you for using RentalGear!")
                break
            else:
                print("Invalid choice. Please select 1 to 7.")


if __name__ == "__main__":
    app = RentalGear()
    app.menu()
