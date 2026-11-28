# AI Crop Analyze Platform

### AgriVision AI – AI-Powered Agricultural Intelligence Platform

**AgriVision AI** is an AI-assisted agricultural intelligence web application developed as part of a Problem-Based Learning (PBL) academic project.

The platform combines soil dataset management, AI-powered soil image analysis, soil profile exploration, crop suitability screening, analytics, and intelligent reporting to help users understand regional soil information and explore agricultural insights.

## 🔗 Live Demo

👉 **Live Demo:** [You can see the live demo here](PASTE_YOUR_LIVE_DEMO_LINK_HERE)

*Replace the placeholder with your deployed application URL.*

---

## 📌 Table of Contents

1. Project Overview
2. Objectives
3. Key Features
4. How the Application Works
5. Technology Stack
6. AI & Image Processing
7. Soil Intelligence System
8. Dashboard & Analytics
9. Database & Data Management
10. Project Structure
11. Installation & Setup
12. Environment Configuration
13. Running the Application
14. API Overview
15. Important Limitations
16. Future Improvements

---

## 1. Project Overview

**Project Name:** AI Crop Analyze Platform

**Application Name:** AgriVision AI

AgriVision AI is designed to bring soil-related information and AI-assisted image analysis together in one web-based platform.

The application allows users to create accounts, explore soil profiles using location-based filters, upload soil sample images, receive AI-generated visual observations, view regional soil characteristics, and generate detailed Soil Intelligence Reports.

The system uses an included India Soil Dataset stored in an Excel workbook and a local SQLite database to manage soil information and user activities.

AI-based image analysis is integrated through the OpenRouter API, while OpenCV is used for image-quality detection and enhancement.

The application also provides analytics dashboards, historical scan records, crop references, farming guidance, and marketplace listing generation.

## 2. Objectives

The main objectives of this project are:

- To develop an AI-assisted agricultural intelligence platform.
- To make regional soil information easier to access.
- To analyze uploaded soil sample images using an AI vision model.
- To identify visible image characteristics and provide AI-generated observations.
- To explore regional soil pH, moisture, soil types, and typical crops.
- To provide dataset-based soil improvement guidance.
- To generate crop suitability screening results using explainable indicators.
- To maintain user accounts, scan history, and search history.
- To visualize agricultural dataset information through charts and reports.
- To generate downloadable Soil Intelligence Reports.

## 3. Key Features

### A. User Authentication

- User registration and login.
- Session-based authentication.
- Secure password hashing.
- Logout functionality.
- User profile management.
- Password change functionality.
- Protected dashboard and application pages.

### B. Agricultural Dashboard

The dashboard provides an overview of available agricultural information.

It includes:

- Total soil records.
- States and Union Territories covered.
- Available soil types.
- Location and crop coverage.
- Recent soil scan activity.
- Latest search activity.

### C. Farm Metadata Search

Users can explore the included India Soil Dataset using different filters.

Available filters include:

- State / Union Territory.
- City.
- Crop.
- Soil type.

The application retrieves matching soil profiles from the SQLite database.

The displayed information can include:

- Soil type.
- Minimum, maximum, and average pH.
- pH classification.
- Minimum, maximum, and average moisture.
- Moisture classification.
- Typical crops associated with the selected location.

Search activities are recorded in the user's search history.

### D. AI Soil Image Analysis

Users can upload a soil sample image for AI-assisted visual analysis.

Supported image formats:

- JPG
- JPEG
- PNG
- WEBP

Maximum upload size: 8 MB.

The system:

1. Validates the uploaded image.
2. Checks its image quality.
3. Detects potentially blurry images using OpenCV.
4. Enhances blurry images when required.
5. Sends the image to the configured OpenRouter vision model.
6. Receives AI-generated visual observations and a confidence score.
7. Checks whether the uploaded image appears to contain soil.
8. Saves the completed scan and its associated results.

AI observations may describe visible characteristics such as colour, texture, and other visual features.

### E. Soil Intelligence Report

After a successful scan, users can access a dedicated Soil Intelligence Report.

The report provides:

- AI image classification confidence.
- Visual observations from the uploaded image.
- Regional soil profile information.
- pH and moisture indicators.
- Crop suitability screening.
- Potential soil-related issues.
- Evidence-based interpretations.
- Recommended field checks.
- Prioritized soil improvement actions.
- General dataset-based farming guidance.

Users can download the report as a PDF or use the browser's print/save as PDF functionality.

### F. Crop Suitability Screening

The platform provides indicative crop screening based on:

- Crops listed in the selected regional soil dataset.
- Regional average pH.
- Regional average moisture.
- Broad crop-specific pH and moisture screening ranges.

Where sufficient information is available, the application calculates an indicative screening score and displays an explanation.

These scores are screening indicators, not scientifically validated crop yield predictions.

### G. Analytics & Data Visualization

The Analytics section presents agricultural dataset information through interactive charts.

It includes:

- Soil type distribution.
- Soil pH classification.
- Soil moisture classification.
- State-wise coverage.
- Crop-related statistics.
- Filter-based agricultural analytics.

Chart.js is used to display the visualizations.

The charts use actual records from the included dataset rather than fabricated yield statistics.

### H. Scan & Search History

Users can access their previous activities.

The History section provides:

- Previous soil scans.
- Previous soil searches.
- Scan dates.
- Selected locations.
- Associated scan information.
- Saved AI observations and analysis results.

Search history and scan history are stored separately in the database and displayed together in the History interface.

### I. Crop & Farming Reference

The application includes a reference section with:

- Major crop information.
- Crop reference cards.
- Farming-related information.
- External educational and reading resources.

### J. Marketplace Ad Generator

The Marketplace section helps users prepare agricultural product listing content.

Users can provide information such as:

- Crop name.
- Farm size.
- Price.
- State.
- City.
- Contact information.

The application generates three editable marketplace listing formats.

Users can copy or save the generated listing content.

This feature generates listing text; it does not automatically publish listings to an external marketplace.

### K. Additional Features

- User profile management.
- Detailed analytics reports.
- Historical scan comparison.
- Regional soil recommendations.
- Automatic SQLite database snapshots.
- Excel backup exports.
- Responsive agricultural dashboard interface.

---

## 4. How the Application Works

The application follows a connected workflow between the frontend, Flask backend, SQLite database, image-processing services, and AI API.

### Step 1 – User Registration

A new user creates an account using their name, email address, and password.

The backend validates the information and stores the account in the SQLite database.

Passwords are stored as hashes rather than plain text.

### Step 2 – Login and Dashboard

After successful authentication, the user enters the AgriVision AI dashboard.

The dashboard retrieves agricultural dataset statistics and the user's recent activity.

### Step 3 – Search Soil Information

The user opens the Farm Metadata Search section and selects a state, city, crop, or soil type.

The Flask backend retrieves matching information from the SQLite database.

The application displays the corresponding regional soil profile.

### Step 4 – Upload Soil Image

The user selects and uploads a soil sample image.

The backend checks the file format, size, and image quality.

### Step 5 – Image Quality Processing

OpenCV checks image sharpness using Laplacian variance.

If an image is identified as potentially blurry, the system applies image enhancement operations, including:

- Noise reduction.
- CLAHE-based contrast enhancement.
- Image sharpening.

The processed image is then used for AI analysis.

### Step 6 – AI Image Analysis

The backend sends the image to the configured OpenRouter vision model.

The AI service returns structured information containing:

- Whether the image appears to contain soil.
- Image classification confidence.
- Visible image observations.

Images that fail the soil-image classification or configured confidence threshold are rejected.

### Step 7 – Regional Soil Information

When the user provides a state and city, the application retrieves the corresponding soil profile from its dataset.

This information is kept separate from the AI's visual observations.

### Step 8 – Soil Intelligence Generation

The platform combines the saved scan information, visual observations, and available regional dataset information to build a Soil Intelligence Report.

The report includes crop screening, potential issue reviews, and recommended actions.

### Step 9 – Save and View Results

The application stores the scan details and AI analysis in SQLite.

The user can revisit previous results through the History section and download the Soil Intelligence PDF.

---

## 5. Technology Stack

### Frontend

| Technology | Purpose |
|---|---|
| HTML5 | Application structure |
| CSS3 | Styling and responsive interface |
| JavaScript | Frontend functionality and API communication |
| Chart.js | Data visualization |

### Backend

| Technology | Purpose |
|---|---|
| Python | Main backend programming language |
| Flask | Web application and REST API |
| Flask-CORS | Cross-origin request configuration |
| SQLite | Database management |
| Python-dotenv | Environment configuration |
| Requests | OpenRouter API communication |

### AI & Image Processing

| Technology | Purpose |
|---|---|
| OpenRouter API | AI vision model integration |
| OpenCV | Image processing and blur detection |
| NumPy | Image array operations |
| Laplacian Variance | Image sharpness assessment |
| CLAHE | Local contrast enhancement |

### Data Management & Reporting

| Technology | Purpose |
|---|---|
| Pandas | Dataset processing |
| Excel / XLSX | India Soil Dataset |
| OpenPyXL | Excel reading and writing |
| ReportLab | PDF report generation |
| SQLite | Persistent application data |

---

## 6. AI & Image Processing

The project integrates AI-based image understanding with traditional image processing techniques.

### Image Blur Detection

The system uses OpenCV's Laplacian variance method to estimate image sharpness.

A configured threshold is used to identify potentially blurry images.

Images with a blur score below the threshold are marked for enhancement.

### Image Enhancement

When enhancement is required, the application performs:

1. Colour image denoising.
2. CLAHE-based local contrast improvement.
3. Unsharp masking for sharpening.
4. Image encoding in the original supported format.

### OpenRouter AI Integration

The OpenRouter API connects the Flask backend to a configurable vision-capable AI model.

The AI receives the uploaded soil image and returns a structured JSON response.

The response contains:

- `is_soil`
- `confidence`
- `observations`

The API key is configured on the backend and is not placed inside frontend JavaScript files.

---

## 7. Soil Intelligence System

The Soil Intelligence module is an important component of AgriVision AI.

It combines two separate information sources:

**1. AI Visual Analysis**

Information obtained from the uploaded image, such as visible colour, texture, and other observable characteristics.

**2. Regional Soil Dataset**

Location-based reference information, including soil type, pH, moisture, and typical crops.

Using these sources, the application builds a structured report containing:

- Executive summary.
- Visual evidence.
- Regional soil profile.
- Crop screening.
- Potential issues.
- Recommended field checks.
- Soil improvement action plan.
- Limitations and guidance.

The report is available through the application and as a downloadable PDF.

---

## 8. Dashboard & Analytics

The dashboard and analytics modules help users understand the available soil dataset.

The packaged dataset contains:

| Dataset Information | Available Records |
|---|---:|
| Soil-location records | 155 |
| States / Union Territories | 36 |
| Soil types | 8 |

These figures represent the dataset version included with this project.

The platform uses actual database records to generate agricultural statistics and visualizations.

---

## 9. Database & Data Management

The project uses SQLite for storing application information.

The primary database file is:

`database/agrivision.db`

### Main Database Tables

| Table | Purpose |
|---|---|
| users | Stores registered user accounts |
| soil_data | Stores regional soil profiles |
| soil_scans | Stores uploaded soil scan records |
| search_history | Stores previous search activities |
| analysis_results | Stores AI observations, confidence scores, and recommendations |

### Dataset Integration

The project includes:

`data/India_Soil_Dataset.xlsx`

The workbook contains a sheet named `Soil Data` used by the dataset importer.

The Python import script processes the Excel information and inserts or updates records in SQLite.

### Automatic Backup System

The backend includes an automatic backup service.

After supported database modifications, the system creates SQLite snapshots and Excel exports.

Backup files are stored inside:

`backend/backup/`

The backup system covers user records, soil data, scan history, analysis results, and search history.

**Important:** Backup files contain private account and application information. Keep them out of public repositories.

---

## 10. Project Structure

```text
AI-Crop-Analytics-Platfrom/
│
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── utils.py
│   ├── requirements.txt
│   │
│   ├── routes/
│   │   ├── auth.py
│   │   ├── soil.py
│   │   ├── scan.py
│   │   ├── analytics.py
│   │   ├── intelligence.py
│   │   ├── report.py
│   │   └── user.py
│   │
│   ├── services/
│   │   ├── ai_service.py
│   │   ├── blur_detection.py
│   │   ├── image_enhancement.py
│   │   ├── intelligence_service.py
│   │   ├── soil_service.py
│   │   └── backup_service.py
│   │
│   ├── uploads/
│   └── backup/
│
├── data/
│   └── India_Soil_Dataset.xlsx
│
├── database/
│   └── agrivision.db
│
├── frontend/
│   ├── css/
│   │   ├── style.css
│   │   ├── dashboard.css
│   │   └── login.css
│   │
│   ├── js/
│   │   ├── api.js
│   │   ├── auth.js
│   │   ├── dashboard.js
│   │   ├── search.js
│   │   ├── scan.js
│   │   ├── analytics.js
│   │   ├── history.js
│   │   ├── profile.js
│   │   ├── crop-reference.js
│   │   └── soil-intelligence.js
│   │
│   ├── login.html
│   ├── signup.html
│   ├── dashboard.html
│   ├── search-scan.html
│   ├── analytics.html
│   ├── history.html
│   ├── soil-intelligence.html
│   ├── recommendations.html
│   ├── crop-reference.html
│   ├── marketplace.html
│   ├── profile.html
│   ├── historical-comparison.html
│   ├── yield-projection.html
│   └── export-report.html
│
├── scripts/
│   └── import_dataset.py
│
├── .env.example
├── .gitignore
└── README.md
```

---

## 11. Installation & Setup

Follow these steps to run AgriVision AI on your local computer.

### Prerequisites

Install the following:

- Python 3.x
- Git
- A modern web browser
- Internet connection for OpenRouter AI analysis

### Step 1 – Clone the Repository

```bash
git clone https://github.com/mohitthapa09/AI-Crop-Analytics-Platfrom.git
```

Navigate into the project folder:

```bash
cd AI-Crop-Analytics-Platfrom
```

### Step 2 – Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it in Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3 – Install Dependencies

```bash
python -m pip install --upgrade pip
```

```bash
pip install -r backend\requirements.txt
```

This installs the Python dependencies required by the backend.

### Step 4 – Configure Environment Variables

Copy the environment example file:

```powershell
Copy-Item backend\.env.example backend\.env
```

Open `backend/.env` and configure your API key and secret.

### Step 5 – Import the Soil Dataset

The project includes the India Soil Dataset Excel workbook.

Run:

```bash
python scripts\import_dataset.py
```

The script imports the workbook into the SQLite database.

It can also be run again when you need to update the dataset.

### Step 6 – Start the Application

Run the Flask application from the project root:

```bash
python backend\app.py
```

### Step 7 – Open AgriVision AI

Open your browser and visit:

**http://127.0.0.1:5000/login**

Register a new account or log in to start using the application.

---

## 12. Environment Configuration

The backend requires environment variables for authentication and optional AI image analysis.

Example configuration:

```env
SECRET_KEY=your_long_random_secret_key

OPENROUTER_API_KEY=your_openrouter_api_key

OPENROUTER_MODEL=your_vision_capable_model

MIN_SOIL_CONFIDENCE=0.60

DATABASE_URL=

CORS_ORIGINS=*

FLASK_DEBUG=0
```

### Environment Variable Details

| Variable | Purpose |
|---|---|
| SECRET_KEY | Flask session security |
| OPENROUTER_API_KEY | OpenRouter API authentication |
| OPENROUTER_MODEL | Configured AI vision model |
| MIN_SOIL_CONFIDENCE | Minimum acceptable soil classification confidence |
| DATABASE_URL | Optional database path configuration |
| CORS_ORIGINS | Allowed cross-origin frontend origins |
| FLASK_DEBUG | Flask debug mode |

**Important:** Select an OpenRouter model that supports image input. The AI image analysis feature requires a valid API key and an available vision-capable model.

The application can be used for its dataset-based features without configuring the AI key, but AI image analysis will require it.

Never upload your actual `.env` file or API credentials to GitHub.

---

## 13. API Overview

The Flask backend exposes API endpoints for communication between the frontend and database.

| API Endpoint | Purpose |
|---|---|
| `/api/auth/signup` | User registration |
| `/api/auth/login` | User login |
| `/api/auth/logout` | User logout |
| `/api/auth/me` | Current user information |
| `/api/soil/states` | Available states |
| `/api/soil/cities` | Cities by state |
| `/api/soil/types` | Available soil types |
| `/api/soil/crops` | Available crops |
| `/api/soil/search` | Search soil profiles |
| `/api/soil/recommendations` | Dataset-based recommendations |
| `/api/scan/upload` | Upload and analyze soil image |
| `/api/scans` | Retrieve scan history |
| `/api/analytics` | Agricultural analytics |
| `/api/intelligence/{scan_id}` | Retrieve Soil Intelligence report |
| `/api/intelligence/{scan_id}/pdf` | Download Soil Intelligence PDF |
| `/api/user/profile` | User profile management |
| `/api/health` | Backend health check |

Most user-specific application endpoints require an authenticated session.

---

## 14. Important Limitations

The following limitations are important for understanding the actual capabilities of the project.

1. **Image Analysis:** AI analysis is limited to visible observations from uploaded images. It does not directly measure soil pH, moisture, NPK, organic carbon, or salinity.

2. **Regional Soil Data:** The pH and moisture values shown in the application are reference values from the selected regional dataset, not live measurements of the uploaded soil sample.

3. **Crop Screening:** Crop suitability scores are indicative heuristic screening results based on broad pH/moisture ranges. They are not scientifically validated crop suitability predictions.

4. **Yield Projection:** Actual yield forecasting is not currently implemented because the included dataset does not contain historical crop-yield records.

5. **Historical Comparison:** Historical comparison uses saved scans and associated regional dataset profiles. It does not represent measured changes in the soil over time.

6. **AI Accuracy:** AI-generated visual observations may not always be accurate. Important agricultural decisions should be supported by laboratory soil testing and professional agricultural guidance.

7. **Password Recovery:** Automated password-reset emails are not configured in the current version.

---

## 15. Future Improvements

Possible future improvements include:

- Integration of verified historical crop-yield datasets.
- Advanced machine learning models for crop suitability.
- Integration with live weather and agricultural information services.
- More comprehensive soil nutrient analysis through laboratory data integration.
- Enhanced AI-powered agricultural recommendations.
- Regional language support.
- Improved agricultural analytics and predictive reporting.
- Deployment with production-grade authentication and infrastructure.

---

## 16. Conclusion

AgriVision AI demonstrates how AI integration, image processing, database management, and web development can be combined to build an agricultural intelligence platform.

The project brings together regional soil dataset exploration, AI-assisted soil image analysis, image enhancement, crop screening, agricultural analytics, user activity management, and downloadable reporting.

Developed as an academic Problem-Based Learning (PBL) project, AI Crop Analyze Platform provides practical experience in full-stack development, Python backend engineering, AI API integration, image processing, and database-driven application development.

**AgriVision AI – Smarter Soil. Clearer Decisions.**