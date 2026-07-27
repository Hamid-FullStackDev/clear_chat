from flask import Flask, request, jsonify, url_for, redirect, render_template, session
import pymysql

app = Flask("__main__")
app.secret_key = "SoftwareEngineer"


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    user_info = request.get_json()

    email = user_info["email"]
    password = user_info["password"]

    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password="ClearPassword123!@#"
    )

    crs = conn.cursor()

    crs.execute("SELECT id, email FROM users")

    ids_emails = crs.fetchall()

    user_id = ""

    for i in ids_emails:
        if email in i:
            user_id = i[0]


    

    if user_id:
        crs.execute("""
                    SELECT p.password FROM users_passwords p JOIN users u
                    ON u.id = p.user_id
                    WHERE email = (%s)
                    """, (email))
        (real_password,) = crs.fetchone()

        if real_password == password:
            session["user_id"] = user_id
            RESP = {
                "access":True,
                "message":"Successfully logged in"
            }
        else:
            RESP = {
                "access":False,
                "message":"Incorrect Password"
            }
    else:
        RESP = {
            "access":False,
            "message":"Account does not exist"
        }


    return jsonify(RESP) 


@app.route("/create", methods=["POST"])
def create():
    info = request.get_json()

    email = info["email"]
    phone = info["phone"]

    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password="ClearPassword123!@#"
    )

    crs = conn.cursor()

    crs.execute("SELECT email, phone FROM users")

    email = info["phone"]

    emails = crs.fetchall()

    emailExist, phoneExist = False, False
    

    exist = False
    for i in emails:
        if email in i or phone in i:
            exist = True
            if email in i:
                emailExist = True
            if phone in i:
                phoneExist = True
    
    if exist:
        if phoneExist:
            RESP = {
                "access":False,
                "message":"Account with this phone already exsit!"
            }
        elif emailExist:
            RESP = {
                "access":False,
                "message":"Account with this email already exsit!"
            }
    else:
        nickname = info["nickname"]
        phone = info["phone"]
        email = info["email"]
        password = info["password"]
        crs.execute("""
                    INSERT INTO users(name, email, phone)
                    VALUES(%s, %s, %s)
                    """, (nickname, email, phone))
        
        conn.commit()

        crs.execute("SELECT id FROM users ORDER BY id DESC LIMIT 1")

        (user_id,) = crs.fetchone()

        crs.execute("""
                    INSERT INTO users_passwords(user_id, password)
                    VALUES(%s, %s)
                    """, (user_id, password))
        
        conn.commit()

        RESP = {
            "access":True,
            "message":"Account Successfully Created!"
        }
    

    return jsonify(RESP)


@app.route("/home")
def home():
    if not "user_id" in session:
        return redirect(url_for("login"))
    
    user_id = session["user_id"]

    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password="ClearPassword123!@#"
    )

    crs = conn.cursor()

    crs.execute("""
                SELECT email FROM users 
                WHERE id = (%s)
                """, (user_id,))
    
    
    (email,) = crs.fetchone()

    conn.commit()


    crs.execute("""
                SELECT m.id, m.src_id, u.name, u.email FROM messages m JOIN users u
                ON m.src_id = u.id
                WHERE m.dst_id = (%s)
                """, (user_id))
    
    src = crs.fetchall()

    src = sorted(src, reverse=True)

    conn.commit()

    crs.execute("""
                SELECT m.id, m.dst_id, u.name, u.email FROM messages m JOIN users u
                ON m.dst_id = u.id
                WHERE m.src_id = (%s)
                """, (user_id))
    
    dst = crs.fetchall()
    dst = sorted(dst, reverse=True)


    lookedId = []

    allList = []

    for i in src:
        j = i[1]
        if not j in lookedId:
            allList.append(list(i))
            lookedId.append(i[1])


    

    return render_template("home.html", user_email=email, allList=allList)


@app.route("/users")
def users():
    if not "user_id" in session:
        return redirect(url_for(login))
    
    user_id = session["user_id"]
    
    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password= "ClearPassword123!@#"
    )

    crs = conn.cursor()

    crs.execute("SELECT id, name, email FROM users WHERE id != (%s) ORDER BY id DESC", (user_id,))

    idNamesEmails = crs.fetchall()

    names = []

    for i in idNamesEmails:
        names.append(i[1])

    crs.execute("SELECT friend_id FROM relations WHERE main_id = (%s)", (user_id))

    result = crs.fetchall()

    friendIds = []

    for i in result:
        friendIds.append(i[0])

    print(friendIds)

    

    return render_template("users.html", idsNamesEmails=idNamesEmails, names=names, friendIds=friendIds)

@app.route("/messageUser/<usr_id>", methods=["GET", "POST"])
def messageUser(usr_id):
    if not "user_id" in session:
        redirect(url_for(login))

    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password="ClearPassword123!@#"
    )

    crs = conn.cursor()

    if request.method == "GET":
        crs.execute("SELECT id, name, email FROM users WHERE id = (%s)", (usr_id,))
        result = crs.fetchone()

        idEmailName = {}

        idEmailName["user_id"] = result[0] 
        idEmailName["user_name"] = result[1]
        idEmailName["user_email"] = result[2]  

        user_id = session["user_id"]

        crs.execute("SELECT id, message FROM messages WHERE src_id = (%s) AND dst_id = (%s) ", (usr_id, user_id))

        result = crs.fetchall()

        srcMsgs = {}

        for i in result:
            srcMsgs[i[0]] = {"src":i[1]}

        conn.commit()

        crs.execute("SELECT id, message FROM messages WHERE dst_id = (%s) AND src_id = (%s) ", (usr_id, user_id))

        result = crs.fetchall()

        dstMsgs = {}

        for i in result:
            dstMsgs[i[0]] = {"dst":i[1]}


        conn.commit()

        allMsgs = srcMsgs

        allMsgs.update(dstMsgs)

        allMsgs = dict(sorted(allMsgs.items()))

        return render_template("msgDetail.html", idEmailName=idEmailName, allMsgs=allMsgs, dst_id=usr_id)


@app.route("/sendMsg/<dst_id>", methods=["POST"])
def sendMsg(dst_id):

    user_id = session["user_id"]

    data = request.get_json()

    conn = pymysql.connect(
        host="localhost",
        user="root",
        database="amail",
        password="ClearPassword123!@#"
    )

    crs = conn.cursor()

    crs.execute("""
                INSERT INTO messages(src_id, dst_id, message)
                VALUES(%s, %s, %s)
                """, (user_id, dst_id, data))

    conn.commit()

    crs.execute("INSERT INTO relations(main_id, friend_id) VALUES (%s, %s), (%s, %s)", (user_id, dst_id, dst_id, user_id))
    
    conn.commit()

    RESP ={"status":True}

    return jsonify(RESP)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port="8080")