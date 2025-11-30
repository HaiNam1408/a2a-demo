# Math Tutor Agent (ADK + A2A)

Agent AI giúp giải phương trình toán học (phương trình bậc nhất và bậc hai) với giải thích chi tiết.

## Công Cụ (Tools)

Agent có 2 công cụ:
- `solve_linear_equation(b, c)`: Giải phương trình bậc nhất `b*x + c = 0`
- `solve_quadratic_equation(a, b, c)`: Giải phương trình bậc hai `a*x^2 + b*x + c = 0`

## Prerequisites
- Python 3.12+
- `uv` package manager
- Gemini API key

## Cài Đặt

1. **Cài đặt dependencies**:
```powershell
cd a2a_tutor\math_tutor_agent_adk
uv sync
```

2. **Tạo file `.env`** với API key:
```
GEMINI_API_KEY=your_api_key_here
```

## Cách Chạy

### 1. Test Đơn Giản (Không Dùng A2A Protocol)

**KHUYẾN NGHỊ**: Chạy trước để kiểm tra agent hoạt động đúng:

```powershell
uv run simple_test.py
```

Kết quả: Agent sẽ giải 4 bài toán mẫu và hiển thị cách sử dụng tools.

### 2. Test Với ADK Web UI (Giao Diện Tương Tác)

**KHUYẾN NGHỊ CHO NGƯỜI MỚI**: Chạy với giao diện web trực quan:

```powershell
# Từ thư mục a2a_tutor (thư mục cha)
cd ..\
.\math_tutor_agent_adk\.venv\Scripts\python.exe -m google.adk.cli web .
```

Hoặc nếu đã có `uv`:

```powershell
cd ..\
uv run --directory math_tutor_agent_adk python -m google.adk.cli web .
```

- Server sẽ khởi động tại `http://127.0.0.1:8000`
- Mở trình duyệt và truy cập URL trên
- Chọn agent "math_tutor_agent_adk" trong danh sách
- Giao diện web cho phép chat trực tiếp với agent
- Bạn có thể thấy agent gọi tools và trả về kết quả real-time

### 3. Chạy Server A2A

Khởi động server A2A protocol:

```powershell
uv run main.py
```

Server sẽ chạy tại `http://localhost:8001` và công bố AgentCard tại `/.well-known/agent.json`.

### 4. Test Qua A2A Client

Trong terminal khác (sau khi server đã chạy):

```powershell
uv run test_client.py
```

## Ví Dụ Sử Dụng

Agent có thể trả lời các câu hỏi như:
- "Solve 2x + 3 = 0" → x = -1.5
- "Solve x^2 - 5x + 6 = 0" → x1 = 3.0, x2 = 2.0
- "Find x in 3x - 9 = 0" → x = 3.0
- "Solve 2x^2 + 3x - 2 = 0" → x1 = 0.5, x2 = -2.0

## Cấu Trúc Files

- `agent.py`: Định nghĩa agent ADK và các tools
- `agent_executor.py`: Adapter A2A cho ADK agent
- `main.py`: Server A2A protocol
- `simple_test.py`: Test trực tiếp agent (không qua A2A) - dùng để verify tools
- `test_client.py`: Test qua A2A client protocol
- `pyproject.toml`: Dependencies


