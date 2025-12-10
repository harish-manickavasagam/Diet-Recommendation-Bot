# Gemini Chatbot Setup Guide

## 🤖 Setting Up Gemini AI Chatbot

Your Diet Recommendation Bot now includes a **floating Gemini AI chatbot** on all pages!

### 📋 Prerequisites

1. **Get a Gemini API Key**
   - Visit: https://makersuite.google.com/app/apikey
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy your API key

### 🔧 Configuration Options

#### Option 1: Environment Variable (Recommended)

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="your-api-key-here"
python app.py
```

**Windows (Command Prompt):**
```cmd
set GEMINI_API_KEY=your-api-key-here
python app.py
```

**Linux/Mac:**
```bash
export GEMINI_API_KEY="your-api-key-here"
python app.py
```

#### Option 2: Direct in Code

Edit `app.py` line 18:
```python
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'YOUR_ACTUAL_API_KEY_HERE')
```

Replace `'YOUR_API_KEY_HERE'` with your actual API key.

⚠️ **Warning:** Don't commit your API key to version control!

### ✨ Features

The Gemini chatbot includes:

1. **Floating Widget**
   - Appears on all pages (landing, login, dashboard, profile, diet plan)
   - Click the 🤖 button to open/close
   - Always accessible in bottom-right corner

2. **Smart Context Awareness**
   - Knows user's profile data when logged in
   - Provides personalized diet and nutrition advice
   - Considers BMI, goals, preferences, allergies, and health issues

3. **Professional UI**
   - Dark theme matching the site design
   - Smooth animations
   - Typing indicators
   - Message formatting (bold, italic, line breaks)
   - Responsive design

4. **Intelligent Responses**
   - Nutrition advice
   - Diet plan suggestions
   - Healthy eating tips
   - Fitness guidance
   - Recipe ideas
   - Calorie information

### 🎨 Customization

#### Change Chatbot Position

Edit `static/css/style.css` (line ~930):
```css
.chatbot-widget {
    position: fixed;
    bottom: 20px;  /* Change vertical position */
    right: 20px;   /* Change horizontal position */
}
```

#### Change Chatbot Size

Edit `static/css/style.css` (line ~965):
```css
.chatbot-window {
    width: 400px;  /* Change width */
    height: 600px; /* Change height */
}
```

#### Customize Welcome Message

Edit `templates/base.html` (line ~40):
```html
<p>Your custom welcome message here!</p>
```

### 🧪 Testing Without API Key

The chatbot will work without an API key but will show a fallback message:
```
"I'm a diet and nutrition assistant! Gemini API key is not configured. 
Please set your GEMINI_API_KEY environment variable to enable AI features."
```

### 💬 Example Conversations

**User:** "What should I eat for breakfast?"

**DietBot AI:** *Provides personalized breakfast suggestions based on user's diet preference, BMI goals, and allergies*

**User:** "How many calories should I eat daily?"

**DietBot AI:** *Calculates and explains recommended calorie intake based on user's profile*

**User:** "Give me a high-protein snack idea"

**DietBot AI:** *Suggests protein-rich snacks considering user's dietary restrictions*

### 🔒 Privacy & Security

- API calls are made server-side (not exposing your key to clients)
- User profile data is only sent when user is logged in
- Conversations are not stored in the database
- Each chat session is independent

### 📊 API Usage

- Gemini API free tier: 60 requests per minute
- Each message = 1 request
- Monitor usage at: https://makersuite.google.com

### 🐛 Troubleshooting

**Problem:** Chatbot not responding

**Solutions:**
1. Check API key is set correctly
2. Verify internet connection
3. Check browser console for errors
4. Ensure google-generativeai package is installed:
   ```bash
   pip install google-generativeai==0.3.2
   ```

**Problem:** "API key not configured" message

**Solution:** Set the GEMINI_API_KEY environment variable before running the app

**Problem:** Chatbot button not visible

**Solution:** Clear browser cache and refresh the page

### 📱 Mobile Support

The chatbot is fully responsive:
- On mobile devices, it expands to full screen
- Touch-friendly interface
- Optimized for small screens

### 🚀 Advanced Features

You can enhance the chatbot by:

1. **Adding conversation history** - Store chats in database
2. **Voice input** - Add speech-to-text
3. **Quick replies** - Pre-defined question buttons
4. **Image support** - Use Gemini Vision for image analysis
5. **Multi-language** - Detect and respond in user's language

### 📝 API Rate Limits

**Free Tier:**
- 60 requests per minute
- 1,500 requests per day

**Paid Tier:**
- Higher limits
- Better performance
- Priority support

### 🔗 Useful Links

- [Gemini API Documentation](https://ai.google.dev/docs)
- [Get API Key](https://makersuite.google.com/app/apikey)
- [Python SDK Documentation](https://github.com/google/generative-ai-python)
- [Pricing Information](https://ai.google.dev/pricing)

---

## 🎯 Quick Start

1. Get your API key from Google AI Studio
2. Set environment variable:
   ```bash
   export GEMINI_API_KEY="your-key-here"
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open browser and click the 🤖 button on any page!

---

**Enjoy your AI-powered diet assistant!** 🤖✨
