# 🏍️ BikeBazaar — Bike Buying Website

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green?logo=mongodb)
![Razorpay](https://img.shields.io/badge/Razorpay-Payment-blue?logo=razorpay)
![Render](https://img.shields.io/badge/Hosted-Render-purple?logo=render)
![License](https://img.shields.io/badge/License-MIT-yellow)

> A full-featured bike buying platform built with **Flask + MongoDB + Razorpay**.  
> Browse, compare, wishlist, review, book, and **pay** for bikes — all in one place.

🌐 **Live Demo:** [https://bikebazaar.onrender.com](https://bikebazaar.onrender.com)

---

## 📸 Screenshots

| Home Page | Bike Listing | Payment Checkout |
|---|---|---|
| Featured bikes & search | Filter by brand/type/price | Razorpay integration |

---

## ✨ Features

| Feature | Details |
|---|---|
| 🏠 Home Page | Featured bikes, banner, hero search |
| 🏍️ Bike Listings | All bikes with pagination & sort |
| 🔍 Search & Filter | By brand, price range, type |
| ⚖️ Compare Bikes | Compare up to 3 bikes side-by-side |
| ⭐ Reviews & Ratings | 1–5 star reviews stored in MongoDB |
| 👤 Authentication | Register, login, session management |
| ❤️ Wishlist | Save favourite bikes (AJAX toggle) |
| 📩 Contact/Inquiry | Inquiry form → MongoDB |
| 💳 Payment Gateway | Razorpay integration + Demo mode |
| 🛒 Book a Bike | Test ride / purchase / enquiry |
| 🔐 Admin Panel | CRUD bikes, manage users/bookings/payments |

---

## 🛠️ Tech Stack

- **Backend:** Python Flask 3.0 (Blueprints / MVC pattern)
- **Database:** MongoDB Atlas (cloud) / local MongoDB
- **Frontend:** HTML5, Bootstrap 5, Font Awesome, Vanilla JS
- **Payment:** Razorpay (with demo mode fallback)
- **Auth:** Werkzeug password hashing + Flask sessions
- **Hosting:** Render (web) + MongoDB Atlas (database)

---

## 🚀 Quick Start (Local)

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/BikeBazaar.git
cd BikeBazaar
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables
```bash
cp .env.example .env
# Edit .env with your MongoDB URI and other settings
```

### 5. Run the app
```bash
python app.py
# Open http://localhost:5000
```

---

## 🔐 Admin Access

| Field | Value |
|---|---|
| URL | `http://localhost:5000/auth/login` |
| Username | `admin` |
| Password | `admin123` |

---

## 📁 Project Structure

```
BikeBazaar/
├── app.py               # App factory + DB seeding
├── config.py            # Dev / Production configuration
├── extensions.py        # Flask extensions (PyMongo)
├── wsgi.py              # Gunicorn entry point
├── gunicorn.conf.py     # Production server config
├── render.yaml          # Render deployment config
├── Procfile             # Heroku/Railway compatibility
├── requirements.txt
├── .env.example         # Environment variable template
├── .gitignore
│
├── routes/
│   ├── main.py          # Home, compare, about
│   ├── auth.py          # Login, register, profile
│   ├── bikes.py         # Listing, detail, search
│   ├── reviews.py       # Add / view reviews
│   ├── wishlist.py      # Wishlist toggle (AJAX)
│   ├── bookings.py      # Book bike, my bookings
│   ├── payment.py       # Razorpay payment gateway
│   ├── inquiries.py     # Contact form
│   └── admin.py         # Admin panel (full CRUD)
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── compare.html
│   ├── bikes/           # listing.html, detail.html
│   ├── auth/            # login, register, profile
│   ├── payment/         # checkout, success, failed, history
│   ├── bookings/        # book, confirmation, my_bookings
│   ├── admin/           # dashboard, bikes, users, bookings, payments
│   └── inquiries/       # contact.html
│
└── static/
    ├── css/style.css    # Main stylesheet
    ├── css/admin.css    # Admin panel styles
    └── js/main.js       # Frontend JavaScript
```

---

## 🗄️ MongoDB Collections

| Collection | Description |
|---|---|
| `bikes` | All bike listings with full specs |
| `users` | Registered users (hashed passwords) |
| `reviews` | Star ratings and text reviews |
| `bookings` | Bike booking records |
| `payments` | Payment records (Razorpay / demo) |
| `inquiries` | Contact form submissions |

---

## 💳 Payment Gateway Setup

Demo mode works out of the box (no real charge).

For live payments:
1. Sign up at [dashboard.razorpay.com](https://dashboard.razorpay.com)
2. Go to **Settings → API Keys** → Generate test keys
3. Add to your `.env`:
   ```
   RAZORPAY_KEY_ID=rzp_test_xxxxx
   RAZORPAY_KEY_SECRET=xxxxxxxxxx
   PAYMENT_ENABLED=true
   ```
4. Uncomment `razorpay==1.4.1` in `requirements.txt`
5. `pip install razorpay`

---

## 🌐 Deploy to Render (Free)

See full guide below or check [render.com/docs](https://render.com/docs).

1. Push code to GitHub
2. Create MongoDB Atlas cluster (free M0)
3. Sign up at render.com → New Web Service → Connect GitHub
4. Add environment variables in Render dashboard
5. Deploy!

---

## 📄 License

MIT License — free to use for personal and commercial projects.

---

## 🙏 Contributing

Pull requests welcome! Please open an issue first to discuss changes.

---

Made with ❤️ using Flask & MongoDB
