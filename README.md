# AI Crop Analyze Platform

### AgriVision AI – Agricultural Soil Analysis and Management

AgriVision AI is a web application developed as part of our college Problem-Based Learning (PBL) project.

The aim of this project is to make soil-related information easier to access and understand. The platform allows users to explore regional soil information, upload soil sample images for AI-assisted analysis, and access useful agricultural information in one place.

The application combines an India-focused soil dataset, image processing, AI integration, data visualization, and database management to provide an interactive agricultural information platform.

---

## Live Demo

**Explore the live application:**

https://ai-crop-analytics-platfrom.vercel.app/

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Project Team and Contributors](#2-project-team-and-contributors)
3. [Project Objectives](#3-project-objectives)
4. [Features](#4-features)
5. [How It Works](#5-how-it-works)
6. [Technologies Used](#6-technologies-used)
7. [AI and Image Processing](#7-ai-and-image-processing)
8. [Soil Intelligence Report](#8-soil-intelligence-report)
9. [Database and Dataset](#9-database-and-dataset)
10. [Public Repository Structure](#10-public-repository-structure)
11. [Installation and Setup](#11-installation-and-setup)
12. [Environment Configuration](#12-environment-configuration)
13. [Running the Application](#13-running-the-application)
14. [API Endpoints](#14-api-endpoints)
15. [Project Limitations](#15-project-limitations)
16. [Future Improvements](#16-future-improvements)
17. [Conclusion](#17-conclusion)

---

## 1. Project Overview

**Project Name:** AI Crop Analyze Platform  
**Application Name:** AgriVision AI  
**Project Category:** Problem-Based Learning (PBL)

AgriVision AI is designed to make soil-related information easier to explore and understand.

Users can search for soil information based on location, upload soil sample images, view AI-generated observations, and explore agricultural data through an interactive dashboard.

The application also includes a Soil Intelligence section that brings together image observations and information from the regional soil dataset.

### Main Application Capabilities

- Search soil information by state, city, crop, and soil type.
- Upload soil images for AI-assisted analysis.
- View regional soil information, including pH and moisture values.
- Explore crop references and indicative crop suitability.
- View soil-related analytics and charts.
- Save previous searches and soil scans.
- Generate soil reports in PDF format.
- Create agricultural product listings.

---

## 2. Project Team and Contributors

This project was developed by two active contributors, with responsibilities divided across frontend development, database management, and backend development.

| Name | Role | GitHub | LinkedIn |
|---|---|---|---|
| Mohit Thapa | Frontend Developer & Database Management | [GitHub](https://github.com/mohitthapa09) | [LinkedIn](https://www.linkedin.com/in/mohit-thapa-5a666a377/) |
| Bhumika Bisht | Backend Developer | [GitHub](https://github.com/bhumikabisht00) | [LinkedIn](https://www.linkedin.com/in/bhumika-bisht-174506377/) |

### Mohit Thapa – Frontend Developer & Database Management

**Main responsibilities:**

- Designed and developed the frontend of AgriVision AI.
- Created web pages using HTML5 and CSS3.
- Added interactive features using JavaScript.
- Worked on the dashboard, navigation, and overall user interface.
- Developed the soil search, image scanning, analytics, history, and report interfaces.
- Connected frontend pages with backend API services.
- Worked on database management and integration.
- Managed and organized the India Soil Dataset.
- Worked on importing and storing soil records.
- Handled the presentation and retrieval of dataset information across different application sections.

### Bhumika Bisht – Backend Developer

**Main responsibilities:**

- Worked on backend development using Python and Flask.
- Developed backend functionality for the application.
- Worked on API endpoints and frontend-backend communication.
- Handled backend request processing and application logic.
- Worked on user authentication and session management.
- Contributed to the soil image scanning and analysis workflow.
- Worked on backend integration with the OpenRouter API.

---

## 3. Project Objectives

The main purpose of this project was to create an agricultural application that brings soil information and AI-based image analysis together.

The main objectives are:

- Make regional soil information easier to search.
- Allow users to upload soil sample images.
- Use AI to identify whether an uploaded image appears to contain soil and describe its visible characteristics.
- Organize soil information in a structured database.
- Display regional soil pH, moisture, and soil-type information.
- Provide basic crop suitability screening.
- Present agricultural data through charts and analytics.
- Maintain user accounts and previous activities.
- Generate reports that help users understand the available information.

---

## 4. Features

### A. User Registration and Login

Users can create an account and log in to access the application.

The authentication system includes:

- User registration.
- Login and logout.
- Session-based authentication.
- Password hashing.
- User profile management.
- Password change functionality.

### B. Dashboard

The dashboard provides an overview of the available agricultural information.

It displays details such as:

- Total soil records.
- States and Union Territories covered.
- Available soil types.
- Location coverage.
- Crop-related dataset information.

### C. Farm Metadata Search

Users can search the included soil dataset using different filters.

**Available filters:**

- State or Union Territory.
- City.
- Crop.
- Soil type.

After selecting the filters, the application displays matching soil information, such as:

- Soil type.
- Minimum, maximum, and average pH.
- pH classification.
- Minimum, maximum, and average moisture.
- Moisture classification.
- Typical crops associated with the selected location.

Search activity is also saved in the user's history.

### D. AI Soil Image Analysis

Users can upload a soil sample image to receive AI-assisted visual observations.

**Supported formats:**

- JPG
- JPEG
- PNG
- WEBP

**Maximum upload size:** 8 MB.

The application checks the uploaded image and processes it before sending it to the configured OpenRouter vision model.

The AI response can include:

- Whether the image appears to contain soil.
- A confidence score.
- Visible soil colour.
- Texture observations.
- Other visible characteristics.

### E. Soil Intelligence Report

After a successful soil scan, users can open a detailed Soil Intelligence Report.

It brings together the AI's image observations and the regional information available in the dataset.

The report includes:

- A summary of the scan.
- AI-generated visual observations.
- Regional soil information.
- pH and moisture indicators.
- Indicative crop screening.
- Potential soil-related issues.
- Suggested field checks.
- Soil improvement actions.

Users can also download the report as a PDF.

### F. Crop Suitability Screening

The application provides an indicative screening of crops using available regional information.

It considers:

- Crops listed for the selected location.
- Regional average soil pH.
- Regional average moisture.
- Broad crop-specific pH and moisture reference ranges.

Where sufficient information is available, the application displays a screening score along with an explanation.

These scores are only indicative. They should not be treated as scientifically verified crop predictions.

### G. Analytics and Charts

The Analytics section helps users understand the information stored in the soil dataset.

It includes:

- Soil type distribution.
- Soil pH classification.
- Soil moisture classification.
- State-wise dataset coverage.
- Crop-related statistics.
- Filter-based analytics.

Chart.js is used to display the charts.

### H. Scan and Search History

Users can revisit their previous application activities.

The History section includes:

- Previous soil scans.
- Previous soil searches.
- Scan dates.
- Selected locations.
- Saved AI observations.
- Related soil information.

### I. Crop Reference

The Crop Reference section provides useful crop-related information.

It includes:

- Crop information cards.
- Crop images.
- External educational resources.
- General agricultural references.

### J. Marketplace Ad Generator

The Marketplace section helps users prepare agricultural product listings.

Users can enter details such as crop name, farm size, price, location, and contact information.

The application generates three editable listing formats. Users can copy or save the generated content.

It prepares listing text but does not automatically publish it on external marketplaces.

---

## 5. How It Works

The application follows a simple workflow.

**Step 1 – Create an Account**

Users register and log in to access their dashboard.

**Step 2 – Explore Soil Information**

Users can select their state, city, crop, or soil type to find matching information from the included dataset.

**Step 3 – Upload a Soil Image**

Users upload a soil sample image in one of the supported formats.

**Step 4 – Image Processing**

The backend checks image quality using OpenCV. Images identified as potentially blurry can be enhanced before AI analysis.

**Step 5 – AI Analysis**

The image is sent to the configured OpenRouter vision model. The model returns information about the visible image characteristics and whether it appears to contain soil.

**Step 6 – View Soil Information**

The application retrieves regional soil information from the configured database when location details are available.

**Step 7 – Generate the Report**

The Soil Intelligence module combines the AI observations with regional dataset information to prepare a report.

**Step 8 – Save the Results**

The scan and its associated information are stored in the database. Users can view their previous activities in the History section.

---

## 6. Technologies Used

The project uses the following technologies.

### Frontend

| Technology | Usage |
|---|---|
| HTML5 | Creating web pages |
| CSS3 | Page styling and layouts |
| JavaScript | Interactive features and API communication |
| Chart.js | Charts and data visualization |

### Backend

| Technology | Usage |
|---|---|
| Python | Backend programming |
| Flask | Web application and API development |
| Flask-CORS | Cross-origin request configuration |
| Requests | API communication |
| Python-dotenv | Environment configuration |

### Database and Hosting

| Technology | Usage |
|---|---|
| SQLite | Database used during initial local development |
| PostgreSQL | Database engine used by the live application |
| Neon | Cloud platform hosting the production PostgreSQL database |
| Vercel | Application deployment and hosting |

### AI and Image Processing

| Technology | Usage |
|---|---|
| OpenRouter API | Connecting to a vision-capable AI model |
| OpenCV | Image processing |
| NumPy | Image array operations |
| Laplacian Variance | Checking image sharpness |
| CLAHE | Improving image contrast |

### Data and Reporting

| Technology | Usage |
|---|---|
| Pandas | Dataset processing |
| Excel (XLSX) | Soil dataset storage |
| OpenPyXL | Excel file operations |
| ReportLab | Generating PDF reports |

---

## 7. AI and Image Processing

AI integration is used for analysing uploaded soil images and generating visual observations.

Before sending an image for analysis, the application checks its quality using OpenCV.

### Image Quality Checking

The application uses Laplacian variance to estimate image sharpness and identify potentially blurry images.

### Image Enhancement

When an image needs enhancement, the system can apply:

- Noise reduction.
- CLAHE-based contrast enhancement.
- Image sharpening.

### AI Integration

The application uses the OpenRouter API to communicate with a configured vision-capable model.

The model returns a structured response containing:

- `is_soil`
- `confidence`
- `observations`

The backend checks the response and applies the configured minimum confidence threshold.

The API key is maintained on the backend rather than exposed in frontend JavaScript.

---

## 8. Soil Intelligence Report

The Soil Intelligence section is designed to make the results of a soil scan easier to understand.

It uses two separate sources of information:

**AI image observations:** Information about visible characteristics in the uploaded image.

**Regional soil dataset:** Existing soil information associated with the selected location.

The report displays these separately so that users can understand which information came from the image analysis and which came from the dataset.

It also includes crop screening, possible soil-related issues, suggested field checks, and a prioritized improvement plan.

A downloadable PDF version is available.

---

## 9. Database and Dataset

AgriVision AI has used two database technologies during its development and deployment.

### Database Development and Migration

**SQLite – Initial Development**

During the initial development phase, SQLite was used for local database management. It provided a simple way to store and manage application information during development.

**Neon PostgreSQL – Live Application**

For live deployment, the application was migrated to PostgreSQL hosted on Neon.

The deployed application connects to the Neon database through the `DATABASE_URL` environment variable. This allows the live website to access its production data through a cloud-hosted database instead of depending on a local SQLite database file.

### Database Technologies

| Technology | Purpose |
|---|---|
| SQLite | Used during initial local development |
| PostgreSQL | Database engine used by the live application |
| Neon | Cloud platform hosting the production database |

### Main Application Data

The application manages information such as:

- User accounts.
- Regional soil records.
- Soil scan records.
- Search history.
- AI analysis results.
- Application-related information.

### India Soil Dataset

The project includes an Excel workbook:

`data/India_Soil_Dataset.xlsx`

The workbook contains a sheet named `Soil Data`, which is used by the dataset import process.

The included dataset version contains:

| Information | Count |
|---|---:|
| Soil-location records | 155 |
| States and Union Territories | 36 |
| Soil types | 8 |

These figures describe the dataset version used for this project.

The dataset records have been imported into the production Neon PostgreSQL database.

### Database Security

Production database credentials are maintained through environment variables and are not included in the public repository.

Local database files, user uploads, and generated database backups are excluded from the public Git repository.

---

## 10. Public Repository Structure

The following structure represents the main application source files intended for the public GitHub repository. Private environment files, local databases, user uploads, generated backups, and installed packages are excluded.

```text
AI-Crop-Analytics-Platfrom/
│
├── README.md
├── .gitignore
├── .env.example
├── .python-version
├── package.json
├── package-lock.json
├── requirements.txt
├── pyproject.toml
├── vercel.json
│
├── backend/
│   ├── .env.example
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── performance_test.py
│   ├── utils.py
│   │
│   ├── routes/
│   │   ├── analytics.py
│   │   ├── auth.py
│   │   ├── intelligence.py
│   │   ├── report.py
│   │   ├── scan.py
│   │   ├── soil.py
│   │   └── user.py
│   │
│   └── services/
│       ├── ai_service.py
│       ├── backup_service.py
│       ├── blur_detection.py
│       ├── blur_service.py
│       ├── image_enhancement.py
│       ├── intelligence_service.py
│       └── soil_service.py
│
├── data/
│   ├── India_Soil_Dataset.xlsx
│   ├── DATASET_STATUS.txt
│   └── README.txt
│
├── frontend/
│   ├── css/
│   ├── js/
│   ├── analytics.html
│   ├── crop-reference.html
│   ├── dashboard.html
│   ├── export-report.html
│   ├── historical-comparison.html
│   ├── history.html
│   ├── login.html
│   ├── marketplace.html
│   ├── profile.html
│   ├── recommendations.html
│   ├── search-scan.html
│   ├── signup.html
│   ├── soil-intelligence.html
│   └── yield-projection.html
│
└── scripts/
    ├── import_dataset.py
    └── import_soil_to_neon.py
```

### Folder and File Explanation

| Folder / File | Description |
|---|---|
| `README.md` | Project documentation, features, and setup instructions |
| `.gitignore` | Specifies files and folders that Git should ignore |
| `.env.example` | Example environment configuration |
| `.python-version` | Python version configuration |
| `requirements.txt` | Python package dependencies |
| `package.json` | Node.js project configuration |
| `package-lock.json` | Node.js dependency lock file |
| `pyproject.toml` | Python project and tooling configuration |
| `vercel.json` | Vercel deployment configuration |
| `backend/` | Contains the Flask backend application |
| `backend/app.py` | Main application entry point |
| `backend/config.py` | Application configuration |
| `backend/database.py` | Database connection and database operations |
| `backend/models.py` | Database models and data structures |
| `backend/routes/` | API endpoints for authentication, soil search, scanning, analytics, reports, and user operations |
| `backend/services/` | Application services for AI analysis, image processing, soil information, and reporting |
| `backend/utils.py` | Shared backend utility functions |
| `backend/performance_test.py` | Backend performance testing utility |
| `data/` | Contains the soil dataset and related documentation |
| `frontend/` | Contains website pages and frontend assets |
| `frontend/css/` | Stylesheets for the website |
| `frontend/js/` | JavaScript files for frontend interactions and API communication |
| `scripts/` | Contains scripts for importing and managing soil dataset information |
| `scripts/import_dataset.py` | Dataset import script used during the initial development workflow |
| `scripts/import_soil_to_neon.py` | Script for importing soil records into the Neon PostgreSQL database |

### Files Excluded from the Public Repository

The following files and folders are kept outside the public repository:

- `.env`, `.env.local`, and `backend/.env` – private environment configuration and credentials.
- `*.db`, `*.sqlite`, and `*.sqlite3` – local database files.
- `backend/uploads/` – user-uploaded files.
- `backend/backup/` – generated database and Excel backups.
- `.venv/` and `venv/` – Python virtual environments.
- `node_modules/` – installed Node.js packages.
- `__pycache__/` – Python cache files.
- `.vercel/` – local Vercel configuration.

The `.gitignore` file helps prevent these files from being added to Git.

---

## 11. Installation and Setup

Follow these steps to run the project on your local computer.

### Requirements

- Python 3.x compatible with the project dependencies.
- Git.
- Node.js and npm, if required by the frontend tooling.
- A web browser.
- Internet connection for AI image analysis and access to the configured Neon database.

### Step 1 – Clone the Repository

```bash
git clone https://github.com/mohitthapa09/AI-Crop-Analytics-Platfrom.git
```

### Step 2 – Open the Project Folder

```bash
cd AI-Crop-Analytics-Platfrom
```

### Step 3 – Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 4 – Install Python Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the project dependencies:

```bash
pip install -r requirements.txt
```

### Step 5 – Configure Environment Variables

Copy the backend environment example:

```powershell
Copy-Item backend\.env.example backend\.env
```

Open `backend/.env` and configure the required environment variables.

Use your own credentials. Never publish actual API keys or database connection strings.

### Step 6 – Configure Neon PostgreSQL

To connect your local application to the production database, configure the `DATABASE_URL` with your Neon PostgreSQL connection string.

Keep this connection string private.

### Step 7 – Start the Application

```bash
python backend\app.py
```

### Step 8 – Open the Application

Open your browser and visit:

```text
http://127.0.0.1:5000/login
```

Register an account or log in to use AgriVision AI.

---

## 12. Environment Configuration

The backend uses environment variables for application configuration and AI integration.

### Example `backend/.env` Configuration

```env
SECRET_KEY=your_long_random_secret_key

OPENROUTER_API_KEY=your_openrouter_api_key

OPENROUTER_MODEL=openai/gpt-4o-mini

MIN_SOIL_CONFIDENCE=0.60

DATABASE_URL=your_neon_postgresql_connection_string

CORS_ORIGINS=your_allowed_frontend_origin

FLASK_DEBUG=0
```

### Configuration Details

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Flask session security |
| `OPENROUTER_API_KEY` | OpenRouter API authentication |
| `OPENROUTER_MODEL` | AI model configuration |
| `MIN_SOIL_CONFIDENCE` | Minimum image classification confidence |
| `DATABASE_URL` | Neon PostgreSQL connection string |
| `CORS_ORIGINS` | Allowed cross-origin origins |
| `FLASK_DEBUG` | Flask debug setting |

Use a vision-capable model for image analysis.

The actual `.env` file contains private configuration and should never be uploaded to a public GitHub repository. Only example configuration files containing placeholder values should be shared.

---

## 13. Running the Application

After installing the dependencies and configuring the environment:

1. Activate the Python virtual environment.
2. Configure the required environment variables.
3. Ensure the application can connect to the configured database.
4. Start the Flask application.
5. Open `http://127.0.0.1:5000/login` in your browser.

The Flask server handles the frontend pages and backend API requests.

The live application uses Neon PostgreSQL as its production database.

---

## 14. API Endpoints

The backend provides API endpoints for different application features.

| Endpoint | Method | Purpose |
|---|---|---|
| `/api/health` | GET | Backend health check |
| `/api/auth/signup` | POST | User registration |
| `/api/auth/login` | POST | User login |
| `/api/auth/logout` | POST | User logout |
| `/api/auth/me` | GET | Current user information |
| `/api/soil/states` | GET | Available states |
| `/api/soil/cities` | GET | Available cities |
| `/api/soil/types` | GET | Available soil types |
| `/api/soil/crops` | GET | Available crops |
| `/api/soil/search` | GET | Soil information search |
| `/api/soil/recommendations` | GET | Soil recommendations |
| `/api/soil/history` | GET | Search history |
| `/api/scan/upload` | POST | Upload soil image |
| `/api/scans` | GET | Retrieve scan history |
| `/api/analytics` | GET | Agricultural analytics |
| `/api/intelligence/{scan_id}` | GET | Soil Intelligence report |
| `/api/intelligence/{scan_id}/pdf` | GET | Download PDF report |
| `/api/export/{scan_id}` | GET | Export scan report |
| `/api/user/profile` | GET / PUT | User profile |
| `/api/user/password` | POST | Change password |

Most user-specific endpoints require an authenticated session.

---

## 15. Project Limitations

There are a few things to keep in mind when using the application:

- AI image analysis is based on visible image characteristics. It cannot directly measure soil pH, moisture, NPK, salinity, or organic carbon from a normal photograph.
- Soil pH and moisture values displayed for a location come from the available dataset. They are not live measurements of the uploaded sample.
- Crop suitability scores are indicative screening results, not guaranteed predictions of crop performance.
- The current dataset does not provide the historical crop-yield records required for validated yield forecasting.
- AI-generated observations may sometimes be inaccurate.
- For actual farming decisions, users should consider laboratory soil testing and advice from agricultural experts.

---

## 16. Future Improvements

There is scope to improve the application further.

Some possible additions include:

- Adding more verified regional soil datasets.
- Improving crop suitability screening.
- Integrating live weather information.
- Adding more detailed soil nutrient information.
- Improving AI-based soil image analysis.
- Supporting additional regional languages.
- Adding more agricultural analytics.
- Improving deployment and application security.

---

## 17. Conclusion

AI Crop Analyze Platform was developed as a practical PBL project to explore how web development, database management, image processing, and AI integration can be used in agriculture.

Through AgriVision AI, users can search regional soil information, upload soil images, view AI-generated observations, explore agricultural data, and generate soil reports.

The project also provided practical experience with frontend development, Python, Flask, SQLite, PostgreSQL, Neon, API integration, and dataset management.

The project represents our attempt to build a useful agricultural application while applying the technical concepts learned during our academic coursework.

---

**Project:** AI Crop Analyze Platform  
**Application:** AgriVision AI  
**Developed as:** College Problem-Based Learning (PBL) Project