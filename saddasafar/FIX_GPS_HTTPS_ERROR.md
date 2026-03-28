# 🔓 Enable Geolocation on HTTP (Development Only)

## Quick Fix for "Only secure origins are allowed" Error

### **Method 1: Chrome Flags (Easiest - Recommended)**

1. On your phone, open Chrome
2. Go to: `chrome://flags/#unsafely-treat-insecure-origin-as-secure`
3. In the field, enter: `http://172.17.5.203:8000`
4. Set the dropdown to: **Enabled**
5. Click **Relaunch** button at bottom
6. Access your tracking page again - GPS should work!

---

### **Method 2: Use HTTPS with SSL Certificate**

#### Step 1: Install django-sslserver
```bash
pip install django-sslserver
```

#### Step 2: Add to INSTALLED_APPS
In `settings.py`, add:
```python
INSTALLED_APPS = [
    ...
    'sslserver',
]
```

#### Step 3: Run server with HTTPS
```bash
python manage.py runsslserver 0.0.0.0:8000
```

#### Step 4: Access via HTTPS
On phone, open: `https://172.17.5.203:8000/driver/track/141/`

**Note:** You'll see a security warning (certificate not trusted) - click **Advanced** → **Proceed anyway**

---

### **Method 3: Use ngrok (Tunneling)**

#### Step 1: Download ngrok
https://ngrok.com/download

#### Step 2: Run your Django server normally
```bash
python manage.py runserver 8000
```

#### Step 3: Start ngrok tunnel
```bash
ngrok http 8000
```

#### Step 4: Use the HTTPS URL
ngrok will give you a URL like: `https://abc123.ngrok.io`

Use this URL on your phone - it's HTTPS by default!

---

## 🎯 Recommended Solution

**For Development Testing:** Use **Method 1** (Chrome Flags)
- Fastest
- No installation needed
- Works immediately

**For Production/Demo:** Use **Method 2** (HTTPS) or **Method 3** (ngrok)
- More secure
- Works on all devices
- Professional

---

## 📱 Instructions for Phone

### After enabling Chrome flags:

1. Open Chrome on phone
2. Go to: `http://172.17.5.203:8000/driver/track/141/`
3. Click **Start Tracking**
4. Allow location permission when prompted
5. GPS should now work! ✅

---

## 🔍 Verify It's Working

After enabling, you should see in console:
```
🌍 Starting GPS tracking...
📱 Browser supports geolocation
✅ GPS watch started, watch ID: 1
📍 GPS UPDATE: {lat: 30.xxx, lng: 74.xxx, ...}
📤 Preparing to send location data...
✅ Location sent successfully
```

---

## ⚠️ If Still Not Working

1. Make sure GPS is enabled on phone (Settings → Location)
2. Check Chrome has location permission (Settings → Apps → Chrome → Permissions)
3. Try restarting Chrome completely
4. Clear browser cache
5. Check you're on the same WiFi network

---

## 🚀 Quick Start

**Easiest way right now:**

1. On phone Chrome, go to: `chrome://flags`
2. Search for: "insecure"
3. Find: "Insecure origins treated as secure"
4. Add: `http://172.17.5.203:8000`
5. Enable it
6. Restart Chrome
7. Try tracking page again!

**That's it!** 🎉
