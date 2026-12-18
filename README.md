# SmartFind AI – AI-Based Product Recommendation System

This project is an AI-based product search and recommendation web application developed using Python and Flask. It provides users with a smart shopping experience by allowing them to search for products, explore related products, and receive personalized product recommendations.

## Project Overview

The main objective of this project is to improve the online shopping experience through intelligent product search and AI-based recommendation techniques.

## Features

### User Features:
- User Registration and Login.
- User Authentication and Session Management.
- Browse Available Products.
- Search Products by Name.
- Product Details.
- View Similar Products.
- Personalized Product Recommendations.
- Related Product Recommendations.
- Search History Tracking.
- Product View History Tracking.

### Admin Features:
- Admin Login.
- Admin Dashboard.
- Manage Application Data.
- Monitor Product Information.

### AI-Based Features:
- AI-Based Product Recommendations.
- Similar Product Detection.
- Related Product Recommendations.
- Personalized Recommendations Based on User Activity.
- Product Search with Synonym Support.
- Gemini API Integration.

### Additional Features:
- REST API Integration.
- MySQL Database Connectivity.
- External Product API Integration.
- Dynamic Product Display.
- Search and Recommendation Processing.

## Technologies Used

- Python
- Flask
- MySQL
- HTML5
- CSS3
- JavaScript
- REST API
- Google Gemini API
- Machine Learning

## Additional Python Modules Required

- Flask
- mysql-connector-python
- requests
- python-dotenv
- pandas
- scikit-learn
- google-genai

## Database Used

MySQL

**Database Name:** smartfind_ai

## Installation and Setup

### Step 1: Clone the Repository

```bash
git clone ADD_GITHUB_REPOSITORY_URL
```

### Step 2: Open the Project Directory

```bash
cd SmartFind-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the virtual environment:

```bash
venv\Scripts\activate
```

### Step 4: Install Required Packages

```bash
pip install -r requirements.txt
```

### Step 5: Configure MySQL Database

Create a MySQL database:

```sql
CREATE DATABASE smartfind_ai;
```

### Step 6: Configure Environment Variables

Create a `.env` file in the project root directory.

Add the following configuration:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=YOUR_MYSQL_PASSWORD
DB_NAME=smartfind_ai

GEMINI_API_KEY=YOUR_GEMINI_API_KEY

FLASK_SECRET_KEY=YOUR_FLASK_SECRET_KEY
```

Note: Keep your `.env` file private. Do not upload passwords, API keys, or secret keys to GitHub.

### Step 7: Run the Application

```bash
python app.py
```

Open your web browser and enter:

```text
http://127.0.0.1:5000/
```

## Project Structure

```text
SmartFind-AI/
│
├── database/
├── models/
├── routes/
├── services/
├── static/
│   ├── css/
│   └── js/
├── templates/
├── .gitignore
├── app.py
├── create_admin
├── requirements.txt
└── README.md
```

## Screenshots

### Home Page
<img width="960" height="540" alt="image" src="https://github.com/user-attachments/assets/530e668f-8364-489c-b88f-238f0f187177" />


### Product Search
<img width="960" height="540" alt="image" src="https://github.com/user-attachments/assets/3c99024b-621b-4273-ba0e-58a9e3d9821c" />


### Product Recommendations
<img width="960" height="540" alt="image" src="https://github.com/user-attachments/assets/8ec471b0-edf2-493d-9f72-c5797793442c" />

### Admin Dashboard
<img width="960" height="540" alt="image" src="https://github.com/user-attachments/assets/3124dc7b-70ad-419e-947e-602d22ab57c0" />
<img width="960" height="540" alt="image" src="https://github.com/user-attachments/assets/66c61405-ada2-4fe8-b996-80f7bbbcc21f" />


## Learning Outcomes

Through this project, I gained practical knowledge of:

- Python and Flask Web Development.
- REST API Development and Integration.
- MySQL Database Connectivity.
- AI-Based Recommendation Systems.
- Product Similarity and Related Recommendations.
- Personalized Recommendation Logic.
- Frontend and Backend Integration.
- External API Integration.
- Environment Variable Management.

## Future Enhancements

- Advanced AI-Based Product Recommendations.
- Improved Semantic Product Search.
- Enhanced Product Filtering.
- More Personalized Shopping Experiences.
- Integration of Additional Product APIs.

## Author

Priyanka Tarwade
