from flask import Flask, render_template, request, redirect, url_for
import json, datetime, os, random
from dotenv import load_dotenv
import openai

# --- Load environment variables ---
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")  # no actual key in code!

app = Flask(__name__)

DATA_FILE = 'data.json'


# ---------- Utility Helpers ----------
def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f, indent=4)


# ---------- Routes ----------
@app.route('/')
def index():
    return render_template('index.html')


# ---------- 📚 StudyFlow ----------
@app.route('/studyflow', methods=['GET', 'POST'])
def studyflow():
    data = load_data()
    if request.method == 'POST':
        new_topic = {
            "subject": request.form['subject'],
            "topic": request.form['topic'],
            "difficulty": "Medium",
            "next_review": str(datetime.date.today())
        }
        data.append(new_topic)
        save_data(data)
        return redirect(url_for('studyflow'))
    data = sorted(data, key=lambda x: x['next_review'])
    return render_template('studyflow.html', data=data)


@app.route('/study/<int:idx>', methods=['GET', 'POST'])
def study(idx):
    data = load_data()
    topic = data[idx]
    if request.method == 'POST':
        diff = request.form['difficulty']
        days = {"Easy": 5, "Medium": 3, "Hard": 1}[diff]
        next_review = datetime.date.today() + datetime.timedelta(days=days)
        topic['difficulty'] = diff
        topic['next_review'] = str(next_review)
        save_data(data)
        return redirect(url_for('studyflow'))
    return render_template('study.html', topic=topic, idx=idx)


# ---------- 💼 MeetingSavior ----------
@app.route('/meeting', methods=['GET', 'POST'])
def meeting():
    summary = None
    if request.method == 'POST':
        transcript = request.form['transcript']
        prompt = f"Summarize this meeting clearly with key points and action items:\n{transcript}"

        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=250
            )
            summary = response.choices[0].message.content
        except Exception:
            summary = (
                "⚠️ AI summary unavailable (offline or quota reached).\n"
                "Fallback summary:\n• Key discussion points summarized manually."
            )
        return render_template('summary.html', summary=summary)
    return render_template('meeting.html')


# ---------- 📝 Task Tracker ----------
@app.route('/tasks', methods=['GET', 'POST'])
def tasks():
    TASK_FILE = 'tasks.json'
    tasks = json.load(open(TASK_FILE)) if os.path.exists(TASK_FILE) else []

    if request.method == 'POST':
        if 'add' in request.form:
            tasks.append({"text": request.form['task'], "done": False})
        elif 'toggle' in request.form:
            idx = int(request.form['toggle'])
            tasks[idx]['done'] = not tasks[idx]['done']
        elif 'delete' in request.form:
            idx = int(request.form['delete'])
            tasks.pop(idx)
        json.dump(tasks, open(TASK_FILE, 'w'), indent=4)
        return redirect(url_for('tasks'))

    return render_template('tasks.html', tasks=tasks)


# ---------- 🍽️ Smart Meal Planner ----------
@app.route('/mealplanner', methods=['GET', 'POST'])
def mealplanner():
    suggestion = None
    if request.method == 'POST':
        ingredients = request.form['ingredients']
        prompt = f"Suggest 3 simple meal ideas using only these ingredients: {ingredients}"

        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=100
            )
            suggestion = response.choices[0].message.content
        except Exception:
            fallback_meals = [
                "🍳 Fried rice with egg and veggies",
                "🥗 Mixed salad with olive oil dressing",
                "🍝 Simple pasta with tomato sauce",
                "🌮 Veggie tacos with beans",
                "🍞 Toasted sandwich with cheese and tomato"
            ]
            suggestion = "Here are some easy ideas:\n" + "\n".join(random.sample(fallback_meals, 3))

    return render_template('mealplanner.html', suggestion=suggestion)


# ---------- 💌 Compliment Generator ----------
@app.route('/compliment', methods=['GET', 'POST'])
def compliment():
    message = None
    if request.method == 'POST':
        prompt = "Give me one fun, positive, or encouraging compliment. Keep it short."
        try:
            response = openai.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                max_tokens=40
            )
            message = response.choices[0].message.content.strip()
        except Exception:
            fallback = [
                "🌞 You make ordinary moments shine.",
                "💪 You’re stronger than you think!",
                "😎 You’re doing amazing — seriously.",
                "🌸 You’ve got great energy!",
                "🔥 You’re unstoppable when you believe in yourself!",
                "🐾 Even your pet would say you’re awesome.",
                "🌈 You bring color wherever you go!"
            ]
            message = random.choice(fallback)
    return render_template('compliment.html', message=message)


# ---------- 📅 Weekend Idea Spinner ----------
@app.route('/weekend', methods=['GET', 'POST'])
def weekend():
    idea = None
    if request.method == 'POST':
        ideas = [
            "🏞️ Go for a peaceful walk in the park",
            "🎨 Paint something random",
            "🍿 Have a cozy movie marathon",
            "🧁 Bake cookies or cupcakes",
            "🚴‍♀️ Take your bike for a spin",
            "🎮 Play a childhood favorite game",
            "📚 Read a short story with snacks",
            "🎧 Make a playlist and dance",
            "🪴 Rearrange your room or plants",
            "🐾 Spend time with your pet",
            "🛍️ Visit a weekend market nearby",
            "📷 Go on a photo walk",
            "🍕 Try a weird food combo",
            "🧘 Try a 5-minute meditation",
            "💌 Write a funny letter to your future self"
        ]
        idea = random.choice(ideas)
    return render_template('weekend.html', idea=idea)


# ---------- 💰 Budget Buddy ----------
@app.route('/budget', methods=['GET', 'POST'])
def budget():
    file_path = 'budget.json'
    if not os.path.exists(file_path):
        json.dump({"weekly_budget": 0, "expenses": []}, open(file_path, 'w'))

    data = json.load(open(file_path))
    message = ""
    if request.method == 'POST':
        if 'set_budget' in request.form:
            data['weekly_budget'] = float(request.form['weekly_budget'])
            message = f"Weekly budget set to ${data['weekly_budget']:.2f}"
        elif 'add_expense' in request.form:
            desc, amt = request.form['desc'], float(request.form['amount'])
            data['expenses'].append({"desc": desc, "amount": amt})
            message = f"Added expense: {desc} - ${amt:.2f}"
        json.dump(data, open(file_path, 'w'))

    total = sum(e['amount'] for e in data['expenses'])
    remaining = data['weekly_budget'] - total
    return render_template('budget.html',
                           budget=data['weekly_budget'],
                           expenses=data['expenses'],
                           total_spent=total,
                           remaining=remaining,
                           message=message)


# ---------- 🧠 Gratitude Journal ----------
@app.route('/gratitude', methods=['GET', 'POST'])
def gratitude():
    file_path = 'gratitude.json'
    if not os.path.exists(file_path):
        json.dump([], open(file_path, 'w'))

    entries = json.load(open(file_path))
    message = ""
    if request.method == 'POST':
        text = request.form['entry'].strip()
        if text:
            new_entry = {
                "date": datetime.date.today().isoformat(),
                "text": text
            }
            entries.insert(0, new_entry)
            entries = entries[:7]
            json.dump(entries, open(file_path, 'w'))
            message = "🌼 Added gratitude entry!"
    return render_template('gratitude.html', entries=entries, message=message)


# ---------- 😴 Sleep & Mood Tracker ----------
@app.route('/sleep', methods=['GET', 'POST'])
def sleep():
    file_path = 'sleep.json'
    if not os.path.exists(file_path):
        json.dump([], open(file_path, 'w'))

    entries = json.load(open(file_path))
    message = ""
    if request.method == 'POST':
        hours = float(request.form['hours'])
        mood = request.form['mood']
        entries.insert(0, {
            "date": datetime.date.today().isoformat(),
            "hours": hours,
            "mood": mood
        })
        entries = entries[:7]
        json.dump(entries, open(file_path, 'w'))
        message = f"Added entry: {hours}h sleep, mood: {mood}"

    dates = [e["date"] for e in entries][::-1]
    hours_data = [e["hours"] for e in entries][::-1]
    moods = [e["mood"] for e in entries][::-1]

    return render_template('sleep.html',
                           entries=entries,
                           message=message,
                           dates=dates,
                           hours_data=hours_data,
                           moods=moods)


if __name__ == '__main__':
    app.run(debug=True)
