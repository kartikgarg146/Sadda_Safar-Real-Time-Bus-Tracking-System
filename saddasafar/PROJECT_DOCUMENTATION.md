# SaddaSafar - Punjab Bus Tracking System

A real-time bus tracking system specifically designed for Punjab state, India. Track buses across major cities including Chandigarh, Amritsar, Ludhiana, Jalandhar, and more.

## 🚌 Project Overview

SaddaSafar is a Django-based web application that provides real-time bus tracking services for Punjab. The application features an interactive map interface powered by Leaflet.js, displaying the entire Punjab region with major cities and bus routes.

## ✨ Features

### Current Implementation (v1.0)
- **Interactive Map Interface**: Leaflet.js powered map centered on Punjab
- **Responsive Sidebar Navigation**: Collapsible hamburger menu with smooth animations
- **Punjab-Focused View**: Map viewport restricted to Punjab boundaries
- **Major Cities Markers**: Pre-marked major cities across Punjab
- **Light Theme UI**: Clean, modern interface with Tailwind CSS
- **Quick Action Controls**: Easy access to location, live buses, and bus stops
- **Geolocation Support**: Find your location within Punjab
- **Mobile Responsive**: Works seamlessly on all devices

### Coming Soon
- Live bus tracking
- Real-time bus schedules
- Route search functionality
- Nearby bus stops finder
- ETA predictions

## 🛠️ Tech Stack

- **Backend**: Django 4.2.7
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **CSS Framework**: Tailwind CSS
- **Map Library**: Leaflet.js 1.9.4
- **Database**: SQLite (development)
- **Python**: 3.11+

## 📁 Project Structure

```
saddasafar/
├── core/                          # Main Django app
│   ├── static/
│   │   └── core/
│   │       ├── css/
│   │       │   └── style.css      # Custom styles
│   │       └── js/
│   │           └── main.js        # Map & UI functionality
│   ├── templates/
│   │   └── core/
│   │       └── home.html          # Main page template
│   ├── views.py                   # View functions
│   └── urls.py                    # App URL routing
├── saddasafar/                    # Project settings
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── db.sqlite3                     # Database
└── manage.py                      # Django management script
```

## 🚀 Getting Started

### Prerequisites
- Python 3.11 or higher
- pip (Python package manager)

### Installation

1. **Navigate to the project directory**
   ```bash
   cd saddasafar
   ```

2. **Run migrations**
   ```bash
   python manage.py migrate
   ```

3. **Start the development server**
   ```bash
   python manage.py runserver
   ```

4. **Open your browser**
   Navigate to: `http://127.0.0.1:8000/`

## 🗺️ Punjab Cities Covered

The application currently displays markers for the following major cities:

- **Chandigarh** (Capital City)
- Amritsar
- Ludhiana
- Jalandhar
- Patiala
- Bathinda
- Mohali
- Pathankot
- Hoshiarpur
- Moga

## 📱 Features Breakdown

### Home Page
- **Map View**: Full-screen interactive map of Punjab
- **Sidebar Navigation**: 
  - Home
  - Track Bus
  - Search Routes
  - Schedules
  - Nearby Stops
  - About

### Quick Actions Panel
- **My Location**: Get your current location within Punjab
- **Live Buses**: View all active buses (coming soon)
- **Bus Stops**: Display nearby bus stops (coming soon)

### Map Controls
- Zoom in/out
- Full-screen mode
- Scale indicator
- City markers with popups
- Geolocation support

## 🎨 Design Features

### Light Theme
- Clean white backgrounds
- Blue accent colors (#3b82f6)
- Subtle shadows and borders
- Smooth transitions and animations

### Responsive Design
- Mobile-first approach
- Hamburger menu for small screens
- Touch-friendly controls
- Adaptive layout

### User Experience
- Smooth sidebar animations
- Keyboard shortcuts (ESC to close sidebar)
- Click overlay to dismiss sidebar
- Loading states and error handling
- Input sanitization for security

## 🔧 Configuration

### Time Zone
Set to Asia/Kolkata (Indian Standard Time)

### Static Files
- Development: Served automatically by Django
- Production: Collect static files using `python manage.py collectstatic`

### Map Boundaries
Punjab region bounded by:
- Southwest: 29.5°N, 73.9°E
- Northeast: 32.5°N, 76.9°E

## 📝 Development Notes

### Code Quality
- Sanitized input handling
- Proper error handling
- Console logging for debugging
- Semantic HTML
- Clean, commented code

### Security
- CSRF protection enabled
- Input sanitization
- Secure static file handling
- Debug mode for development only

## 🤝 Contributing

This project is part of SIH 2025. For contributions and queries, please contact the development team.

## 📄 License

© 2025 SaddaSafar - Punjab Bus Tracking System

## 🙏 Acknowledgments

- OpenStreetMap contributors for map data
- Leaflet.js for the mapping library
- Tailwind CSS for the utility framework
- Django community for the excellent framework

---

**Status**: ✅ Development Server Running at http://127.0.0.1:8000/

**Next Steps**: 
1. ✅ Home page with map interface - COMPLETED
2. 🔄 Implement live bus tracking functionality
3. 🔄 Add route search feature
4. 🔄 Integrate real-time schedules
5. 🔄 Deploy to production

---

Built with ❤️ for Punjab
