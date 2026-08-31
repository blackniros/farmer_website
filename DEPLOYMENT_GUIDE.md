# 🚀 24/7 Cloud Deployment Guide for Kisan Connect

Everything has been pre-configured for instant deployment to free 24/7 cloud hosting platforms. Your pre-packaged file is ready at:
`C:\Users\Brian Rex\.gemini\antigravity\scratch\agri_connect\kisan_connect_deployment.zip`

---

## Method 1: Deploy on Render.com (Recommended - 3 minutes)

Render gives you a permanent 24/7 link (e.g., `https://kisan-connect.onrender.com`) that never goes down, even when your computer is off.

### Step 1: Create a GitHub Repository
1. Go to [https://github.com/new](https://github.com/new) and log in.
2. Repository name: `kisan-connect`
3. Select **Public** and click **Create repository**.
4. On the next screen, click the link: **"uploading an existing file"**.
5. Extract `kisan_connect_deployment.zip` on your computer, drag all the extracted files into GitHub, and click **Commit changes**.

### Step 2: Deploy on Render
1. Go to [https://dashboard.render.com](https://dashboard.render.com) and click **Sign Up with GitHub**.
2. Click the **New +** button (top right) and select **Web Service**.
3. Under *Connect a repository*, choose `kisan-connect`.
4. Configure these 3 fields:
   - **Name**: `kisan-connect` (or any name you like)
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
5. Select the **Free** instance type.
6. Click **Deploy Web Service** at the bottom.
7. Within 2 minutes, your website will be live at:
   `https://kisan-connect.onrender.com`

---

## Method 2: Deploy on PythonAnywhere.com (No GitHub needed - 2 minutes)

If you don't want to use GitHub:
1. Create a free account at [https://www.pythonanywhere.com](https://www.pythonanywhere.com).
2. Click the **Files** tab and upload `kisan_connect_deployment.zip`.
3. Open a **Bash console** and run:
   ```bash
   unzip kisan_connect_deployment.zip
   pip install -r requirements.txt
   ```
4. Click the **Web** tab -> **Add a new web app** -> select **Manual configuration (Python 3.10)**.
5. In the WSGI configuration file, point to `app`:
   ```python
   import sys
   path = '/home/yourusername/'
   if path not in sys.path:
       sys.path.append(path)
   from app import app as application
   ```
6. Click **Reload**. Your site is now live 24/7 at `https://yourusername.pythonanywhere.com`.

---

## ⚡ Backup Plan for Tomorrow's Presentation (Running on your Laptop)
If you don't deploy to the cloud tonight, you can simply run your site on your laptop during your presentation:
1. Double-click `start_website.bat` in `C:\Users\Brian Rex\.gemini\antigravity\scratch\agri_connect`.
2. It will open a console showing your active live public URL.
3. Keep your laptop connected to Wi-Fi and open the link on your phone, projector, or presentation slides.
