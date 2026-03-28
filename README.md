# SaddaSafar 🚌

Real-time bus tracking system for Punjab with offline SMS tracking feature.

## ✨ Features

- 📍 **Real-time GPS Tracking** - Live bus location updates every 30 seconds
- 🗺️ **Interactive Maps** - Leaflet.js powered live tracking interface
- 📱 **Offline SMS Tracking** - Automatic SMS updates every 10 seconds when driver goes offline (NEW!)
- 🚦 **Driver & Passenger Views** - Separate interfaces for drivers and passengers
- 🎨 **Modern UI** - Responsive design with gradient headers and clean layouts
- ⚡ **Auto-refresh** - Passenger view updates every 10 seconds automatically

## 🆕 SMS Tracking Feature

When a bus driver goes **offline** (stops sending GPS updates), the system automatically sends **SMS location updates** to registered phone numbers using Twilio API.

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/saddasafar.git
   cd saddasafar
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Setup**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   ```

   Edit `.env` file and add your credentials:
   ```env
   SECRET_KEY=your_django_secret_key_here
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1

   # Twilio Settings (get from https://www.twilio.com/)
   TWILIO_ACCOUNT_SID=your_twilio_account_sid
   TWILIO_AUTH_TOKEN=your_twilio_auth_token
   TWILIO_PHONE_NUMBER=your_twilio_phone_number

   SMS_TRACKING_INTERVAL=10
   ```

5. **Database Setup**
   ```bash
   python manage.py migrate
   python manage.py populate_sample_data
   ```

6. **Run the Application**
   ```bash
   # Start Django server (Terminal 1)
   python manage.py runserver

   # Start bus simulation (Terminal 2)
   python manage.py simulate_buses_v2 --interval 30

   # Start offline monitoring (Terminal 3)
   python manage.py check_offline_drivers
   ```

7. **Access the Application**
   - Main app: http://127.0.0.1:8000/
   - Route search: http://127.0.0.1:8000/search/
   - Live tracking: http://127.0.0.1:8000/live-track/1/

### Twilio SMS Setup (Optional)

1. **Get Twilio Account**
   - Sign up at https://www.twilio.com/try-twilio
   - Get a phone number with SMS capability

2. **Configure SMS Subscriber**
   ```bash
   python manage.py set_subscriber_phone --phone +919876543210
   ```

3. **Test SMS**
   ```bash
   python manage.py test_sms
   ```

📖 **See [QUICK_START_SMS.md](QUICK_START_SMS.md) for complete SMS setup guide**

## 📁 Project Structure

```
saddasafar/
├── core/                    # Main Django app
├── saddasafar/             # Django project settings
├── static/                 # Static files
├── templates/              # HTML templates
├── .env.example           # Environment variables template
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

## 🧪 Testing

See [TESTING_GUIDE.md](TESTING_GUIDE.md) for comprehensive testing instructions.

## � Deployment

### Heroku Deployment

1. **Install Heroku CLI** and login:
   ```bash
   heroku login
   ```

2. **Create Heroku app**:
   ```bash
   heroku create your-app-name
   ```

3. **Set environment variables**:
   ```bash
   heroku config:set ENVIRONMENT=production
   heroku config:set SECRET_KEY=your-secret-key-here
   heroku config:set ALLOWED_HOSTS=your-app-name.herokuapp.com
   heroku config:set TWILIO_ACCOUNT_SID=your-twilio-sid
   heroku config:set TWILIO_AUTH_TOKEN=your-twilio-token
   heroku config:set TWILIO_PHONE_NUMBER=your-twilio-number
   # Add other production variables as needed
   ```

4. **Deploy to Heroku**:
   ```bash
   git push heroku main
   ```

5. **Run database migrations**:
   ```bash
   heroku run python manage.py migrate
   heroku run python manage.py populate_sample_data
   ```

6. **Scale dynos** (if using multiple processes):
   ```bash
   heroku ps:scale web=1 worker=1 sms_monitor=1
   ```

### Local Production Deployment

1. **Set environment to production**:
   ```bash
   export ENVIRONMENT=production
   ```

2. **Update .env file** with production values

3. **Collect static files**:
   ```bash
   python manage.py collectstatic
   ```

4. **Run with gunicorn**:
   ```bash
   gunicorn saddasafar.wsgi:application --bind 0.0.0.0:8000
   ```

### Docker Deployment

A `Dockerfile` and `docker-compose.yml` can be added for containerized deployment.

## �📝 License

This project is open source. Please ensure you configure your own API keys and credentials.
