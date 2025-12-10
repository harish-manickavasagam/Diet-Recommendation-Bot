# Configuration Settings for Diet Recommendation Bot

## Customization Guide

### 1. Change Secret Key (Important for Production!)
In `app.py`, line 9:
```python
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
```
Change to a random, secure string:
```python
app.config['SECRET_KEY'] = 'your-super-secure-random-key-here'
```

### 2. Database Configuration
Current: SQLite (file-based database)
Location: `diet_bot.db` in project root

To use MySQL/PostgreSQL, modify in `app.py`, line 10:
```python
# For MySQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://username:password@localhost/diet_bot'

# For PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = 'postgresql://username:password@localhost/diet_bot'
```

### 3. Customize Diet Plans
Edit the `generate_diet_plan()` function in `app.py` (lines 221-275) to:
- Add more meal options
- Include nutritional information
- Add custom cuisines
- Incorporate specific dietary restrictions

### 4. Add More Health Issues/Allergies
In `templates/profile.html`:
- Find the checkbox groups (lines 156-186)
- Add more options as needed

### 5. Customize Color Scheme
Edit `static/css/style.css`:
```css
:root {
    --primary-color: #4CAF50;     /* Main green color */
    --secondary-color: #2196F3;   /* Blue accent */
    --danger-color: #f44336;      /* Red for warnings */
}
```

### 6. Change Port Number
In `app.py`, last line:
```python
app.run(debug=True, port=5000)  # Change port here
```

### 7. Production Deployment
For production, in `app.py`:
```python
# Set debug=False
app.run(debug=False, host='0.0.0.0')
```

### 8. Add Email Verification (Optional)
Install Flask-Mail:
```bash
pip install Flask-Mail
```

Then add email configuration in `app.py`.

### 9. Enhanced Chatbot
To integrate a real AI chatbot:
- Install OpenAI/Google AI libraries
- Replace the `chatbot()` function in `app.py`
- Add API keys in environment variables

### 10. Add More Features
Ideas for expansion:
- Water intake tracker
- Exercise logger
- Progress photos
- Weight tracking over time
- Recipe suggestions with images
- Shopping list generator
- Meal prep calendar

---

## Environment Variables (Recommended for Production)

Create a `.env` file:
```
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///diet_bot.db
FLASK_ENV=development
```

Install python-dotenv:
```bash
pip install python-dotenv
```

Load in `app.py`:
```python
from dotenv import load_dotenv
import os

load_dotenv()
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
```

---

## Performance Optimization

1. **Enable caching** for static files
2. **Compress CSS/JS** for production
3. **Use CDN** for common libraries
4. **Add database indexes** for frequently queried fields
5. **Implement pagination** for large datasets

---

## Security Best Practices

1. ✅ Already implemented: Password hashing
2. ✅ Already implemented: SQL injection protection
3. 🔧 Add: CSRF protection (Flask-WTF)
4. 🔧 Add: Rate limiting (Flask-Limiter)
5. 🔧 Add: HTTPS in production
6. 🔧 Add: Input validation and sanitization
7. 🔧 Add: Session timeout

---

## Backup Strategy

Regular backups of `diet_bot.db`:
```bash
# Windows
copy diet_bot.db backups\diet_bot_backup_%date%.db

# Linux/Mac
cp diet_bot.db backups/diet_bot_backup_$(date +%Y%m%d).db
```

---

Happy Customizing! 🎨
