A full-stack web application for managing patient records, built with FastAPI (backend) and Streamlit (frontend), featuring a responsive, dark-themed UI styled with Tailwind CSS. The system supports CRUD operations (Create, Read, Update, Delete) for patient data, including real-time BMI calculations and verdict categorization (e.g., Normal, Overweight). A Python script is included to generate a LinkedIn thumbnail for project promotion.

Features





📋 CRUD Operations: Create, view, edit, and delete patient records with input validation.



⚡ FastAPI Backend: Scalable API with JSON-based data persistence.



🎨 Streamlit Frontend: Intuitive, user-friendly interface for record management.



📱 Responsive Design: Optimized for desktop and mobile using Tailwind CSS.



🛡️ Robust Error Handling: Manages file operations and API errors effectively.



🖼️ LinkedIn Thumbnail: Generate a promotional thumbnail using Pillow.

Technologies





Backend: FastAPI, Pydantic



Frontend: Streamlit, Tailwind CSS (via CDN)



Data Storage: JSON (patients.json)



Thumbnail Generation: Python, Pillow



Dependencies: Managed via requirements.txt

File Structure

patient-record-system/
├── static/
│   ├── index.html           # FastAPI static landing page
│   └── linkedin_thumbnail.png  # Generated LinkedIn thumbnail
├── app.py                  # Streamlit frontend
├── main.py                 # FastAPI backend
├── patients.json           # Patient data storage
├── requirements.txt        # Python dependencies
├── generate_thumbnail.py   # LinkedIn thumbnail generation script
├── README.md              # This file
└── venv/                  # Virtual environment (local, not in repo)