# ✅ IDP PORTAL - READY TO USE!

## 🔐 LOGIN CREDENTIALS (All Working!)

### Teacher Login
```
Email:    teacher@mitgurukul.com
Password: teacher@123
```
**On login page:** Select "Teacher", enter username `teacher`, password `teacher@123`

### Student Login
```
Email:    aarav@gmail.com
Password: 12345
```
**On login page:** Select "Student", enter full email `aarav@gmail.com`, password `12345`

### Admin Login
```
Email:    admin@mitgurukul.com
Password: admin@123
```
**On login page:** Select "Admin", enter username `admin`, password `admin@123`

---

## 🚀 QUICK START

### Step 1: Whitelist Your IP in MongoDB Atlas (REQUIRED!)

**This is the most important step!**

1. Go to: https://cloud.mongodb.com/
2. Login to your account
3. Click **"Network Access"** (left sidebar)
4. Click **"ADD IP ADDRESS"** button
5. Click **"ALLOW ACCESS FROM ANYWHERE"**
6. Click **"Confirm"**
7. **WAIT 60-120 SECONDS** for changes to apply

### Step 2: Start the Application

```bash
cd "/Users/apple/Documents/ MIT IDP"
source .venv/bin/activate
python app.py
```

**Expected output:**
```
✓ Created default user: teacher@mitgurukul.com
✓ Created default user: aarav@gmail.com
✓ Created default user: admin@mitgurukul.com
✓ Created 3 sample subjects
 * Running on http://127.0.0.1:3000
```

### Step 3: Open Browser

Visit: **http://localhost:3000**

### Step 4: Login!

Try all three accounts listed above!

---

## 🎯 WHAT HAPPENS ON FIRST START

The app automatically creates:

✅ **3 Default Users:**
- Teacher: `teacher@mitgurukul.com`
- Student: `aarav@gmail.com` (Grade 10)
- Admin: `admin@mitgurukul.com`

✅ **3 Sample Subjects:**
- Mathematics (Grade 10)
- Science (Grade 10)
- English (Grade 10)

✅ **Each subject has assessment criteria** ready for creating assignments

---

## 📝 HOW TO LOGIN

### Teacher Login Process:
1. Select **"Teacher"** role button
2. Username field appears with `@mitgurukul.com` suffix
3. Enter: `teacher` (it becomes teacher@mitgurukul.com)
4. Password: `teacher@123`
5. Click **"Login"**
6. ✅ Redirected to Teacher Dashboard

### Student Login Process:
1. Select **"Student"** role button
2. Full email field appears
3. Enter: `aarav@gmail.com`
4. Password: `12345`
5. Click **"Login"**
6. ✅ Redirected to Student Dashboard

### Admin Login Process:
1. Select **"Admin"** role button
2. Username field appears with `@mitgurukul.com` suffix
3. Enter: `admin` (it becomes admin@mitgurukul.com)
4. Password: `admin@123`
5. Click **"Login"**
6. ✅ Redirected to Admin Dashboard

---

## 🔧 FEATURES

### Teacher Dashboard
- Select academic year, grade, and trimester
- View subjects for the selected grade
- Create assignments with specific criteria
- Track student progress

### Student Dashboard
- View assignments for your grade
- Submit reflections on assignments
- Track your achieved and goal marks
- Add remarks on your learning

### Admin Dashboard
- View statistics (total teachers, students, assignments)
- Monitor recent activity
- See recent teachers, students, and assignments
- Manage the system

---

## ⚠️ TROUBLESHOOTING

### Problem: "ServerSelectionTimeoutError"

**Solution:**
1. **Whitelist your IP in MongoDB Atlas** (Step 1 above)
2. Wait 1-2 minutes after whitelisting
3. Restart the app

### Problem: "Invalid email or password"

**Solution:**
- Make sure you selected the correct role (Teacher/Student/Admin)
- Check if you're entering the exact credentials shown above
- Teacher/Admin: Enter just the username (e.g., `teacher` not full email)
- Student: Enter full email (`aarav@gmail.com`)

### Problem: Can't access MongoDB Atlas

**Solution:**
Run the setup script to verify users:
```bash
python setup_users.py
```

This will create/verify all three users.

### Problem: Port 3000 already in use

**Solution:**
```bash
# Kill process on port 3000
lsof -ti:3000 | xargs kill -9

# Or edit app.py and change port to 3001 or 5000
```

---

## 📊 USER DETAILS

| Role | Name | Email | Password | Grade |
|------|------|-------|----------|-------|
| Teacher | Default Teacher | teacher@mitgurukul.com | teacher@123 | - |
| Student | Aarav | aarav@gmail.com | 12345 | 10 |
| Admin | Admin | admin@mitgurukul.com | admin@123 | - |

---

## 🎓 SAMPLE DATA

The system comes with 3 pre-configured subjects for Grade 10:

### Mathematics
- Criterion A: Knowing and understanding
- Criterion B: Investigating patterns

### Science
- Criterion A: Knowing and understanding
- Criterion C: Processing and evaluating

### English
- Criterion A: Analysing
- Criterion D: Using language

---

## ✅ VERIFICATION CHECKLIST

Before you start, make sure:

- [ ] MongoDB Atlas IP is whitelisted (0.0.0.0/0)
- [ ] Virtual environment is activated (`.venv`)
- [ ] All packages installed (`pip install -r requirements.txt`)
- [ ] Internet connection is working
- [ ] Port 3000 is available

---

## 🚀 YOU'RE ALL SET!

All three login credentials are configured and ready to use:

✅ **Teacher:** teacher@mitgurukul.com / teacher@123  
✅ **Student:** aarav@gmail.com / 12345  
✅ **Admin:** admin@mitgurukul.com / admin@123

Just start the app and login with any of these accounts!

```bash
python app.py
```

Then visit: **http://localhost:3000** 🎉

