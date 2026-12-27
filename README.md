# Search Problem Framework

Search Problem Framework là một framework được thiết kế để giải quyết các bài toán tìm kiếm trong lĩnh vực trí tuệ nhân tạo. Framework này tách riêng bài toán và thuật toán, vì vậy một bài toán cài đặt đúng giao diện chung có thể được giải bằng các thuật toán phù hợp trong framework. Dự án được xây dựng bằng Python 3.12 trở lên, tập trung vào thiết kế và lập trình hướng đối tượng.

## Thành viên

| MSSV | Họ tên |
|---|---|
| 25122082 | Phạm Minh Nhật |
| 25122079 | Bùi Quang Minh |
| 25122061 | Trần Hoàng Huy Anh |

## Phạm vi đồ án

Hiện tại framework cài đặt hai bài toán mẫu là tìm đường trong mê cung và 8-puzzle. Các thuật toán BFS, DFS, UCS và A* được dùng để giải và so sánh trên hai bài toán này. A* có các heuristic Manhattan và Euclidean cho mê cung; Misplaced Tiles và Manhattan cho 8-puzzle.

Sau này sẽ mở rộng framework với bài toán TSP và tic-tac-toe, cùng các thuật toán tìm kiếm cục bộ Hill Climbing, Simulated Annealing và tìm kiếm đối kháng Minimax, Alpha-Beta. Đây là các nội dung dự kiến mở rộng, không phải tất cả đều có trong bản Mốc 1.

## Yêu cầu

- Python 3.12 trở lên
- Git

Các thư viện và công cụ cần thiết được khai báo trong `pyproject.toml`: NumPy, Matplotlib, Ruff, mypy, pytest và pytest-cov.

## Cài đặt

Mở PowerShell tại thư mục dự án và chạy:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

Nếu máy đã có Python 3.12 và lệnh `py -3.12` không dùng được, có thể thay bằng lệnh `python` tương ứng.

## Chạy demo

Sau khi cài đặt, chạy demo so sánh BFS, DFS, UCS và A* trên mê cung và 8-puzzle mẫu:

```powershell
python -m search_framework
```

Chương trình in trạng thái thành công, số nút đã mở rộng và chi phí tìm kiếm của từng thuật toán.

## Chạy kiểm tra

Chạy các lệnh sau tại thư mục gốc của dự án:

```powershell
ruff check .
mypy --strict src
pytest
```

## Cấu trúc dự án

```text
data/                         Dữ liệu mê cung và 8-puzzle mẫu
src/search_framework/         Package chính của framework
  algorithms/                 Frontier và các thuật toán tìm kiếm trên đồ thị
  core/                       Các mô hình và kết quả tìm kiếm
  orchestration/              Điều phối thuật toán và bài toán
  problems/                   Giao diện bài toán, mê cung, 8-puzzle và heuristic
tests/                        Unit test cho các thành phần của framework
pyproject.toml                Cấu hình package, dependencies, Ruff, mypy và pytest
```
