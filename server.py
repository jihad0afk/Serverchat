from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.parse
import datetime
import os  # لدعم تشغيل الملفات من أي مكان

HOST = '0.0.0.0'
PORT = 8000

VALID_USERNAME = "jihad"
VALID_PASSWORD = "j_i_h_a_d"

messages = []
visit_count = 0
login_attempts = {}  # ip -> {'attempts': int, 'blocked_until': datetime}
visited_chat = set()  # حفظ أسماء المستخدمين الذين دخلوا الشات أو القواعد

# قائمة المستخدمين مع حالة VIP و Ban
users = {
    VALID_USERNAME: {"vip": False, "banned": False},  
    "hamid": {"vip": False, "banned": False}         
}

responses = {
    "السلام عليكم": "وعليكم السلام",
    "من مؤسس هذا السيرفر": "جهاد للتواصل او الاستفسار انستقرام: j_i_h_a_d__00",
    "قواعد الشات": (
        "📜 قواعد الدردشة:\n"
        "- الاحترام المتبادل بين جميع الأعضاء.\n"
        "- عدم استخدام الألفاظ النابية أو السب.\n"
        "- عدم نشر الروابط الضارة أو الإعلانات.\n"
        "- الابتعاد عن المواضيع السياسية والدينية الحساسة.\n"
        "- الالتزام بالقوانين العامة للموقع.\n"
        "- أوافق وأذهب للدردشة 💬"
    )
}

class SimpleServer(BaseHTTPRequestHandler):

    def check_ban_user(self, username):
        """فحص حالة الباند وعرض صفحة تسجيل الدخول كاملة مع رسالة الباند"""
        if username in users and users[username].get("banned", False):
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            content = self.load_file('login.html')
            content = content.replace("{{message}}", "<p style='color:red;'>⛔ هذا المستخدم محظور من الدخول!</p>")
            content = content.replace("{{visit_count}}", str(visit_count))
            self.wfile.write(content.encode('utf-8'))
            return True
        return False

    def do_GET(self):
        global visit_count
        cookie = self.headers.get('Cookie')
        logged_in = cookie and 'session_id=jihad_session' in cookie

        if self.path in ['/', '/login', '/login.html']:
            visit_count += 1
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            content = self.load_file('login.html')
            content = content.replace("{{message}}", "")
            content = content.replace("{{visit_count}}", str(visit_count))
            parsed_path = urllib.parse.urlparse(self.path)
            query_params = urllib.parse.parse_qs(parsed_path.query)
            if query_params.get('error') == ['banned']:
                content = content.replace("{{message}}", "<p style='color:red;'>⛔ هذا المستخدم محظور من الدخول!</p>")
            self.wfile.write(content.encode('utf-8'))

        elif self.path in ['/welcome', '/welcome.html']:
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('welcome.html')
                content = content.replace("{{visit_count}}", str(visit_count))
                self.wfile.write(content.encode('utf-8'))
            else:
                self.redirect('/login')

        elif self.path == '/rules':
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('rules.html')

                if VALID_USERNAME not in visited_chat:
                    visited_chat.add(VALID_USERNAME)

                if VALID_USERNAME not in users:
                    users[VALID_USERNAME] = {"vip": False, "banned": False}

                content = content.replace("{{username}}", VALID_USERNAME)
                self.wfile.write(content.encode('utf-8'))
            else:
                self.redirect('/login')

        elif self.path == '/chat':
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return

                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('chat.html')

                if VALID_USERNAME not in visited_chat:
                    messages.append(f"🤖 بوت: 🎉 مرحباً بك {VALID_USERNAME}! يسعدنا انضمامك للشات 💬")
                    visited_chat.add(VALID_USERNAME)

                if messages:
                    msgs_html = ""
                    for msg in messages:
                        if msg.startswith("👤 أنت:"):
                            if users[VALID_USERNAME].get("vip"):
                                msgs_html += f"<div class='message own vip'>{msg} <span class='vip-label'>VIP</span></div>"
                            else:
                                msgs_html += f"<div class='message own'>{msg}</div>"
                        else:
                            msgs_html += f"<div class='message other'>{msg}</div>"
                else:
                    msgs_html = "<p>لا توجد رسائل بعد.</p>"
                content = content.replace("{{messages}}", msgs_html)
                self.wfile.write(content.encode('utf-8'))
            else:
                self.redirect('/login')

        elif self.path == '/game':
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return
                self.send_response(200)
                self.send_header("Content-type", "text/html; charset=utf-8")
                self.end_headers()
                content = self.load_file('game.html')
                self.wfile.write(content.encode("utf-8"))
            else:
                self.redirect("/login")

        elif self.path == '/vip_payment':
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('vip_payment.html')
                self.wfile.write(content.encode('utf-8'))
            else:
                self.redirect('/login')

        elif self.path == '/users':
            if logged_in:
                if self.check_ban_user(VALID_USERNAME):
                    return
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('users.html')
                users_list_html = ""
                for uname, info in users.items():
                    vip_status = "vip" if info.get("vip") else ""
                    ban_status = "banned" if info.get("banned") else ""
                    users_list_html += f"""                        <td>{uname}</td>
                        <td class="{vip_status}">{'نعم' if info.get('vip') else 'لا'}</td>
                        <td class="{ban_status}">{'نعم' if info.get('banned') else 'لا'}</td>
                        <td>
<form method='post' action='/toggle_vip' style='display:inline'>
                                <input type='hidden' name='username' value='{uname}'>
                                <button type='submit'>{'إزالة الترقية' if info.get('vip') else 'ترقية VIP'}</button>
                            </form>
                            <form method='post' action='/toggle_ban' style='display:inline'>
                                <input type='hidden' name='username' value='{uname}'>
                                <button type='submit'>{'إلغاء الحظر' if info.get('banned') else 'حظر'}</button>
                            </form>
                        </td>
                    </tr>
                    """
                for uname in users:
                    if uname in visited_chat:
                        users_list_html += f"<tr><td colspan='4'>المستخدم متصل حالياً: {uname}</td></tr>"

                content = content.replace("{{users_list}}", users_list_html)
                self.wfile.write(content.encode('utf-8'))
            else:
                self.redirect('/login')

        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write("صفحة غير موجودة!".encode('utf-8'))

    def do_POST(self):
        client_ip = self.client_address[0]
        cookie = self.headers.get('Cookie')
        logged_in = cookie and 'session_id=jihad_session' in cookie

        if self.path == '/login':
            now = datetime.datetime.now()
            attempts = login_attempts.get(client_ip, {'attempts': 0, 'blocked_until': None})

            if attempts['blocked_until'] and attempts['blocked_until'] <= now:
                attempts = {'attempts': 0, 'blocked_until': None}

            if attempts['blocked_until'] and attempts['blocked_until'] > now:
                remaining_seconds = int((attempts['blocked_until'] - now).total_seconds())
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('login.html')
                countdown_html = f"""
                <p style='color:red;'>⛔ تم منعك مؤقتاً بسبب تكرار المحاولات الخاطئة.</p>
                <p style='color:red;'>🔁 حاول مرة أخرى بعد: <span id='timer'>{remaining_seconds}</span> ثانية</p>
                <script>
                    let t = {remaining_seconds};
                    let timer = setInterval(() => {{
                        t--;
                        document.getElementById('timer').innerText = t;
                        if (t <= 0) {{
                            clearInterval(timer);
                            location.reload();
                        }}
                    }}, 1000);
                </script>
                """
                content = content.replace("{{message}}", countdown_html)
                content = content.replace("{{visit_count}}", str(visit_count))
                self.wfile.write(content.encode('utf-8'))
                return

            length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            username = data.get('username', [''])[0]
            password = data.get('password', [''])[0]
            now_str = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            if username in users and users[username].get("banned", False):
                if self.check_ban_user(username):
                    return

            if username == VALID_USERNAME and password == VALID_PASSWORD:
                self.print_login_attempt(username, password, now_str, True)
                login_attempts[client_ip] = {'attempts': 0, 'blocked_until': None}
                self.send_response(302)
                self.send_header('Location', '/welcome')
                self.send_header('Set-Cookie', 'session_id=jihad_session; Path=/')
                self.end_headers()
            else:
                self.print_login_attempt(username, password, now_str, False)
                attempts['attempts'] += 1
                if attempts['attempts'] >= 3:
                    attempts['blocked_until'] = datetime.datetime.now() + datetime.timedelta(minutes=1)
                login_attempts[client_ip] = attempts
                self.send_response(200)
                self.send_header('Content-type', 'text/html; charset=utf-8')
                self.end_headers()
                content = self.load_file('login.html')
                content = content.replace("{{message}}", '<p style="color:red;">❌ اسم المستخدم أو كلمة المرور غير صحيحة</p>')
                content = content.replace("{{visit_count}}", str(visit_count))
                self.wfile.write(content.encode('utf-8'))

        elif self.path == '/send':
            if not logged_in:
                self.redirect('/login')
                return

            if self.check_ban_user(VALID_USERNAME):
                return

            length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            msg = data.get('msg', [''])[0].strip()

            if msg:
                messages.append(f"👤 أنت: {msg}")
                for key, reply in responses.items():
                    if key in msg:
                        messages.append(f"🤖 بوت: {reply.replace(chr(10), '<br>')}")
                        break

            self.send_response(302)
            self.send_header('Location', '/chat')
            self.end_headers()

        elif self.path == '/toggle_vip' and logged_in:
            length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            username = data.get('username', [''])[0]

            if username in users:
                users[username]['vip'] = not users[username].get('vip', False)

            self.redirect('/users')

        # تعديل هنا للسماح لأي مستخدم بحظر أي مستخدم آخر
        elif self.path == '/toggle_ban' and logged_in:
            length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(length)
            data = urllib.parse.parse_qs(post_data.decode('utf-8'))
            username = data.get('username', [''])[0]

            if username in users:
                users[username]['banned'] = not users[username].get('banned', False)

            self.redirect('/users')

    def redirect(self, location):
        self.send_response(302)
        self.send_header('Location', location)
        self.end_headers()

    def load_file(self, filename):
        base_path = os.path.dirname(__file__)
        file_path = os.path.join(base_path, filename)
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            return f"<h1>الملف {filename} غير موجود في {base_path}</h1>"

    def print_login_attempt(self, username, password, time_str, success):
        print("┌──── تسجيل دخول جديد ────┐")
        print(f"│ 👤 المستخدم: {username}")
        print(f"│ 🔐 كلمة السر: {password}")
        print(f"│ 📅 الوقت: {time_str}")
        print(f"│ {'✅ ناجحة' if success else '❌ فاشلة'}")
        print("└──────────────────────────┘\n")


if __name__ == "__main__":
    print(f"📡 السيرفر شغال على http://{HOST}:{PORT}")
    server_address = (HOST, PORT)
    httpd = HTTPServer(server_address, SimpleServer)
    httpd.serve_forever()