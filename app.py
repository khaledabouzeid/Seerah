from flask import Flask, render_template, request, redirect, session
import json
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import apology, login_required
from cs50 import SQL
from dotenv import load_dotenv
import os

load_dotenv()


app=Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")
# app.secret_key="devkey"

# data
with open("journey.json") as f:
    JOURNEY = json.load(f)
db = SQL("sqlite:///data/users.db")



@app.route("/")
def start():
    p_idx = session.get("part_index", 0)
    s_idx = session.get("step_index", 0)

    # update last part, step in hole journey
    last_part_idx = len(JOURNEY) - 1
    last_step_idx = len(JOURNEY[last_part_idx]["content"]) - 1

    # does the user reach yhe end of the journey?
    is_finished = (p_idx == last_part_idx and s_idx == last_step_idx)

    return render_template("start.html", is_finished=is_finished)


# the begin the journey route
@app.route("/begin")
@login_required
def begin():
    session["step_index"]=0
    session["score"]=0
    session["part_index"]=0
    session["recorrected"] = []


    if session.get("user_id"):
        db.execute("UPDATE user_progress set step_index = 0, score = 0, part_id = 0, is_completed = 0 WHERE user_id = ?", session["user_id"])
    return redirect("/journey")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":


        # 1) recieving data
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        # 2) validation data
        if not username:
            return apology("must provide username")
        if not email:
            return apology("must provide email")
        if not password:
            return apology("must provide password")
        if not confirmation:
            return apology("must provide confirmation")

        if password != confirmation:
            return apology("password do not match")

        # 3) uniqueness check
        rows = db.execute("SELECT * FROM users WHERE username = ?", username)
        if len(rows) != 0:
            return apology("The username already taken")

        rowss = db.execute("SELECT * FROM users WHERE email = ?", email)
        if len(rowss) != 0:
            return apology("The email already exists")

        # 4) hashing the password
        hash_pw = generate_password_hash(password)

        # 4) insert the data
        db.execute("INSERT INTO users (username, email, password_hash) VALUES(?, ?, ?)",
                username, email, hash_pw)

        return redirect("/login")

    else:
        return render_template("registration.html")



# login route
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":

        # 1) recieving data
        username = request.form.get("username")
        password = request.form.get("password")

        # 2) validation
        if not username:
            return apology("must provide username")
        if not password:
            return apology("must provide password")

        # 3) db check
        rows = db.execute("SELECT * FROM users WHERE username = ?", username )


        if len(rows) != 1:
            return apology("not found!")

        user = rows[0]

        #  4) verify password hash
        if not check_password_hash(user["password_hash"], password):
            return apology("invalid name or password")




        # 5) set cookies
        session["user_id"] = user["id"]
        session["username"] = user["username"]
        progress = db.execute("SELECT part_id, step_index, score FROM user_progress WHERE user_id = ?", user["id"])
        if progress:
            session["part_index"] = progress[0]["part_id"]
            session["step_index"] = progress[0]["step_index"]
            session["score"] = progress[0]["score"]
        else:
            session["part_index"] = 0
            session["step_index"] = 0
            session["score"] = 0

            db.execute("INSERT INTO user_progress (user_id, part_id, step_index, score) VALUES (?, 0, 0, 0)", user["id"])


        return redirect("/")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return render_template("start.html")







# the journey route
@app.route("/journey", methods = ["GET","POST"])
@login_required
def journey():

    username = session.get("username")
    user_id = session.get("user_id")

    p_indx = session.get("part_index", 0)
    s_indx = session.get("step_index", 0)

    # التحقق من وجود الجزء والخطوة (مع توفير قيم افتراضية لمنع الانهيار)
    # check the part , step indx
    if p_indx >= len(JOURNEY):
        return redirect("/result")

    current_part = JOURNEY[p_indx]
    steps_list = current_part.get("content", [])

    if s_indx >= len(steps_list):
        return redirect("/navigate/next") # to the next part directly

    current_step = steps_list[s_indx]

    # getting the previous step for the html page
    previous_step=None
    previous_step_type=None
    if s_indx > 0 :
        previous_step  = steps_list[s_indx - 1]
        previous_step_type =  previous_step.get("type")
    elif p_indx > 0:
        previous_part_content = JOURNEY[p_indx - 1].get("content", [])
        if previous_part_content:
             previous_step_type  = previous_part_content[-1].get("type")

    # getting the part name for the html page
    part_name = current_part.get("metadata", {}).get("part_name", "Current part")

    # POST
    if request.method == "POST":
        # quiz
        if current_step.get("type") == "quiz":
            selected = request.form.get("answer")
            if selected == current_step.get("answer"):
                session["score"] = session.get("score", 0) + 1
                db.execute("UPDATE user_progress SET score = ? WHERE user_id = ?",
                           session["score"], user_id)
            else:
                wrong_questions = session.get("recorrected" , [])
                wrong_questions.append(
                    {
                        "question":current_step.get("question"),
                        "correct":current_step.get("answer"),
                        "explain":current_step.get("explanation"),
                        "usr_answer":selected
                    }

                )
                session["recorrected"]=wrong_questions

        # أهم خطوة: التوجه لـ route التنقل ليقوم بزيادة الـ index

        return redirect("/navigate/next")


    # عرض الصفحة (GET)
    return render_template("thejourney.html",
                            step_indx=s_indx +1,
                            part=current_part,
                            step=current_step,
                            part_title=part_name,
                            username=username,
                            steps_list=steps_list,
                            prev_type = previous_step_type ,
                            total_cont=len(steps_list),

                            )





@app.route("/navigate/<direction>", methods=["GET","POST"])
@login_required
def navigate(direction):
    user_id = session.get("user_id")

    # جلب القيم الحالية من السيشين
    p_idx = session.get("part_index", 0)
    s_idx = session.get("step_index", 0)

    current_part = JOURNEY[p_idx]
    steps_list = current_part.get("content", [])


    if direction == "next":
        # هل هناك خطوة تالية في نفس الجزء؟
        if s_idx < len(steps_list)-1:
            s_idx += 1
        # هل انتهى الجزء وهناك جزء تالٍ؟
        elif p_idx < len(JOURNEY)-1 :
            p_idx += 1
            s_idx = 0
            session["step_index"] = s_idx
        else:
            db.execute(" UPDATE user_progress SET is_completed = 1 WHERE user_id = ? ",user_id )
            return redirect("/result")

    elif direction == "back":
        if s_idx > 0:
            s_idx -= 1
        elif p_idx > 0:
            p_idx -= 1
            s_idx = len(JOURNEY[p_idx]["content"]) - 1
        else:
            return redirect("/")

    # تحديث السيشين (ليعرف الـ route الخاص بـ journey أين نحن)
    session["part_index"] = p_idx
    session["step_index"] = s_idx

    # تحديث قاعدة البيانات (لحفظ تقدم المستخدم الدائم)
    db.execute("""
        UPDATE user_progress
        SET part_id = ?, step_index = ?
        WHERE user_id = ?
    """, p_idx, s_idx, user_id)

    return redirect("/journey")






@app.route("/result", methods=["GET", "POST"])
@login_required
def result():
    p_idx = session.get('part_index', 0)
    s_idx = session.get("step_index", 0)
    current_part = JOURNEY[p_idx]
    steps_list = current_part.get("content", [])
    current_step = steps_list[s_idx]
    total_questions=0
    recorrect = session.get("recorrected",[])

    session["recorrected"] = []
    for part in JOURNEY:
        steps_list = part.get("content",[])

        for step in steps_list:
            if step.get("type") == "quiz":
                total_questions+=1


    return render_template("result.html",
                           score = session.get("score", 0),
                            total=total_questions,
                            recorrect=recorrect)


