\# SmartDesk – AI-Powered Helpdesk \& Ticket Management System



SmartDesk is a Django-based helpdesk application that helps organizations manage support tickets efficiently using AI-powered ticket categorization, priority prediction, and workload-based agent assignment.



\## Features



\- User authentication and role-based access (Employee, Agent, Admin)

\- Create, view, and manage support tickets

\- AI-powered ticket category prediction using Machine Learning

\- Automatic ticket priority suggestions

\- Workload-based agent assignment

\- Ticket comments and activity history

\- Notifications and audit logs

\- Admin and agent dashboards

\- AI analytics dashboard with prediction override tracking



\## Technology Stack



\- \*\*Backend:\*\* Python, Django

\- \*\*Database:\*\* MySQL

\- \*\*Frontend:\*\* HTML, CSS, JavaScript

\- \*\*Machine Learning:\*\* Scikit-learn, Pandas

\- \*\*Model Storage:\*\* Joblib

\- \*\*Charts:\*\* Chart.js

\- \*\*Version Control:\*\* Git and GitHub



\## Project Structure



```text

smartdesk/

├── accounts/

├── tickets/

├── notifications/

├── analytics/

├── assignments/

├── audit/

├── comments/

├── ai\_engine/

├── config/

├── templates/

├── manage.py

└── requirements.txt

```



\## Run Locally



1\. Clone the repository:



```bash

git clone https://github.com/emmu14/SmartDesk-AI-Helpdesk.git

```



2\. Open the project folder:



```bash

cd SmartDesk-AI-Helpdesk

```



3\. Create and activate a virtual environment:



```bash

python -m venv venv

```



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```

Linux / WSL:

```bash
source venv/bin/activate
```




4\. Install dependencies:



```bash

python -m pip install -r requirements.txt

```



5\. Create a `.env` file in the project root and configure your environment variables:



```env
SECRET_KEY=your-django-secret-key
DEBUG=True
ENVIRONMENT=development
ALLOWED_HOSTS=127.0.0.1,localhost
DB_NAME=smartdesk_db
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
```



6\. Create a MySQL database named `smartdesk_db`.

   Configure your database credentials in the `.env` file:
   - DB_NAME
   - DB_USER
   - DB_PASSWORD
   - DB_HOST
   - DB_PORT



7\. Apply migrations:



```bash

python manage.py migrate

```



8\. Create an administrator:



```bash

python manage.py createsuperuser

```



9\. Start the development server:



```bash

python manage.py runserver

```



Open the login page:

`http://127.0.0.1:8000/accounts/login/`

Register an account if you are a new user.



\## Run Tests



```bash

python manage.py test

```

## AI Model Setup

The trained AI model file (`ticket_model.pkl`) is generated locally and is not included in the Git repository.

After installing the project dependencies, generate the model by running:

```bash
python ai_engine/train.py
```

This command:
- Loads the training dataset.
- Trains the ticket classification model.
- Evaluates model performance.
- Saves the model to `ai_engine/models/ticket_model.pkl`.

## AI Model Note

The ticket classification model is an experimental portfolio implementation trained on a small sample dataset. Its current evaluation results should not be treated as proof of production-level accuracy. More training data and broader evaluation are needed.

## Project Status

Core application features implemented.

- Role-based authentication and permissions
- AI-powered ticket categorization
- Automatic priority suggestions
- Workload-based agent assignment
- Notifications and audit logging
- AI analytics dashboard
- 52 automated tests passing
- Production environment settings configured; deployment preparation ongoing

Deployment, HTTPS configuration, and further model evaluation remain pending.



## Developer



\*\*Emmanuvel Christin\*\*



GitHub: https://github.com/emmu14
