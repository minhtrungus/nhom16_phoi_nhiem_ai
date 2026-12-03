# Dữ liệu kiểm thử

`bang_da_noi.csv` là fixture 12 dòng do nhóm tự thiết kế, không phải dữ liệu tải từ ba nguồn của đề
tài. Tệp mô phỏng schema của bảng sau hai phép nối để phần làm sạch, phân tích và biểu đồ có thể được
kiểm thử độc lập trước khi pipeline dữ liệu thật hoàn thành.

Các giá trị được chọn để tính tay dễ kiểm tra: một mã quốc gia, hai mã nghề, hai mốc năm, ba nhóm giới
và điểm phơi nhiễm cố định. Mã định danh mô phỏng schema thật, còn các giá trị việc làm và điểm trong
tệp là dữ liệu kiểm thử do nhóm đặt. Tệp này chỉ dùng trong pytest, không được đọc bởi pipeline sản xuất
và không được dùng làm bằng chứng hay số liệu trong báo cáo.

Khi sửa schema hoặc công thức, người sửa phải cập nhật fixture, đáp số tính tay và test trong cùng pull
request; không thay số chỉ để làm cho test đang lỗi chuyển sang xanh.
