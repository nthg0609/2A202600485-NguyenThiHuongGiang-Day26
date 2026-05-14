# BÁO CÁO KẾT QUẢ LAB: MULTI-AGENT ORCHESTRATION

**Thành viên thực hiện:** 
* Nguyễn Thị Hương Giang - 2A202600485 *


---
graph TD
    START((START)) --> Router{intent_classifier}
    Router -->|intent = 'finance'| Finance[finance_delegate_node]
    Router -->|intent = 'law'| Law[law_processor_node]
    Finance --> END_NODE((END))
    Law --> END_NODE((END))

## 1. Tích hợp Model Context Protocol (MCP) cho Tax Agent

**Mục tiêu:** Chứng minh khả năng mở rộng của Agent trong việc tương tác với tài nguyên cục bộ (Local File System) thông qua chuẩn giao tiếp MCP.

**Kết quả thực thi:**
Hệ thống đã khởi chạy thành công MCP Client và kết nối với MCP Server (File System) qua giao thức `stdio`. Qua quá trình "discovery", Tax Agent đã nhận diện được 14 công cụ (tools) có sẵn từ môi trường cục bộ, bao gồm các công cụ quan trọng như: `read_file`, `list_directory`, `search_files`, v.v.

**Kết quả trích xuất dữ liệu:**
Tax Agent đã gọi thành công tool `read_file` để truy xuất tự động tài liệu thuế nội bộ (`thue_tncn_2026.txt`) mà không cần sử dụng kiến thức huấn luyện sẵn có của LLM. Nội dung được trích xuất nguyên bản như sau:

> *"Quy định thuế thu nhập cá nhân năm 2026: Mức giảm trừ gia cảnh cho bản thân người nộp thuế là 15 triệu đồng/tháng. Mức giảm trừ đối với mỗi người phụ thuộc là 5.5 triệu đồng/tháng. Tài liệu này thuộc quyền sở hữu của Cục Thuế."*

Điều này chứng minh Tax Agent có khả năng truy xuất Context động một cách an toàn và chính xác, đáp ứng đúng yêu cầu tích hợp MCP server của bài tập nhóm.

---

## 2. Đánh giá Hiệu năng: Xử lý Tuần tự (Sequential) vs Song song (Parallel)

**Phương pháp đo kiểm:**
Hệ thống sử dụng một tập dữ liệu gồm 4 truy vấn phức tạp (trộn lẫn các ý định về `law` và `finance`). Thử nghiệm được thực hiện trên hai chế độ:
* **Sequential:** Gửi và chờ kết quả từng truy vấn một.
* **Parallel:** Đẩy đồng thời các truy vấn thông qua `asyncio.gather` và LangGraph `ainvoke`.

**Dữ liệu thực nghiệm:**
* Thời gian chạy Sequential ($T_{seq}$): **5.53s**
* Thời gian chạy Parallel ($T_{par}$): **1.01s**
* Hệ số tăng tốc (Speedup): **5.47x**

**Phân tích chuyên sâu dựa trên Định luật Amdahl:**
Theo Định luật Amdahl, hệ số tăng tốc lý thuyết được tính bằng công thức:

$$S = \frac{1}{(1 - P) + \frac{P}{N}}$$

Trong đó, $P$ là tỷ lệ công việc có thể thực hiện song song, $(1 - P)$ là tỷ lệ công việc bắt buộc phải chạy tuần tự, và $N$ là số lượng luồng xử lý đồng thời. 

Từ kết quả trên, chúng ta rút ra các đánh giá kỹ thuật sau:

1. **Sự tối ưu về thời gian tuyệt đối:** Thời gian thực thi tuyệt đối đã giảm đột phá từ 5.53s xuống còn 1.01s. Điều này cho thấy kiến trúc hệ thống hiện tại có tỷ lệ công việc song song ($P$) rất cao. Phần lớn thời gian của hệ thống bị tiêu tốn vào các tác vụ I/O-bound (gọi LLM API qua mạng). Khi chuyển sang chạy song song, khoảng thời gian chờ đợi (blocking wait) của các network request này được xếp chồng lên nhau một cách hoàn hảo.
2. **Tỷ lệ công việc tuần tự rất nhỏ:** Phần công việc $(1 - P)$ trong hệ thống này chỉ bao gồm các tác vụ cục bộ như: khởi tạo event loop, chạy node router để phân tích intent, và đóng gói message. Do CPU xử lý các tác vụ này cực kỳ nhanh, tỷ lệ $(1 - P)$ gần tiến tới 0, giúp tối đa hóa hiệu năng khi scale.
3. **Hiện tượng Super-linear Speedup (5.47x với 4 requests):** Về mặt lý thuyết, với $N=4$ (4 câu hỏi), Speedup tối đa chỉ nên tiệm cận 4x. Tuy nhiên, kết quả thực tế đạt 5.47x. Hiện tượng này thường xảy ra trong môi trường I/O mạng do:
    * Chế độ Sequential bị cộng dồn các độ trễ khởi tạo kết nối (TCP handshake latency) cho từng request riêng lẻ.
    * Chế độ Parallel tận dụng được cơ chế connection pooling của thư viện `aiohttp` (được tích hợp ngầm trong `langchain`), giúp giảm chi phí overhead của mạng, làm cho tổng thời gian tuyệt đối ($T_{par}$) ngắn hơn đáng kể so với kỳ vọng lý thuyết.

**Kết luận:**
Việc thiết kế hệ thống Multi-Agent hỗ trợ luồng xử lý bất đồng bộ (Asynchronous execution) thông qua LangGraph không chỉ đảm bảo tính module hóa (ủy thác linh hoạt giữa Law Agent và Finance Agent) mà còn mang lại hiệu suất vượt trội cho các tác vụ I/O mạng.