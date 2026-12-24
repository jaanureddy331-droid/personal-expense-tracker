# Personal Expense Tracker

## Project Overview
Personal Expense Tracker is a web-based application developed using Python and Flask. It helps users manage monthly expenses, track spending, and maintain a monthly budget.

## Technologies Used
- Python
- Flask
- Flask-SQLAlchemy
- SQLite
- HTML
- CSS
- JavaScript
## Reasons for Choosing Technologies

- Python: Simple, readable and suitable for application development.
- Flask: Lightweight framework for building web applications.
- SQLAlchemy: Simplifies database operations and management.
- SQLite: Lightweight database that requires no separate database server.
- HTML: Provides the structure of the web pages.
- CSS: Creates a clean and user-friendly interface.
## Features
- Add new expenses
- View expense history
- Edit existing expenses
- Delete expenses
- Search expenses by title
- Filter expenses by category
- Filter expenses by date range
- Set and update monthly budget
- View total spending and remaining budget
- View category-wise expense breakdown
- Display highest spending category
- Show warning when expenses exceed the budget

## Expense Categories
- Food
- Travel
- Shopping
- Bills
- Entertainment
- Others

## How to Run the Project

1. Install Python.

2. Download or clone the GitHub repository.

3. Open Command Prompt in the project folder.

4. Create a virtual environment:
   python -m venv venv

5. Activate the virtual environment:
   venv\Scripts\activate

6. Install dependencies:
   python -m pip install -r requirements.txt

7. Run the application:
   python -m flask --app app run --port 5000

8. Open your browser and visit:
   http://127.0.0.1:5000

9. Keep the terminal running while using the application.
## Database
SQLite is used to store expense records and monthly budget information.

## Testing
Testing details and test results are documented in TESTING.md.

## Assumptions
- Expenses are recorded in Indian Rupees (INR).
- Users enter valid expense dates.
- Each expense belongs to one predefined category.
- The monthly budget is entered by the user.

## Handling Duplicate Expenses
The application allows users to add expenses with the same title. Each expense is stored as a separate record, so legitimate repeated purchases are supported.

## Budget Reduction
If the monthly budget is reduced below the total expenses, the application displays an overspending warning.

## Future Improvements
- Add user login and registration.
- Add charts and graphical reports.
- Export expense reports to PDF or Excel.
- Add recurring expense tracking.

## Most Challenging Part
Implementing expense search, filtering, database operations, and automatic budget calculations was challenging. I tested each feature using sample expenses and corrected issues during development.

## AI Usage Disclosure
AI assistance was used to assist with code generation, application development, debugging, and documentation.

With AI guidance, I incorporated and modified code in app.py, HTML templates, CSS, and README documentation.

I manually tested expense creation, editing, deletion, search, filtering, budget calculations, and input validation.

I also downloaded the repository from GitHub, installed the dependencies in a fresh virtual environment, and verified the application's functionality.

## Author
BTech Information Technology Graduate

## Project Screenshots

The screenshots demonstrate the application's
features, expense management, monthly budget,
search and filtering, and responsive design.

[View Project Screenshots](screenshots/)

## Known Issues and Limitations

- The application is designed for single-user local use.
- User authentication is not implemented.
- Duplicate expenses are not automatically detected.
- Automated tests are not included, but manual functional testing has been completed.
- Cloud deployment is not currently included.
