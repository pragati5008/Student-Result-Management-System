# 🎓 Student Result Management System

A modern **Student Result Management System** developed using **Flask, SQLite, Bootstrap 5, and Python**. The application enables administrators to securely manage student records, upload student photos, view dashboard analytics, search students, export data, and print reports through a clean and responsive web interface.

---

## 📌 Project Overview

The Student Result Management System is a web-based application designed to simplify student record management. It provides an intuitive dashboard for administrators to perform CRUD (Create, Read, Update, Delete) operations on student records while maintaining data securely.

The system also supports student photo management, data export in multiple formats, dashboard analytics, pagination, and printable reports.

---

## ✨ Features

### 🔐 Authentication

* User Registration
* Secure Login
* Logout
* Change Password
* Password Hashing using Werkzeug
* Session Management

### 👨‍🎓 Student Management

* Add Student
* View Students
* Edit Student Details
* Delete Student
* Upload Student Photo
* Update Student Photo
* Automatic Old Photo Removal
* Search Student by Name
* Pagination

### 📊 Dashboard

* Total Students
* Total Courses
* Highest Marks
* Average Marks
* Recent Students
* Bar Chart
* Pie Chart

### 📁 Export

* Export to CSV
* Export to Excel
* Export to PDF
* Print Student Report

### 🎨 User Interface

* Responsive Bootstrap 5 Design
* Bootstrap Icons
* Flash Messages
* Modern Dashboard Cards
* Responsive Tables

---

## 🛠 Technologies Used

* Python 3.x
* Flask
* SQLite
* Bootstrap 5
* HTML5
* CSS3
* JavaScript
* Chart.js
* OpenPyXL
* ReportLab
* Pillow
* Werkzeug

---

## 📂 Project Structure

```text
StudentResultSystem/
│
├── app.py
├── database.py
├── students.db
├── requirements.txt
├── README.md
│
├── static/
│   ├── uploads/
│   ├── images/
│   ├── css/
│   └── js/
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── change_password.html
│   ├── add_student.html
│   ├── edit_student.html
│   ├── view_students.html
│   └── print_students.html
│
└── .gitignore
```

---

## ⚙ Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/StudentResultSystem.git
```

### 2. Navigate to the Project

```bash
cd StudentResultSystem
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Create the Database

```bash
python database.py
```

### 7. Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000
```

---

## 📸 Screenshots

Add screenshots of:

* Login Page
* Register Page
* Dashboard
* Add Student
* View Students
* Edit Student
* Dashboard Charts
* Export Options
* Print Report

---

## 🚀 Future Enhancements

* Student Login Portal
* Course Management
* Attendance Management
* Email Notifications
* Password Recovery
* Cloud Database Support
* Role-Based Access Control
* REST API Integration

---

## 👨‍💻 Author

**Pragati**

Bachelor of Technology (Computer Science & Engineering)

Rajkiya Engineering College, Kannauj

---

## 📄 License

This project is developed for educational and academic purposes.
