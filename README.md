# Ôn Tư tưởng Hồ Chí Minh

803 câu hỏi chia theo 6 chương, có flashcard để ôn trên điện thoại.

Trang ôn tập: https://nhanggwp.github.io/TTHCM/

- Chọn **Flashcard** ngay tại từng chương hoặc chọn nhiều chương rồi bắt đầu.
- Chạm thẻ hoặc bấm **Lật đáp án**, sau đó chọn **Đã nhớ** / **Chưa nhớ**.
- Bỏ chọn **Lật thẻ** để chọn thẳng A–D và thấy ngay đúng/sai; câu đúng tự tính là đã nhớ, câu sai là chưa nhớ.
- **Ôn tiếp** khôi phục lượt đang học sau khi đóng trang. Tiến độ lưu trên trình duyệt của thiết bị đang dùng.
- Cuối lượt, ôn lại riêng các thẻ chưa nhớ hoặc đã bỏ qua.
- Chọn **Trắc nghiệm** tại một chương để làm toàn bộ câu của chương đó, không giới hạn thời gian. Chọn đáp án A–D, chuyển câu hoặc dùng danh sách số câu, rồi **Nộp bài** để xem điểm, đáp án và giải thích. Có thể làm lại riêng câu sai hoặc bỏ trống.
- Giữ chế độ luyện trắc nghiệm, thi thử, xem đáp án và mở 6 slide PDF.
- Có thể thêm trang vào màn hình chính. Sau lần mở online đầu tiên, flashcard và câu hỏi dùng được khi mất mạng; slide PDF cần mạng.

## Chạy tại máy

Mở `on-thi-tthcm.html` trực tiếp để ôn. Để kiểm tra bản web và tính năng offline:

```sh
python3 build_site.py
python3 -m http.server 8000 --directory _site
```

Mở http://localhost:8000.

Ngân hàng câu hỏi nằm trong `cau-hoi.txt`; chỉnh giao diện trong `build.py`, rồi chạy `python3 build_site.py`.

## GitHub Pages

Trong **Settings → Pages → Build and deployment → Source**, chọn **GitHub Actions** một lần. Workflow `.github/workflows/pages.yml` tự build và deploy khi push lên `main`; cũng có thể chạy từ tab **Actions → Run workflow**.

Build chỉ đưa HTML, biểu tượng và 6 slide PDF vào site. Các file nguồn, bản PowerPoint và giáo trình không được đưa vào bản deploy.
