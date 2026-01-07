# Blood Donation Management System (Rakthadhanam)

A full-stack web application built with Python (Flask) and SQLite to manage blood donations, hospital stocks, and emergency requests.

## Features

- **Donor Management**:
  - Registration and Login for blood donors.
  - **Dashboard**: Donors can update their availability status and last donation date.
  - **Availability Toggle**: Logic to prevent donations if the last donation was within 3 months.

- **Hospital Integration**:
  - Separate Registration and Login for Hospitals/Blood Banks.
  - **Stock Management Dashboard**: Hospitals can update their blood stock count in real-time.
  - **District-wise Mapping**: Hospitals are linked to specific districts.

- **Public Services**:
  - **Live Availability Search**: View blood stock aggregated by district.
  - **Emergency Requests**: Post and view urgent blood requirements (auto-expires after 'Date of Need').
  - **Camp & Volunteer Management**: Information on upcoming donation camps and volunteer registration.

## Tech Stack

- **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-Login.
- **Database**: SQLite.
- **Frontend**: HTML5, CSS3 (Custom Responsive Design), Jinja2 Templating.

## Installation & Setup

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/YOUR_USERNAME/blood-donation-system.git
    cd blood-donation-system
    ```

2.  **Create Custom Environment (Optional)**:
    ```bash
    python -m venv venv
    # Windows
    venv\Scripts\activate
    # Mac/Linux
    source venv/bin/activate
    ```

3.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the Application**:
    ```bash
    python app.py
    ```

5.  **Access**:
    Open your browser and visit `http://127.0.0.1:5000`.

## Usage

1.  **Register a Hospital**: Go to `/hospital/register` to create a hospital account.
2.  **Update Stock**: Login as a hospital and add blood units.
3.  **Search Stock**: Go to the "Blood Availability" page and select the hospital's district to see the updated count.
4.  **Register a Donor**: Create a donor account to manage personal availability.

## License

This project is for educational purposes.
