from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import json
import os
import google.generativeai as genai

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diet_bot.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Configure Gemini API
# You can set your API key as environment variable or replace 'YOUR_API_KEY_HERE'
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', 'AIzaSyCOAVfsg35pROfMi7oi69-Mb7mXLfaZso0')
if GEMINI_API_KEY and GEMINI_API_KEY != 'YOUR_API_KEY_HERE':
    genai.configure(api_key=GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-pro')
else:
    gemini_model = None

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    profile = db.relationship('Profile', backref='user', uselist=False, cascade='all, delete-orphan')

class Profile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100))
    age = db.Column(db.Integer)
    gender = db.Column(db.String(20))
    height = db.Column(db.Float)  # in cm
    weight = db.Column(db.Float)  # in kg
    bmi = db.Column(db.Float)
    weight_goal = db.Column(db.String(20))  # 'reduce' or 'gain'
    diet_preference = db.Column(db.String(50))  # vegetarian, non-vegetarian, vegan
    active_days = db.Column(db.Integer)
    health_issues = db.Column(db.String(500))
    allergies = db.Column(db.String(500))
    diet_plan = db.Column(db.Text)  # JSON string of 7-day diet plan
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

# Routes
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return render_template('landing.html')

@app.route('/home')
def home():
    return render_template('landing.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if password != confirm_password:
            return render_template('register.html', error='Passwords do not match')
        
        if User.query.filter_by(username=username).first():
            return render_template('register.html', error='Username already exists')
        
        if User.query.filter_by(email=email).first():
            return render_template('register.html', error='Email already exists')
        
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        
        db.session.add(new_user)
        db.session.commit()
        
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect(url_for('dashboard'))
        
        return render_template('login.html', error='Invalid username or password')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    profile = Profile.query.filter_by(user_id=session['user_id']).first()
    
    return render_template('dashboard.html', user=user, profile=profile)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    user_profile = Profile.query.filter_by(user_id=session['user_id']).first()
    
    if request.method == 'POST':
        name = request.form.get('name')
        age = int(request.form.get('age'))
        gender = request.form.get('gender')
        height = float(request.form.get('height'))
        weight = float(request.form.get('weight'))
        weight_goal = request.form.get('weight_goal')
        diet_preference = request.form.get('diet_preference')
        active_days = int(request.form.get('active_days'))
        health_issues = ','.join(request.form.getlist('health_issues'))
        allergies = ','.join(request.form.getlist('allergies'))
        
        # Calculate BMI
        bmi = weight / ((height / 100) ** 2)
        
        if user_profile:
            user_profile.name = name
            user_profile.age = age
            user_profile.gender = gender
            user_profile.height = height
            user_profile.weight = weight
            user_profile.bmi = round(bmi, 2)
            user_profile.weight_goal = weight_goal
            user_profile.diet_preference = diet_preference
            user_profile.active_days = active_days
            user_profile.health_issues = health_issues
            user_profile.allergies = allergies
            user_profile.updated_at = datetime.utcnow()
        else:
            user_profile = Profile(
                user_id=session['user_id'],
                name=name,
                age=age,
                gender=gender,
                height=height,
                weight=weight,
                bmi=round(bmi, 2),
                weight_goal=weight_goal,
                diet_preference=diet_preference,
                active_days=active_days,
                health_issues=health_issues,
                allergies=allergies
            )
            db.session.add(user_profile)
        
        db.session.commit()
        return redirect(url_for('dashboard'))
    
    return render_template('profile.html', user=user, profile=user_profile)

@app.route('/calculate_bmi', methods=['POST'])
def calculate_bmi():
    data = request.get_json()
    height = float(data.get('height'))
    weight = float(data.get('weight'))
    
    bmi = weight / ((height / 100) ** 2)
    
    if bmi < 18.5:
        category = 'Underweight'
        suggestion = 'gain'
    elif bmi < 25:
        category = 'Normal'
        suggestion = 'maintain'
    elif bmi < 30:
        category = 'Overweight'
        suggestion = 'reduce'
    else:
        category = 'Obese'
        suggestion = 'reduce'
    
    return jsonify({
        'bmi': round(bmi, 2),
        'category': category,
        'suggestion': suggestion
    })

@app.route('/chatbot', methods=['POST'])
def chatbot():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    message = data.get('message', '').lower()
    step = data.get('step', 0)
    
    # Simple chatbot logic
    responses = {
        0: "Hello! I'm your diet assistant. Let's get started with your profile. What's your name?",
        1: "Nice to meet you! How old are you?",
        2: "What's your gender? (Male/Female/Other)",
        3: "What's your height in centimeters?",
        4: "What's your weight in kilograms?",
        5: "Based on your BMI, would you like to reduce or gain weight?",
        6: "What's your diet preference? (Vegetarian/Non-Vegetarian/Vegan)",
        7: "How many days a week are you active?",
        8: "Do you have any health issues? (Diabetes/Hypertension/None)",
        9: "Do you have any allergies? (Nuts/Dairy/Gluten/None)",
        10: "Great! Your profile is complete. I'll generate a personalized diet plan for you!"
    }
    
    return jsonify({
        'response': responses.get(step, "Thank you for sharing!"),
        'next_step': step + 1
    })

@app.route('/dietplan')
def dietplan():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    user_profile = Profile.query.filter_by(user_id=session['user_id']).first()
    
    if not user_profile:
        return redirect(url_for('profile'))
    
    # Generate diet plan if not exists
    if not user_profile.diet_plan:
        diet_plan = generate_diet_plan(user_profile)
        user_profile.diet_plan = json.dumps(diet_plan)
        db.session.commit()
    else:
        diet_plan = json.loads(user_profile.diet_plan)
    
    return render_template('dietplan.html', user=user, profile=user_profile, diet_plan=diet_plan)

@app.route('/update_dietplan', methods=['POST'])
def update_dietplan():
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401
    
    data = request.get_json()
    user_profile = Profile.query.filter_by(user_id=session['user_id']).first()
    
    if user_profile:
        user_profile.diet_plan = json.dumps(data.get('diet_plan'))
        db.session.commit()
        return jsonify({'success': True})
    
    return jsonify({'error': 'Profile not found'}), 404

@app.route('/gemini_chat', methods=['POST'])
def gemini_chat():
    """Handle AI chatbot requests with fallback to rule-based system"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').lower().strip()
        
        if not user_message:
            return jsonify({'error': 'No message provided'}), 400
        
        # Get user profile if logged in
        user_profile = None
        if 'user_id' in session:
            user_profile = Profile.query.filter_by(user_id=session['user_id']).first()
        
        # Try Gemini first, then fallback to rule-based
        if gemini_model:
            try:
                user_context = ""
                if user_profile:
                    user_context = f"""
User Profile Context:
- Name: {user_profile.name}
- Age: {user_profile.age}
- Gender: {user_profile.gender}
- BMI: {user_profile.bmi}
- Weight Goal: {user_profile.weight_goal}
- Diet Preference: {user_profile.diet_preference}
- Active Days: {user_profile.active_days}/week
- Health Issues: {user_profile.health_issues}
- Allergies: {user_profile.allergies}
"""
                
                system_prompt = f"""You are DietBot AI, a helpful and knowledgeable nutrition and diet assistant. 
Your role is to provide personalized diet advice, answer nutrition questions, suggest healthy meals, 
and help users achieve their health goals.

{user_context}

Guidelines:
- Be friendly, supportive, and encouraging
- Provide practical, actionable advice
- Consider the user's profile when giving recommendations
- If asked about medical conditions, remind users to consult healthcare professionals
- Keep responses concise and easy to understand
- Focus on sustainable, healthy habits
"""
                
                chat = gemini_model.start_chat(history=[])
                full_message = f"{system_prompt}\n\nUser Question: {user_message}"
                response = chat.send_message(full_message)
                
                return jsonify({'response': response.text})
            except Exception as e:
                print(f"Gemini Error: {e}")
                # Fall through to rule-based system
        
        # Rule-based chatbot (fallback)
        response_text = get_rule_based_response(user_message, user_profile)
        return jsonify({'response': response_text})
        
    except Exception as e:
        print(f"Chat Error: {e}")
        return jsonify({
            'response': "I'm here to help with diet and nutrition questions! Please try asking about meals, calories, nutrition, or healthy eating tips."
        }), 500

def get_rule_based_response(message, profile=None):
    """Rule-based chatbot for diet and nutrition advice"""
    
    # Personalized greeting
    if any(word in message for word in ['hi', 'hello', 'hey', 'greetings']):
        name = profile.name if profile else "there"
        return f"Hello {name}! 👋 I'm your DietBot assistant. I can help you with:\n\n• Meal suggestions and recipes\n• Calorie information\n• Nutrition advice\n• Diet plans\n• Healthy eating tips\n\nWhat would you like to know?"
    
    # Breakfast suggestions
    if any(word in message for word in ['breakfast', 'morning meal']):
        if profile:
            pref = profile.diet_preference if profile.diet_preference else 'vegetarian'
            if 'vegetarian' in pref or 'vegan' in pref:
                return "🌅 **Healthy Breakfast Ideas (Vegetarian):**\n\n1. **Oatmeal Bowl** - Rolled oats with almond milk, topped with berries, banana, and chia seeds (300-350 cal)\n\n2. **Avocado Toast** - Whole grain bread with mashed avocado, cherry tomatoes, and a sprinkle of seeds (250-300 cal)\n\n3. **Smoothie Bowl** - Blend spinach, banana, mango with Greek yogurt, top with granola (280-320 cal)\n\n4. **Vegetable Poha** - Flattened rice with vegetables, peanuts, and spices (200-250 cal)\n\n5. **Paneer Sandwich** - Whole wheat bread with grilled paneer and veggies (280-320 cal)\n\nAll options are nutritious and filling! Which sounds good to you?"
            else:
                return "🌅 **Healthy Breakfast Ideas (Non-Vegetarian):**\n\n1. **Egg White Omelette** - 3 egg whites with spinach, mushrooms, and tomatoes (180-220 cal)\n\n2. **Greek Yogurt Parfait** - Greek yogurt with berries, granola, and honey (250-300 cal)\n\n3. **Grilled Chicken Wrap** - Whole wheat tortilla with grilled chicken and veggies (300-350 cal)\n\n4. **Scrambled Eggs & Toast** - 2 eggs with whole grain toast and avocado (280-320 cal)\n\n5. **Protein Smoothie** - Whey protein, banana, oats, almond milk (300-350 cal)\n\nHigh in protein to keep you energized! Try any of these?"
        else:
            return "🌅 **Quick Healthy Breakfast Ideas:**\n\n• Oatmeal with fruits and nuts\n• Whole grain toast with eggs\n• Greek yogurt with berries\n• Smoothie bowl with protein\n• Avocado toast with seeds\n\nWould you like specific recipes or calorie information?"
    
    # Lunch suggestions
    if any(word in message for word in ['lunch', 'afternoon meal', 'midday']):
        if profile and profile.weight_goal == 'reduce':
            return "🍽️ **Weight Loss Lunch Ideas (400-450 cal):**\n\n1. **Grilled Chicken Salad** - Mixed greens, grilled chicken breast, cherry tomatoes, cucumber, olive oil dressing\n\n2. **Quinoa Buddha Bowl** - Quinoa, roasted vegetables, chickpeas, tahini dressing\n\n3. **Vegetable Soup** - Lentil or mixed vegetable soup with whole grain bread\n\n4. **Brown Rice & Dal** - Small portion brown rice with protein-rich lentils and side salad\n\n5. **Zucchini Noodles** - Spiralized zucchini with tomato sauce and lean protein\n\nThese meals are filling but calorie-controlled for your weight loss goal!"
        else:
            return "🍽️ **Nutritious Lunch Ideas:**\n\n• Grilled protein with vegetables\n• Whole grain pasta with lean meat\n• Buddha bowl with quinoa\n• Dal with brown rice\n• Vegetable curry with roti\n• Fresh salad with protein\n\nWould you like a specific recipe or meal plan?"
    
    # Dinner suggestions
    if any(word in message for word in ['dinner', 'evening meal', 'supper']):
        return "🌙 **Healthy Dinner Options:**\n\n1. **Light & Lean:**\n   • Grilled fish with steamed vegetables (300-350 cal)\n   • Vegetable stir-fry with tofu (280-320 cal)\n\n2. **Balanced:**\n   • Chicken breast with quinoa and broccoli (400-450 cal)\n   • Paneer curry with chapati (380-420 cal)\n\n3. **Comfort Food:**\n   • Vegetable soup with whole grain bread (250-300 cal)\n   • Dal khichdi with yogurt (320-360 cal)\n\n**Tip:** Eat dinner 2-3 hours before bedtime for better digestion!"
    
    # Snack suggestions
    if any(word in message for word in ['snack', 'hungry', 'munchies']):
        return "🍎 **Healthy Snack Ideas (100-150 cal):**\n\n• Fresh fruits (apple, banana, orange)\n• Mixed nuts (small handful)\n• Greek yogurt with berries\n• Carrot sticks with hummus\n• Roasted chickpeas\n• Boiled eggs\n• Dark chocolate (2 squares)\n• Protein bar\n\nChoose snacks with protein and fiber to stay full longer!"
    
    # Calorie information
    if any(word in message for word in ['calorie', 'calories', 'how many']):
        if profile:
            # Calculate BMR
            if profile.gender == 'male':
                bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age + 5
            else:
                bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age - 161
            
            activity_multiplier = 1.2 + (profile.active_days * 0.05)
            daily_calories = int(bmr * activity_multiplier)
            
            if profile.weight_goal == 'reduce':
                target_calories = daily_calories - 500
                return f"📊 **Your Personalized Calorie Plan:**\n\nBased on your profile:\n• Maintenance: {daily_calories} calories/day\n• Weight Loss Goal: {target_calories} calories/day\n\n**Daily Breakdown:**\n• Breakfast: {int(target_calories * 0.3)} cal\n• Lunch: {int(target_calories * 0.35)} cal\n• Dinner: {int(target_calories * 0.25)} cal\n• Snacks: {int(target_calories * 0.1)} cal\n\nCreate a calorie deficit of 500 cal/day to lose about 0.5 kg per week safely!"
            elif profile.weight_goal == 'gain':
                target_calories = daily_calories + 500
                return f"📊 **Your Personalized Calorie Plan:**\n\nBased on your profile:\n• Maintenance: {daily_calories} calories/day\n• Weight Gain Goal: {target_calories} calories/day\n\n**Daily Breakdown:**\n• Breakfast: {int(target_calories * 0.25)} cal\n• Lunch: {int(target_calories * 0.35)} cal\n• Dinner: {int(target_calories * 0.30)} cal\n• Snacks: {int(target_calories * 0.1)} cal\n\nEat in a calorie surplus with protein-rich foods to build healthy muscle mass!"
            else:
                return f"📊 **Your Daily Calorie Needs:**\n\nBased on your profile: **{daily_calories} calories/day**\n\nThis maintains your current weight with {profile.active_days} days of activity per week.\n\nWould you like tips on tracking calories or meal planning?"
        else:
            return "📊 **General Calorie Guidelines:**\n\n• Adult Women: 1,800-2,400 cal/day\n• Adult Men: 2,200-3,000 cal/day\n\n**Varies based on:**\n• Age and gender\n• Height and weight\n• Activity level\n• Weight goals\n\nComplete your profile for personalized recommendations!"
    
    # Weight loss advice
    if any(word in message for word in ['lose weight', 'weight loss', 'reduce weight', 'slim']):
        return "🎯 **Effective Weight Loss Tips:**\n\n**1. Calorie Deficit**\n• Eat 300-500 calories less than maintenance\n• Track your food intake\n\n**2. Balanced Diet**\n• High protein (keeps you full)\n• Lots of vegetables (low calorie, nutritious)\n• Whole grains (sustained energy)\n• Healthy fats in moderation\n\n**3. Exercise**\n• Cardio: 150 min/week\n• Strength training: 2-3 days/week\n\n**4. Lifestyle**\n• Sleep 7-8 hours\n• Stay hydrated (8+ glasses water)\n• Reduce stress\n• Avoid sugary drinks\n\n**Realistic Goal:** 0.5-1 kg per week is healthy and sustainable!\n\nWould you like a specific meal plan?"
    
    # Weight gain advice
    if any(word in message for word in ['gain weight', 'build muscle', 'bulk']):
        return "💪 **Healthy Weight Gain Tips:**\n\n**1. Calorie Surplus**\n• Eat 300-500 calories more than maintenance\n• Choose nutrient-dense foods\n\n**2. High Protein Foods**\n• Chicken, fish, eggs\n• Lentils, beans, tofu\n• Greek yogurt, cottage cheese\n• Nuts and nut butters\n\n**3. Eat Frequently**\n• 5-6 smaller meals daily\n• Include healthy snacks\n\n**4. Strength Training**\n• Lift weights 3-4 times/week\n• Focus on compound exercises\n• Progressive overload\n\n**5. Calorie-Dense Foods**\n• Avocados, nuts, olive oil\n• Whole milk, cheese\n• Dried fruits, granola\n\n**Goal:** 0.25-0.5 kg per week is ideal for lean muscle gain!"
    
    # Protein information
    if 'protein' in message:
        return "🥩 **Protein-Rich Foods:**\n\n**Animal Sources (per 100g):**\n• Chicken breast: 31g\n• Tuna: 30g\n• Eggs: 13g (per egg: 6g)\n• Greek yogurt: 10g\n\n**Plant Sources (per 100g):**\n• Lentils: 9g\n• Chickpeas: 8g\n• Tofu: 8g\n• Quinoa: 4g\n• Almonds: 21g\n\n**Daily Needs:**\n• Sedentary: 0.8g per kg body weight\n• Active: 1.2-1.6g per kg\n• Building muscle: 1.6-2.2g per kg\n\nSpread protein throughout the day for best absorption!"
    
    # Water intake
    if any(word in message for word in ['water', 'hydration', 'drink']):
        return "💧 **Hydration Guide:**\n\n**Daily Water Intake:**\n• General: 8-10 glasses (2-2.5 liters)\n• Active individuals: 10-12 glasses\n• Hot weather: Increase by 2-4 glasses\n\n**Benefits:**\n• Boosts metabolism\n• Reduces hunger\n• Improves digestion\n• Better skin health\n• Enhanced exercise performance\n\n**Tips:**\n• Drink a glass upon waking\n• Have water before meals\n• Carry a reusable bottle\n• Set reminders\n• Eat water-rich foods (cucumbers, watermelon)\n\n**Signs of dehydration:** Dark urine, fatigue, headaches"
    
    # Healthy eating general
    if any(word in message for word in ['healthy eating', 'nutrition', 'balanced diet']):
        return "🥗 **Healthy Eating Principles:**\n\n**The Plate Method:**\n• 50% Vegetables & Fruits\n• 25% Lean Protein\n• 25% Whole Grains\n\n**Key Nutrients:**\n• Protein: Building blocks\n• Carbs: Energy source\n• Fats: Hormone production\n• Vitamins & Minerals: Body functions\n• Fiber: Digestive health\n\n**Guidelines:**\n✓ Eat whole foods\n✓ Minimize processed foods\n✓ Control portion sizes\n✓ Include variety\n✓ Stay hydrated\n✓ Limit sugar and salt\n✓ Choose healthy fats\n\n**Remember:** Consistency > Perfection!"
    
    # Exercise advice
    if any(word in message for word in ['exercise', 'workout', 'fitness', 'gym']):
        return "🏃 **Exercise & Diet Integration:**\n\n**For Weight Loss:**\n• Cardio: Running, cycling, swimming\n• Duration: 30-45 min, 4-5x/week\n• Intensity: Moderate to high\n\n**For Muscle Gain:**\n• Strength training: 4-5x/week\n• Compound exercises (squats, deadlifts)\n• Progressive overload\n\n**Pre-Workout Nutrition:**\n• 1-2 hours before: Complex carbs + protein\n• Example: Banana with peanut butter\n\n**Post-Workout:**\n• Within 30 min: Protein + simple carbs\n• Example: Protein shake with fruit\n\n**Recovery:**\n• Adequate protein intake\n• Stay hydrated\n• Get enough sleep\n\nExercise + Good Nutrition = Best Results!"
    
    # Vitamins and supplements
    if any(word in message for word in ['vitamin', 'supplement', 'minerals']):
        return "💊 **Essential Vitamins & Minerals:**\n\n**From Food First:**\n• Vitamin D: Sunlight, fatty fish, eggs\n• Vitamin C: Citrus fruits, berries\n• Calcium: Dairy, leafy greens\n• Iron: Red meat, spinach, lentils\n• Vitamin B12: Eggs, dairy, fortified foods\n\n**Common Deficiencies:**\n• Vitamin D (get sun exposure)\n• Iron (especially women)\n• B12 (especially vegetarians)\n\n**Supplement Guidance:**\n⚠️ Consult a doctor before supplements\n• Multivitamin if diet lacks variety\n• Vitamin D in winter months\n• B12 for vegans/vegetarians\n\n**Best Source:** Whole foods over supplements!"
    
    # Recipe request
    if any(word in message for word in ['recipe', 'how to make', 'cook']):
        return "👨‍🍳 **I'd love to share recipes! What type are you looking for?**\n\n• Breakfast recipes\n• Lunch ideas\n• Dinner options\n• Snack recipes\n• Smoothies\n• Salads\n• High-protein meals\n• Low-calorie dishes\n• Vegetarian/Vegan\n\nJust ask about a specific meal and I'll provide detailed recipes!"
    
    # Diet plan
    if any(word in message for word in ['diet plan', 'meal plan', '7 day', 'weekly']):
        return "📅 **Creating Your Diet Plan:**\n\nI can help you with personalized meal plans! To get started:\n\n**Option 1:** Complete your profile with:\n• Your goals (lose/gain/maintain)\n• Diet preference\n• Allergies\n• Activity level\n\nThen go to the 'Diet Plan' page for your auto-generated 7-day plan!\n\n**Option 2:** Tell me:\n• Your goal\n• Diet preference (veg/non-veg)\n• Any restrictions\n\nAnd I'll suggest a sample day's meals right here!"
    
    # Thanks
    if any(word in message for word in ['thank', 'thanks', 'appreciate']):
        return "You're very welcome! 😊 I'm here anytime you need nutrition advice, meal ideas, or healthy eating tips. Feel free to ask me anything about diet and wellness. Stay healthy! 🥗💪"
    
    # Default response
    return """I'm your DietBot assistant! I can help you with:

🍳 **Meal Ideas:** Breakfast, lunch, dinner, snacks
📊 **Nutrition Info:** Calories, protein, vitamins
🎯 **Weight Goals:** Loss, gain, or maintenance
🥗 **Healthy Eating:** Tips and guidelines
💪 **Fitness:** Exercise and diet integration
📅 **Meal Plans:** Weekly diet schedules

What would you like to know about? Try asking:
• "What should I eat for breakfast?"
• "How many calories do I need?"
• "Tips for weight loss"
• "High protein foods"
• "Healthy snack ideas"""

def generate_diet_plan(profile):
    """Generate a 7-day diet plan based on user profile"""
    
    # Base calorie calculation
    if profile.gender.lower() == 'male':
        bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age + 5
    else:
        bmr = 10 * profile.weight + 6.25 * profile.height - 5 * profile.age - 161
    
    # Activity multiplier
    activity_multiplier = 1.2 + (profile.active_days * 0.05)
    daily_calories = int(bmr * activity_multiplier)
    
    # Adjust for weight goal
    if profile.weight_goal == 'reduce':
        daily_calories -= 500
    elif profile.weight_goal == 'gain':
        daily_calories += 500
    
    # Sample diet plans based on preference
    diet_plans = {
        'vegetarian': {
            'breakfast': ['Oatmeal with fruits and nuts', 'Whole wheat toast with peanut butter', 'Vegetable poha', 'Idli with sambar', 'Paneer sandwich', 'Fruit smoothie bowl', 'Upma with vegetables'],
            'lunch': ['Brown rice with dal and vegetables', 'Vegetable pulao with raita', 'Chapati with paneer curry', 'Quinoa salad', 'Vegetable biryani', 'Chole with rice', 'Mixed vegetable curry with roti'],
            'snack': ['Fresh fruits', 'Roasted chickpeas', 'Vegetable soup', 'Sprouts salad', 'Green tea with biscuits', 'Mixed nuts', 'Fruit salad'],
            'dinner': ['Vegetable soup with bread', 'Dal khichdi', 'Grilled vegetables with quinoa', 'Palak paneer with roti', 'Vegetable stir-fry', 'Mushroom curry with rice', 'Vegetable sandwich']
        },
        'non-vegetarian': {
            'breakfast': ['Egg omelette with toast', 'Scrambled eggs with vegetables', 'Chicken sandwich', 'Egg bhurji with paratha', 'Boiled eggs with toast', 'Protein shake with banana', 'Egg wrap'],
            'lunch': ['Grilled chicken with rice', 'Fish curry with chapati', 'Chicken biryani', 'Egg curry with rice', 'Grilled fish with vegetables', 'Chicken pulao', 'Mutton curry with roti'],
            'snack': ['Boiled eggs', 'Chicken soup', 'Fruit salad', 'Roasted chicken strips', 'Protein bar', 'Mixed nuts', 'Tuna salad'],
            'dinner': ['Grilled fish with salad', 'Chicken soup with bread', 'Egg fried rice', 'Chicken stir-fry', 'Fish curry with rice', 'Grilled chicken salad', 'Chicken wrap']
        },
        'vegan': {
            'breakfast': ['Oatmeal with almond milk', 'Fruit smoothie', 'Whole wheat toast with avocado', 'Vegetable poha', 'Quinoa porridge', 'Chia seed pudding', 'Vegan pancakes'],
            'lunch': ['Brown rice with beans', 'Vegetable curry with rice', 'Quinoa salad', 'Lentil soup with bread', 'Tofu stir-fry', 'Chickpea curry', 'Vegetable biryani'],
            'snack': ['Fresh fruits', 'Roasted nuts', 'Vegetable soup', 'Hummus with carrots', 'Trail mix', 'Fruit smoothie', 'Roasted chickpeas'],
            'dinner': ['Vegetable soup', 'Tofu curry with rice', 'Grilled vegetables', 'Lentil stew', 'Vegetable stir-fry', 'Bean salad', 'Quinoa bowl']
        }
    }
    
    preference = profile.diet_preference.lower() if profile.diet_preference else 'vegetarian'
    meals = diet_plans.get(preference, diet_plans['vegetarian'])
    
    # Generate 7-day plan
    plan = {}
    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    
    for i, day in enumerate(days):
        plan[day] = {
            'breakfast': meals['breakfast'][i],
            'lunch': meals['lunch'][i],
            'snack': meals['snack'][i],
            'dinner': meals['dinner'][i],
            'calories': daily_calories
        }
    
    return plan

# Create database tables
with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)
