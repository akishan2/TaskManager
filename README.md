# TaskManager – Task Management Application

## 📌 Project Overview

TaskManager is a web-based task management application developed using Python and Flask.

It helps users organize their daily activities, manage tasks, set priorities, track deadlines, and monitor their productivity through a dashboard.

The application provides user authentication and a simple interface for managing personal tasks.

## ✨ Features

- **User Registration:** Create a new user account.
- **User Login:** Secure login with password hashing.
- **Task Management:** Add, edit, complete, and delete tasks.
- **Priority Management:** Assign High, Medium, or Low priority.
- **Due Dates:** Set deadlines for individual tasks.
- **Overdue Detection:** Identify tasks that have passed their deadlines.
- **Search:** Find tasks by their names.
- **Filters:** Filter tasks by priority and completion status.
- **Dashboard Analytics:** View task statistics and completion progress.
- **User-specific Tasks:** Keep tasks associated with individual accounts.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| SQLite | Database |
| HTML5 | Web page structure |
| CSS3 | Styling |
| Jinja2 | Dynamic HTML templates |
| Werkzeug | Password hashing |

## 📂 Project Structure

```text
TaskManager/
│
├── app.py
├── requirements.txt
├── .gitignore
│
├── templates/
│   ├── index.html
│   ├── edit.html
│   ├── login.html
│   └── register.html
│
└── static/
    └── style.css
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/akishan2/TaskManager.git
```

### 2. Navigate to the project directory

```bash
cd TaskManager
```

### 3. Create a virtual environment

```bash
python3 -m venv venv
```

### 4. Activate the virtual environment

**macOS / Linux:**

```bash
source venv/bin/activate
```

**Windows:**

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the application

```bash
python app.py
```

### 7. Open in your browser

```text
http://127.0.0.1:5001/
```

Register an account to start using TaskManager.

## 📊 Dashboard Analytics

The dashboard displays:

- Total Tasks
- Pending Tasks
- Completed Tasks
- Overdue Tasks
- Task Completion Percentage

## 🔐 Security

- Passwords are stored using password hashing.
- User sessions are used for authentication.
- Database queries use parameterized SQL statements.
- Users can access only their own assigned tasks.

## 🚀 Future Enhancements

- Task reminders and notifications.
- Calendar integration.
- Improved dashboard visualizations.
- Mobile-responsive interface.
- Online deployment.

## 👨‍💻 Developer

**Project Name:** TaskManager  
**Developer:** Krish  
**Repository:** https://github.com/akishan2/TaskManager

---

*TaskManager – Organize your tasks. Manage your time. Improve your productivity.*
