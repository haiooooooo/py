# Dataset Card - student_history_synthetic.csv

## Mục đích

Bộ dữ liệu mô phỏng dùng để dạy quy trình xây dựng và đánh giá mô hình dự báo
khả năng hoàn thành học phần. Dữ liệu không đại diện cho sinh viên UTH hay bất
kỳ cơ sở đào tạo thật nào.

## Cách tạo

- 2.400 bản ghi, seed cố định `121033`.
- Tám đặc trưng mô phỏng: chuyên cần, giờ tự học, GPA trước đó, số môn
  từng trượt, bài tập trễ, giờ ngủ, số tín chỉ và thời gian di chuyển.
- Nhãn được lấy mẫu từ một hàm logistic có nhiễu. Vì vậy dữ liệu phù hợp để
  minh họa, nhưng không được dùng để khẳng định quan hệ nhân quả.

## Giới hạn sử dụng

- Chỉ dùng cho học tập, kiểm thử phần mềm và trình diễn.
- Không dùng để xếp hạng, kỷ luật, cấp học bổng hoặc đưa ra quyết định học vụ.
- Không suy rộng các chỉ số sang quần thể thật.
- Khi chuyển sang dữ liệu thật phải có chấp thuận, ẩn danh, kiểm tra sai lệch và
  đánh giá bởi cố vấn học tập.

## Tái lập

Chạy `python scripts/generate_and_train.py` từ thư mục `python/`. Tệp dữ liệu,
mô hình và chỉ số đánh giá sẽ được tạo lại từ cùng seed.
