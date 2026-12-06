Energy Data Science Research Project



Battery Charging and Discharging Behavior in a Grid-Connected Photovoltaic Energy Management System



Project Information



Item| Details

Project Category| Pillar 10 – Smart Grid and Power Telemetry

Assigned Topic| GRD-04 – Peak Shaving Discharge

Programming Language| Python

Web Framework| Flask

Database| SQLite

Data Analysis| NumPy, Pandas, Matplotlib, Seaborn, Plotly



1\. Project Overview



This project analyzes battery charging and discharging behavior in a grid-connected photovoltaic energy management system. It uses operational data to examine the relationship between battery power, photovoltaic generation, electrical load, grid power, and battery state of charge.



The project also implements a Flask-based web application that allows users to register, log in, access the research dashboard, view data analysis results, and download research outputs.



2\. Research Objectives



The project aims to:



1\. Examine battery charging and discharging behavior using operational data.

2\. Classify battery operating conditions into charging, discharging, and idle modes.

3\. Analyze electrical load, photovoltaic generation, grid power, and battery state of charge.

4\. Identify statistical patterns and relationships among selected electrical variables.

5\. Present the analysis results through visualizations and a web-based research dashboard.



3\. Dataset Information



\- Dataset: PV\_Battery\_EMS\_Operational\_Dataset

\- Contributor: Jorge Mario Cespedes Piña

\- Version: 3

\- DOI: 10.17632/p4bvdjrgzr.3

\- License: Creative Commons Attribution 4.0 International (CC BY 4.0)



Dataset source:

https://data.mendeley.com/datasets/p4bvdjrgzr



The selected dataset contains one-minute operational measurements from a grid-connected photovoltaic energy management system with battery storage.



Selected Variables



Variable| Description

TIME| Timestamp of the recorded observation

P\_PV| Photovoltaic power

LOAD| Electrical load

P\_BAT| Battery power

P\_GRID| Grid power

SOC\_REAL| Actual battery state of charge



Battery Mode Classification



\- Charging: P\_BAT is less than zero.

\- Discharging: P\_BAT is greater than zero.

\- Idle: P\_BAT is equal to zero.



4\. Data Processing and Analysis



The data analysis pipeline performs the following operations:



1\. Loads the February dataset.

2\. Converts the TIME column into datetime format.

3\. Filters the observations from February 13 to February 28, 2019.

4\. Checks missing values and removes completely empty columns.

5\. Removes duplicate records.

6\. Classifies battery operating modes.

7\. Calculates descriptive statistics.

8\. Performs outlier analysis using the Interquartile Range (IQR) method.

9\. Generates a correlation matrix.

10\. Creates static visualizations and interactive Plotly visualizations.



Dataset Filtering Result



Description| Result

Selected period| February 13–28, 2019

Rows after filtering| 23,040

Missing values in selected variables| 0

Duplicate rows removed| 0



The six columns containing entirely missing values were identified during cleaning. These columns were not retained in the cleaned dataset.



5\. Web Application Features



The Flask application includes the following features:



\- Home page introducing the research project.

\- User registration and login.

\- Password hashing and password verification.

\- Duplicate email prevention.

\- Form validation and CSRF protection.

\- Role-based access for administrator and viewer accounts.

\- Protected research dashboard.

\- Research results and data preview.

\- Profile management and profile picture upload.

\- Static graphs and interactive visualizations.

\- Downloadable research outputs.

\- Logout confirmation and protected routes.



6\. Research Visualizations



The research dashboard presents six static visualizations:



1\. Battery Mode Distribution

2\. Average Load per Battery Mode

3\. Battery Power versus State of Charge

4\. Battery Power Box Plot

5\. Correlation Heatmap

6\. Electrical Load Time Series



It also includes two interactive Plotly visualizations:



\- Electrical Load and Battery Power Animation

\- Battery State of Charge Animation



Additionally, the dashboard includes two animated GIF visualizations generated from the operational dataset.



7\. Project Structure



The project is organized as follows:



Lab\_10\_Building\_Web\_Applications\_with\_Flask/

│

├── .gitignore

├── README.md

├── fix\_animations.py

├── .venv/

│

└── flask\_app/

&#x20;   ├── app.py

&#x20;   ├── forms.py

&#x20;   ├── models.py

&#x20;   ├── inspect\_dataset.py

&#x20;   ├── requirements.txt

&#x20;   │

&#x20;   ├── instance/

&#x20;   │

&#x20;   ├── venv/

&#x20;   │

&#x20;   ├── templates/

&#x20;   │   ├── 404.html

&#x20;   │   ├── about.html

&#x20;   │   ├── base.html

&#x20;   │   ├── contact.html

&#x20;   │   ├── home.html

&#x20;   │   ├── login.html

&#x20;   │   ├── logout.html

&#x20;   │   ├── profile.html

&#x20;   │   ├── register.html

&#x20;   │   ├── research.html

&#x20;   │   └── students.html

&#x20;   │

&#x20;   └── static/

&#x20;       ├── css/

&#x20;       │   └── style.css

&#x20;       ├── images/

&#x20;       ├── uploads/

&#x20;       └── research/

&#x20;           ├── Graphs (.png)

&#x20;           ├── Research outputs (.csv)

&#x20;           ├── Interactive visualizations (.html)

&#x20;           └── Animated visualizations (.gif)



Generated research files are stored in "flask\_app/static/research/". The SQLite database is stored in the Flask application's instance folder.



The virtual environment folders are local development resources and should not be included in the repository.



8\. Installation and Setup



Requirements



\- Python 3

\- pip

\- Visual Studio Code (recommended)



Step 1: Clone or Download the Repository



Download the project repository and open its main folder in Visual Studio Code.



Step 2: Create a Virtual Environment



python -m venv .venv



Step 3: Activate the Virtual Environment



For Windows PowerShell:



.\\.venv\\Scripts\\Activate.ps1



Step 4: Install Dependencies



pip install -r flask\_app/requirements.txt



Step 5: Configure the Dataset Path



Download the dataset from the Mendeley Data source.



The analysis script uses the following default dataset location:



Downloads/

└── PV\_Battery\_EMS\_Operational\_Dataset/

&#x20;   └── PV\_Battery\_EMS\_Operational\_Dataset/

&#x20;       └── Dataset/

&#x20;           └── 02.February/

&#x20;               └── february\_combined.csv



If the dataset is stored elsewhere, configure the "DATASET\_PATH" environment variable to point to the CSV file.



Step 6: Run the Data Analysis Pipeline



From the main project folder, run:



.\\.venv\\Scripts\\python.exe .\\flask\_app\\inspect\_dataset.py



The generated research outputs will be saved in:



flask\_app/static/research/



Step 7: Configure the Secret Key



Set a secure "SECRET\_KEY" environment variable before running the application. Do not publish the actual secret key in the repository.



For Windows PowerShell:



$env:SECRET\_KEY="replace-with-a-secure-random-secret"



Step 8: Run the Flask Application



From the main project folder, run:



.\\.venv\\Scripts\\python.exe .\\flask\_app\\app.py



Wait until the Flask development server starts. Then open a web browser and visit:



http://127.0.0.1:5000



To stop the Flask development server, press "Ctrl + C" in the terminal.



Note: Keep the terminal open while using the application. The Flask development server must remain running for the website to be accessible.



9\. Dependencies



The project uses the following Python packages:



\- Flask

\- Flask-WTF

\- Flask-SQLAlchemy

\- Flask-Login

\- email-validator

\- Pillow

\- NumPy

\- Pandas

\- Matplotlib

\- Seaborn

\- Plotly



All dependencies are listed in "flask\_app/requirements.txt".



10\. Security and Data Management



The application implements password hashing, login protection, form validation, CSRF protection, file upload validation, and role-based access control.



The SQLite database and uploaded profile pictures are excluded from version control through ".gitignore". The secret key should be configured through an environment variable and must not be committed to the repository.



11\. Limitations



The analysis is based on the selected dataset and filtered observation period. The results describe observed battery operating behavior and statistical relationships among the selected variables.



A correlation between two variables does not establish a causal relationship. Likewise, demonstrating peak shaving requires a clearly defined baseline or comparison condition.



12\. References



Cespedes Piña, J. M. (2026). PV\_Battery\_EMS\_Operational\_Dataset (Version 3). Mendeley Data. https://doi.org/10.17632/p4bvdjrgzr.3

