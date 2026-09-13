# SmartPlan AI

Đồ án môn Trí tuệ nhân tạo, Nhóm 8.

Ứng dụng hỗ trợ đánh giá hồ sơ tuần, tìm lộ trình học phần bằng A* và xếp lịch tự học bằng CSP. Dữ liệu gồm 2.400 hồ sơ mô phỏng và 17 học phần minh họa.

## Chạy giao diện

Giải nén toàn bộ thư mục rồi mở `web/index.html` bằng Chrome, Edge hoặc Firefox. Các tệp CSS, JavaScript và tham số mô hình nằm sẵn trong thư mục, không cần cài Node.js hay tải thư viện từ mạng. Giữ nguyên các tệp cạnh nhau.

Có thể dùng máy chủ cục bộ nếu máy đã cài Python:

```text
python run_demo.py
```

Địa chỉ: http://127.0.0.1:8000. Dừng bằng Ctrl+C.

## Tái lập thí nghiệm Python

Môi trường đã kiểm thử: Python 3.12, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, scikit-learn 1.8.0. Lần cài thư viện đầu tiên cần kết nối Internet; các lần chạy sau dùng dữ liệu và mô hình cục bộ.

Trên Windows, mở terminal tại thư mục dự án:

```text
cd python
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts/generate_and_train.py
.venv\Scripts\python scripts/export_web_data.py
.venv\Scripts\python scripts/generate_verification_cases.py
.venv\Scripts\python -m unittest discover -s tests -v
.venv\Scripts\python -m smartplan.cli --catalog data/courses.csv --target CV401 --completed PRG101 MAT101 STA101
```

Trên macOS/Linux, thay `.venv\Scripts\python` bằng `.venv/bin/python`.

`generate_and_train.py` sinh dữ liệu, huấn luyện ba mô hình, lưu `pass_model.joblib`, `browser_model.json` và `evaluation.json`. `export_web_data.py` đồng bộ dữ liệu, mô hình và số liệu vào `web/data.js`.

## Kiểm tra hai phiên bản thuật toán

Nếu có Node.js, chạy tại thư mục gốc:

```text
node web/test_core.js
```

Bộ kiểm tra so sánh đường đi, số trạng thái, lịch, số nút, xác suất Bayes và xác suất Logistic với các kết quả Python trong `results/algorithm_cases.json`. Có thể tái tạo tệp này bằng `python scripts/generate_verification_cases.py` từ thư mục `python`. Sai số cho phép của xác suất Logistic là 1e-7 vì các tham số xuất được làm tròn tới 8 chữ số thập phân.

## Thành phần mã nguồn

| Đường dẫn | Chức năng |
|---|---|
| `python/smartplan/astar.py` | A* với tập trạng thái là các môn đã hoàn thành |
| `python/smartplan/csp.py` | Quay lui, MRV, lọc miền và kiểm tra sức chứa |
| `python/smartplan/bayes.py` | Bảng CPT, suy luận và phân tích độ nhạy |
| `python/smartplan/ml.py` | Sinh dữ liệu, huấn luyện, đánh giá và xuất mô hình |
| `python/smartplan/agent.py` | Quy tắc ưu tiên hành động |
| `python/smartplan/cli.py` | Chương trình dòng lệnh |
| `python/data` | Danh mục môn học và dữ liệu mô phỏng |
| `python/artifacts` | Mô hình đã huấn luyện và kết quả đánh giá |
| `python/tests` | 14 kiểm thử Python |
| `web/core.js` | Thuật toán chạy trên trình duyệt |
| `web/app.js` | Xử lý tương tác và hiển thị kết quả |
| `web/data.js` | Danh mục, tham số mô hình và số liệu được xuất từ Python |
| `results` | Kết quả chạy và ca đối chiếu |

## Diễn giải kết quả

- Logistic Regression dự báo nhãn 1 là hoàn thành học phần; các chỉ số dùng ngưỡng 0,5.
- Mạng Bayes tính sự kiện rủi ro theo CPT giả định. Xác suất này không bằng `1 - xác suất hoàn thành` của Logistic Regression.
- A* tối thiểu hóa số môn cần bổ sung; chưa tối ưu số học kỳ.
- CSP trả lịch khả thi đầu tiên. Điểm ưu tiên buổi học dùng để sắp thứ tự thử, không bảo đảm điểm toàn cục lớn nhất.
- Dữ liệu mô phỏng không phản ánh kết quả khảo sát hay hồ sơ thật của sinh viên. Chỉ số thực nghiệm không phải bằng chứng về hiệu quả học tập thực tế.

## Tài liệu tham khảo

- Russell và Norvig, *Artificial Intelligence: A Modern Approach*, 4th edition, 2021.
- scikit-learn: https://scikit-learn.org/1.8/
- Ý tưởng tham khảo Optimal Path: https://data-flair.training/blogs/artificial-intelligence-project-ideas/
