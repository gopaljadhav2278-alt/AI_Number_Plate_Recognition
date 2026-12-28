# AI Based Number Plate Recognition System 🚗

## 📌 Project Overview

The AI Based Number Plate Recognition System is a Python-based application that detects and recognizes vehicle registration numbers from uploaded images using Computer Vision and Optical Character Recognition (OCR).

The application provides a Streamlit-based user interface and stores recognized vehicle number records in a MySQL database.

## 🎯 Features

- Upload vehicle images through the web interface.
- Automatic number plate text recognition.
- OCR-based number extraction using EasyOCR.
- User login interface.
- Store recognized vehicle numbers in MySQL.
- View previously detected vehicle records.
- Dashboard to review detection history.

## 🛠️ Technologies Used

- Python
- Streamlit
- OpenCV
- EasyOCR
- MySQL
- Pandas
- NumPy

## 📂 Project Structure

```text
AI_Number_Plate_Recognition/
│
├── app.py
├── main.py
├── database.py
├── requirements.txt
├── images/
├── output/
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone Repository

```bash
git clone https://github.com/gopaljadhav2278-alt/AI_Number_Plate_Recognition.git
```

### 2. Open Project Folder

```bash
cd AI_Number_Plate_Recognition
```

### 3. Create Virtual Environment

```bash
python -m venv venv312
```

### 4. Activate Environment (Windows)

```bash
venv312\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run Application

```bash
python -m streamlit run app.py
```

## 🗄️ Database

MySQL is used to store recognized vehicle numbers, confidence values, and detection date and time.

Configure your database credentials securely before running the application.

## 👨‍💻 Developer

**Gopal Jadhav**

Aspiring Data Analyst | Python | SQL | Power BI

GitHub: https://github.com/gopaljadhav2278-alt

LinkedIn: https://linkedin.com/in/gopal-jadhav-11306b376

---

⭐ If you find this project interesting, feel free to explore the repository!
