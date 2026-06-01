"""
宿舍管理系统 API 接口测试脚本
用于测试所有API接口并输出响应结果
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"

def print_response(title, response):
    print(f"\n{'='*60}")
    print(f"【{title}】")
    print(f"URL: {response.url}")
    print(f"Status: {response.status_code}")
    try:
        print(f"Response:\n{json.dumps(response.json(), ensure_ascii=False, indent=2)}")
    except:
        print(f"Response:\n{response.text}")
    print(f"{'='*60}")

def test_apis():
    token = None
    user_id = None

    # 1. 测试登录
    print("\n========== 开始 API 接口测试 ==========")
    login_data = {
        "username": "teacher",
        "password": "123456",
        "role": "teacher"
    }
    resp = requests.post(f"{BASE_URL}/api/login/", json=login_data)
    print_response("1. 用户登录 (POST /api/login/)", resp)
    if resp.status_code == 200:
        token = resp.json().get("token")
        user_id = resp.json().get("user", {}).get("id")

    if not token:
        print("登录失败，后续测试需要Token认证")
        return

    headers = {"Authorization": f"Token {token}"}

    # 2. 楼栋列表
    resp = requests.get(f"{BASE_URL}/api/buildings/", headers=headers)
    print_response("2. 楼栋列表 (GET /api/buildings/)", resp)

    # 3. 宿舍列表
    resp = requests.get(f"{BASE_URL}/api/dormitories/", headers=headers)
    print_response("3. 宿舍列表 (GET /api/dormitories/)", resp)
    dormitory_id = None
    if resp.status_code == 200 and resp.json().get("results"):
        dormitory_id = resp.json()["results"][0]["id"]

    # 4. 宿舍详情
    if dormitory_id:
        resp = requests.get(f"{BASE_URL}/api/dormitories/{dormitory_id}/", headers=headers)
        print_response(f"4. 宿舍详情 (GET /api/dormitories/{dormitory_id}/)", resp)

    # 5. 学生列表
    resp = requests.get(f"{BASE_URL}/api/students/", headers=headers)
    print_response("5. 学生列表 (GET /api/students/)", resp)
    student_id = None
    if resp.status_code == 200 and resp.json().get("results"):
        student_id = resp.json()["results"][0]["id"]

    # 6. 学生详情
    if student_id:
        resp = requests.get(f"{BASE_URL}/api/students/{student_id}/", headers=headers)
        print_response(f"6. 学生详情 (GET /api/students/{student_id}/)", resp)

    # 7. 反馈列表
    resp = requests.get(f"{BASE_URL}/api/feedbacks/", headers=headers)
    print_response("7. 反馈列表 (GET /api/feedbacks/)", resp)

    # 8. 查寝记录列表
    resp = requests.get(f"{BASE_URL}/api/inspections/", headers=headers)
    print_response("8. 查寝记录列表 (GET /api/inspections/)", resp)

    # 9. 查寝汇总
    resp = requests.get(f"{BASE_URL}/api/inspections/summary/", headers=headers)
    print_response("9. 查寝汇总 (GET /api/inspections/summary/)", resp)

    # 10. 修改密码
    pwd_data = {
        "old_password": "123456",
        "new_password": "123456",
        "new_password2": "123456"
    }
    resp = requests.post(f"{BASE_URL}/api/change-password/", json=pwd_data, headers=headers)
    print_response("10. 修改密码 (POST /api/change-password/)", resp)
    # 修改回来后重新获取token
    if resp.status_code == 200:
        token = resp.json().get("token")
        headers = {"Authorization": f"Token {token}"}

    # 11. 登出
    resp = requests.post(f"{BASE_URL}/api/logout/", headers=headers)
    print_response("11. 用户登出 (POST /api/logout/)", resp)

    # 12. 测试注册
    import time
    register_data = {
        "username": f"testuser{int(time.time())}",
        "password": "testpass123",
        "password2": "testpass123",
        "email": f"test{int(time.time())}@example.com",
        "role": "student",
        "first_name": "测试用户"
    }
    resp = requests.post(f"{BASE_URL}/api/register/", json=register_data)
    print_response("12. 用户注册 (POST /api/register/)", resp)

    print("\n========== API 接口测试完成 ==========")

if __name__ == "__main__":
    test_apis()
