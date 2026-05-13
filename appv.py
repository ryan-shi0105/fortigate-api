from flask import Flask, request, render_template, jsonify
import requests

app = Flask(__name__)

# FortiGate 設定
FORTIGATE_IP = "10.172.208.67:8443"
API_TOKEN = "Q87fQmc1NGs1mn1mh89jjrn5fNb0nt"

# 查詢帳號狀態函數
#def query_account_status(username):
#    url = f"https://{FORTIGATE_IP}/api/v2/cmdb/user/local/{username}"
#    headers = {
#        "Authorization": f"Bearer {API_TOKEN}",
#        "Content-Type": "application/json"
#    }
#    try:
#        response = requests.get(url, headers=headers, verify=False, timeout=10)
#        response.raise_for_status()  # 檢查 HTTP 錯誤
#        if response.status_code == 200:
#            user_data = response.json()
#            status = user_data.get("status", "unknown")
#            return "enabled" if status == "enable" else "locked"
#        else:
#            return "Account not found or error occurred"
#    except requests.exceptions.RequestException as e:
#        return f"錯誤查無此帳號"
#

# 查詢帳號狀態函數
def query_account_status(username):
    url = f"https://{FORTIGATE_IP}/api/v2/cmdb/user/local/{username}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=10)
        response.raise_for_status()  # 檢查 HTTP 錯誤
        
        # 檢查 API 的返回結果
        if response.status_code == 200:
            user_data = response.json()
            # 輸出完整的回應以便檢查
            print(user_data)
            
            # 獲取帳號狀態
            status = user_data.get("results", [{}])[0].get("status", "unknown")
            return "enabled" if status == "enable" else "locked"
        else:
            return "Account not found or error occurred"
    except requests.exceptions.Timeout:
        return "Error: Request timed out"
    except requests.exceptions.ConnectionError:
        return "Error: Connection failed"
    except requests.exceptions.HTTPError as http_err:
        return f"錯誤查無此帳號"
    except requests.exceptions.RequestException as e:
        return f"Error occurred: {e}"



# 解鎖帳號函數
#def unlock_account(username):
#    url = f"https://{FORTIGATE_IP}/api/v2/cmdb/user/local/{username}"
#    headers = {
#        "Authorization": f"Bearer {API_TOKEN}",
#        "Content-Type": "application/json"
#    }
#    data = {
#        "status": "enable"
#    }
#    try:
#        response = requests.patch(url, headers=headers, json=data, verify=False, timeout=10)
#        response.raise_for_status()  # 檢查 HTTP 錯誤
#        return response.status_code == 200
#    except requests.exceptions.RequestException as e:
#        print(f"Error: Unable to connect to FortiGate API - {e}")
#        return False


    # 解鎖帳號函數
def unlock_account(username):
    url = f"https://{FORTIGATE_IP}/api/v2/cmdb/user/local/{username}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "status": "enable"  # 將帳號狀態設置為啟用
    }
    try:
        response = requests.put(url, headers=headers, json=data, verify=False, timeout=10)  # 使用 PUT 而非 PATCH
        response.raise_for_status()  # 檢查 HTTP 錯誤
        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        print(f"Error: Unable to connect to FortiGate API - {e}")
        return False

# 停用帳號函數
def disable_account(username):
    url = f"https://{FORTIGATE_IP}/api/v2/cmdb/user/local/{username}"
    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json"
    }
    data = {
        "status": "disable"  # 將帳號狀態設置為停用
    }
    try:
        response = requests.put(url, headers=headers, json=data, verify=False, timeout=10)  # 使用 PUT 方法
        response.raise_for_status()  # 檢查 HTTP 錯誤
        return response.status_code == 200
    except requests.exceptions.RequestException as e:
        print(f"Error: Unable to connect to FortiGate API - {e}")
        return False
    
# 設置首頁路由，渲染 HTML 文件
@app.route('/')
def home():
    return render_template('account_managementv3.html')

# 查詢帳號狀態的路由
@app.route('/query_account_status', methods=['POST'])
def query_account_status_route():
    username = request.form.get('username')
    status = query_account_status(username)
    #return f"The status of account '{username}' is: {status}"
    return f"VPN帳號：【{username}】 目前狀態：{status}"

# 解鎖帳號的路由
#@app.route('/unlock_account', methods=['POST'])
#def unlock_account_route():
#    username = request.form.get('username')
#    if unlock_account(username):
#        return f"Account '{username}' has been unlocked successfully!"
#    else:
#        return f"Failed to unlock account '{username}'. Please check the username."
    
# 解鎖帳號的路由
@app.route('/unlock_account', methods=['POST'])
def unlock_account_route():
    username = request.form.get('username')
    if unlock_account(username):
        return render_template('unlock_success.html', username=username)  # 引入解鎖成功的頁面
    else:
        return f"Failed to unlock account '{username}'. Please check the username."
    
#---------------------------------------------------------------------------------------    
# 停用帳號的路由
@app.route('/disable_account', methods=['POST'])
def disable_account_route():
    username = request.form.get('username')
    if disable_account(username):
        return render_template('disable_account.html', username=username)  # 引入停用成功的頁面
    else:
        return f"Failed to disable account '{username}'. Please check the username."
#---------------------------------------------------------------------------------------
    
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
