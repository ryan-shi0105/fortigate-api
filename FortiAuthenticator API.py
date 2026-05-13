import requests
import urllib3
from flask import Flask, jsonify, request, render_template_string
from requests.auth import HTTPBasicAuth

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

fac_ip = "https://10.72.249.120"
username = "admin"
API = "Sb1fKt26snxthxwHhHtHK1FH7pj1OYaX4NmsVjWi"

app = Flask(__name__)

# =============================
# 查 FAC Local User（用 username）
# =============================
def get_user_from_fac(username_query):
    url = f"{fac_ip}/api/v1/localusers/?username={username_query}"
    try:
        r = requests.get(
            url,
            auth=HTTPBasicAuth(username, API),
            headers={"Accept": "application/json"},
            verify=False,
            timeout=10
        )
        r.raise_for_status()
        data = r.json()
        print("FAC raw JSON:", data)
        objects = data.get("objects", [])
        if not objects:
            return None
        return objects[0]
    except requests.exceptions.RequestException as e:
        print("FAC API error:", e)
        return None

# =============================
# API：給 HTML 用
# =============================
@app.route("/api/localusers/", methods=["GET"])
def api_user_status():
    user = request.args.get("username")
    if not user:
        return jsonify({"error": "username is required"}), 400

    fac_user = get_user_from_fac(user)
    if not fac_user:
        return jsonify({"error": "user not found"}), 404

    active = fac_user.get("active", False)
    status = "enabled" if active else "disabled"
    fac_id = fac_user.get("id", None)

    return jsonify({
        "username": fac_user.get("username"),
        "status": status,
        "active": active,
        "ID": fac_id
    })

# =============================
# HTML 頁面
# =============================
@app.route("/")
def index():
    html = """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>FAC 帳號管理</title>
    </head>
    <body>
        <h3>FortiAuthenticator 帳號狀態查詢與啟用/停用</h3>
        <input id="username" placeholder="輸入 username">
        <button onclick="search()">查詢</button>
        <p id="result">請查詢帳號</p>

        <script>
        let currentUserId = null;

        function search() {
            const u = document.getElementById("username").value.trim();
            const r = document.getElementById("result");
            if (!u) {
                r.innerText = "請輸入 username";
                return;
            }

            fetch(`/api/localusers/?username=${u}`)
            .then(res => res.json().then(data => ({status: res.status, body: data})))
            .then(res => {
                if (res.status === 200) {
                    currentUserId = res.body.ID;
                    r.innerHTML = `
                        Username: <b>${res.body.username}</b><br>
                        狀態: <b>${res.body.active ? '啟用' : '停用'}</b><br><br>
                        <button onclick="toggleActive(true)">啟用</button>
                        <button onclick="toggleActive(false)">停用</button>
                    `;
                } else {
                    r.innerText = res.body.error || "找不到帳號";
                    currentUserId = null;
                }
            })
            .catch(() => {
                r.innerText = "API 連線錯誤";
                currentUserId = null;
            });
        }

        function toggleActive(setActive) {
            if (!currentUserId) {
                alert("請先查詢帳號");
                return;
            }

            fetch(`/api/localusers/${currentUserId}/active`, {
                method: "PATCH",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ active: setActive })
            })
            .then(res => res.json().then(data => ({status: res.status, body: data})))
            .then(res => {
                if (res.status === 200) {
                    alert("修改成功");
                    // 清空顯示，提示回到「請查詢帳號」
                    const r = document.getElementById("result");
                    r.innerText = "請查詢帳號";
                    currentUserId = null;
                } else {
                    alert("修改失敗：" + (res.body.error || ""));
                }
            })
            .catch(() => alert("API 連線失敗"));
        }
        </script>
    </body>
    </html>
    """
    return render_template_string(html)

# =============================
# PATCH：修改帳號 active 狀態
# =============================
@app.route("/api/localusers/<int:user_id>/active", methods=["PATCH"])
def api_set_user_active(user_id):
    data = request.get_json()
    if not data or "active" not in data:
        return jsonify({"error": "active field is required"}), 400

    url = f"{fac_ip}/api/v1/localusers/{user_id}/"

    try:
        r = requests.patch(
            url,
            auth=HTTPBasicAuth(username, API),
            headers={"Content-Type": "application/json"},
            json={"active": data["active"]},
            verify=False,
            timeout=10
        )
        r.raise_for_status()
        return jsonify({"message": "success"})
    except requests.exceptions.RequestException as e:
        print("FAC API PATCH error:", e)
        return jsonify({"error": "failed to update user active"}), 500

# =============================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)



