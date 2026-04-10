# Báo Cáo Lab 7: Embedding & Vector Store

**Họ tên:** Bùi Quang Hải <br>
**Nhóm:** Viettel IDC RAG Team <br>
**Ngày:** 10/04/2026

---

## 1. Warm-up (5 điểm)

### Cosine Similarity (Ex 1.1)

**High cosine similarity nghĩa là gì?**
> Khi cosine similarity cao, hai vector nằm gần nhau trên mặt cầu đơn vị, cho thấy nội dung của chúng rất giống nhau về mặt ngữ nghĩa.

**Ví dụ HIGH similarity:**
- Sentence A: "Con chó màu xanh"
- Sentence B: "Blue dog"
- Tại sao tương đồng: Cả hai dù khác nhau ngôn ngữ nhưng có cùng nghĩa

**Ví dụ LOW similarity:**
- Sentence A: "Con chó màu xanh"
- Sentence B: "Bầu trời đẹp thế"
- Tại sao khác: Cả hai đều có nội dung hoàn toàn khác nhau

**Tại sao cosine similarity được ưu tiên hơn Euclidean distance cho text embeddings?**
>  Cosine similarity được ưu tiên trong NLP vì nó đo hướng (ý nghĩa) của vector, không bị ảnh hưởng bởi độ dài câu.
Trong khi đó, Euclidean distance dễ bị lệch do độ dài vector, nên không phản ánh đúng mức độ giống nhau về nội dung.
### Chunking Math (Ex 1.2)

**Document 10,000 ký tự, chunk_size=500, overlap=50. Bao nhiêu chunks?**
> Bước trượt (stride) = chunk_size − overlap = 500 − 50 = 450
Số chunks = ⌈(document_length - overlap) / (chunk_size - overlap)⌉ = ⌈(10000 - 50) / (500 - 50)⌉ = 9950 / 450 ≈ 22.11
> *Đáp án: 23 chunks*

**Nếu overlap tăng lên 100, chunk count thay đổi thế nào? Tại sao muốn overlap nhiều hơn?**
> Giả sử overlap tăng lên 100 -> overlap = 150
 Số chunks = ⌈(10000 - 150) / (500 - 150)⌉ = 9850 / 350 ≈ 28.14 ≈ 29
> Số chunks sẽ tăng lên. 
Muốn overlap nhiều hơn vì:
- Giữ được ngữ cảnh liên tục giữa các chunk
- Tránh mất thông tin ở ranh giới chunk
- Giúp retrieval (RAG) trả kết quả chính xác hơn vì nội dung quan trọng có thể xuất hiện ở nhiều chunk

---

## 2. Document Selection — Nhóm (10 điểm)

### Domain & Lý Do Chọn

**Domain:** Viettel IDC Security Services (Cloud WAF, SOC, Endpoint Security...)

**Tại sao nhóm chọn domain này?**
> Đây là một domain có tính kỹ thuật cao, dữ liệu được trình bày có cấu trúc rõ ràng trong các Datasheet. Việc xây dựng RAG cho domain này giúp ích rất nhiều trong việc hỗ trợ tư vấn dịch vụ nhanh chóng và chính xác cho khách hàng.

### Data Inventory
| # | Tên tài liệu | Nguồn | Số ký tự | Metadata đã gán |
|---|--------------|-------|----------|-----------------|
| 1 | Viettel Cloud WAF | Viettel IDC Datasheet | 4,481 | product: "Cloud WAF", category: "web_security", service_type: "WAF", provider: "Viettel IDC" |
| 2 | Viettel Cloudrity | Viettel IDC Datasheet | 2,914 | product: "Cloudrity", category: "web_security", service_type: "Anti-DDoS & WAF", provider: "Viettel IDC" |
| 3 | Viettel Threat Intelligence | Viettel IDC Datasheet | 5,727 | product: "Threat Intelligence", category: "threat_intelligence", service_type: "Threat Feed", provider: "Viettel IDC" |
| 4 | Viettel Virtual SOC | Viettel IDC Datasheet | 9,149 | product: "Virtual SOC", category: "soc_monitoring", service_type: "Managed SOC", provider: "Viettel IDC" |
| 5 | Viettel CSMP | Viettel IDC Datasheet | 3,491 | product: "CSMP", category: "consulting", service_type: "Maturity Program", provider: "Viettel IDC" |
| 6 | Viettel Endpoint Security | Viettel IDC Datasheet | 15,909 | product: "Endpoint Security", category: "endpoint_protection", service_type: "EDR/EPP", provider: "Viettel IDC" |

### Metadata Schema

| Trường metadata | Kiểu | Ví dụ giá trị | Tại sao hữu ích cho retrieval? |
|----------------|------|---------------|-------------------------------|
| `product` | String | "Cloud WAF" | Giúp lọc chính xác thông tin về một sản phẩm cụ thể khi người dùng hỏi đích danh. |
| `category` | String | "web_security" | Hỗ trợ tìm kiếm theo nhóm giải pháp (phòng thủ web, giám sát SOC, tư vấn...). |
| `service_type` | String | "Managed SOC" | Phân loại kỹ thuật của dịch vụ, giúp phân biệt các giải pháp có tính năng tương tự. |
| `heading` | String | "1. Tính năng chính" | Cung cấp ngữ cảnh về vị trí đoạn văn trong tài liệu (đang nói về tính năng hay giá trị...). |
| `source` | String | "data/Viettel Virtual SOC.md" | Dùng để trích dẫn nguồn gốc tài liệu, tăng độ tin cậy cho câu trả lời của AI. |

---

## 3. Chunking Strategy — Cá nhân chọn, nhóm so sánh (15 điểm)

### Baseline Analysis

Chạy `ChunkingStrategyComparator().compare()` trên 2-3 tài liệu:

| Tài liệu | Strategy | Chunk Count | Avg Length | Preserves Context? |
|-----------|----------|-------------|------------|-------------------|
| Viettel Cloud WAF.md | FixedSizeChunker (`fixed_size`) | 16 | 298.81 | Thấp (Cắt ngang nội dung) |
| Viettel Cloud WAF.md | SentenceChunker (`by_sentences`) | 3 | 1492.33 | Trung bình |
| Viettel Cloud WAF.md | RecursiveChunker (`recursive`) | 24 | 185.25 | Cao (Giữ cấu trúc tốt) |
| rag_system_design.md | FixedSizeChunker (`fixed_size`) | 9 | 283.44 | Thấp |
| rag_system_design.md | SentenceChunker (`by_sentences`) | 5 | 476.00 | Trung bình |
| rag_system_design.md | RecursiveChunker (`recursive`) | 16 | 147.62 | Cao (Giữ toàn bộ cấu trúc) |

### Strategy Của Tôi

**Loại:** MarkdownHeaderChunker (Custom Strategy)

**Mô tả cách hoạt động:**
> Lớp `MarkdownHeaderChunker` sử dụng biểu thức chính quy (Regex) để xác định ranh giới giữa các đề mục trong file Markdown (từ cấp độ # đến ######). Văn bản được chia nhỏ sao cho mỗi "chunk" bắt đầu bằng một tiêu đề và bao gồm toàn bộ nội dung cho đến khi gặp tiêu đề tiếp theo. Điều này giúp đảm bảo tính toàn vẹn của một chủ đề con, giúp AI không bị mất ngữ cảnh giữa các phần khác nhau của tài liệu.

**Tại sao tôi chọn strategy này cho domain nhóm?**
> Vì domain của nhóm là các tài liệu kỹ thuật (Datasheet) của Viettel IDC được định dạng bằng Markdown. Các tài liệu này được cấu trúc cực kỳ rõ ràng theo từng mục (Ví dụ: Giới thiệu, Tính năng, Bảng giá). Việc cắt theo đề mục giúp AI hiểu được chính xác mỗi đoạn văn bản đang nói về khía cạnh nào của sản phẩm thay vì bị cắt vụn ngẫu nhiên.

**Code snippet (nếu custom):**
```python
import re

class MarkdownHeaderChunker:
    def chunk(self, text: str) -> list[str]:
        if not text: return []
        lines = text.split("\n")
        chunks, current_chunk = [], []
        for line in lines:
            if re.match(r"^#{1,6}\s", line):
                if current_chunk: chunks.append("\n".join(current_chunk).strip())
                current_chunk = [line]
            else: current_chunk.append(line)
        if current_chunk: chunks.append("\n".join(current_chunk).strip())
        return [c for c in chunks if c]
```

### So Sánh: Strategy của tôi vs Baseline

| Tài liệu | Strategy | Chunk Count | Avg Length | Retrieval Quality? |
|-----------|----------|-------------|------------|--------------------|
| Viettel Cloud WAF.md | Recursive (Best Baseline) | 24 | 185.25 | Tốt nhưng đôi khi cắt ngang ý con |
| Viettel Cloud WAF.md | **Markdown Headers** | 8 | 558.25 | **Rất tốt** (Giữ trọn vẹn đề mục) |

### So Sánh Với Thành Viên Khác

| Thành viên | Strategy | Retrieval Score (/10) | Điểm mạnh | Điểm yếu |
|-----------|----------|----------------------|-----------|----------|
| Vũ Trung Lập    | Markdown Chunker                  | 10                    | Không gãy đổ Context logic của Document đặc thù.                                                                                      | Phụ thuộc vào chất lượng formatting Markdown.                                                                             |
| Dương Mạnh Kiên | RecursiveChunker (chunk_size=500) | 8                     | 133 chunks trên 6 tài liệu, 22% chunk có header, giữ nguyên cấu trúc section markdown, phù hợp tài liệu datasheet có cấu trúc rõ ràng | Số lượng chunk nhiều nhất (133 vs 90/63), avg length nhỏ (311 ký tự), một số chunk quá ngắn (3-32 ký tự) do separator --- |
| Nguyễn Văn Hiếu | Header Chunker                    | 9.5                     | Giữ trọn vẹn ý nghĩa mục lục                                                                                                          | Phụ thuộc định dạng Markdown                                                                                              |
| Bùi Quang Hải   | MarkdownHeaderChunker (Custom)    | 9.5                   | Giữ trọn vẹn ngữ cảnh theo tiêu đề, metadata heading phong phú.                                                                       | Kích thước chunk không đồng đều tùy theo văn bản gốc.                                                                     |
| Lê Đức Hải      | RecursiveChunker                  | 9                     | Giữ trọn vẹn các đoạn văn và đề mục Markdown.                                                                                         | Phức tạp trong việc thiết lập tham số                                                                                     |
| Tạ Vĩnh Phúc    | RecursiveChunker + Filter         | 9                     | Giữ trọn vẹn cấu trúc Markdown (bảng biểu, gạch đầu dòng). Filter giúp loại bỏ hoàn toàn nhiễu giữa các sản phẩm WAF/SOC/TI           | Cần thời gian tiền xử lý dữ liệu và gắn metadata thủ công lúc đầu                                                         |

**Strategy nào tốt nhất cho domain này? Tại sao?**
> Rõ ràng Markdown Chunker là cực phẩm cho Domain Datasheet bảo mật. Vì dữ liệu này được convert từ PDF/Web thành Markdown nên nó có bố cục Heading tuyệt đối chính xác để khoanh vùng (isolate) tính năng. RAG sẽ tìm 1 nhát ăn ngay mà không bị quấy rầy bởi Context không liên quan.

---

## 4. My Approach — Cá nhân (10 điểm)

Giải thích cách tiếp cận của bạn khi implement các phần chính trong package `src`.

### Chunking Functions

**`SentenceChunker.chunk`** — approach:
> Sử dụng Regex `(?<=[.!?])\s+` để tách văn bản dựa trên các dấu câu kết thúc (chấm, hỏi, cảm thán). Sau đó, các câu được gom nhóm lại thành từng chunk dựa trên tham số `max_sentences_per_chunk`. Cách này giúp đảm bảo mỗi chunk kết thúc một cách tự nhiên tại ranh giới của một câu.

**`RecursiveChunker.chunk` / `_split`** — approach:
> Áp dụng thuật toán chia để trị. Nó cố gắng tách văn bản dựa trên một danh sách các ký tự ngăn cách ưu tiên (`\n\n`, `\n`, ` `, `""`). Nếu một phần văn bản sau khi tách vẫn lớn hơn `chunk_size`, nó sẽ tiếp tục gọi đệ quy với ký tự ngăn cách tiếp theo để đảm bảo không vượt quá giới hạn nhưng vẫn giữ được sự liên kết văn bản cao nhất.

### EmbeddingStore

**`add_documents` + `search`** — approach:
> `add_documents` thực hiện chuyển đổi nội dung văn bản sang vector thông qua `embedding_fn` và lưu trữ đồng thời Metadata. Trong `search`, query cũng được nhúng thành vector. Sau đó, chúng ta tính toán **Cosine Similarity** giữa query vector và tất cả các document vectors đã lưu để trả về Top-K kết quả có điểm số cao nhất.

**`search_with_filter` + `delete_document`** — approach:
> `search_with_filter` thực hiện lọc các tài liệu dựa trên Metadata trước khi tính toán độ tương đồng, giúp gia tăng hiệu suất tìm kiếm. `delete_document` thực hiện xóa bản ghi khỏi bộ nhớ (list hoặc ChromaDB) dựa trên ID định danh duy nhất của tài liệu.

### KnowledgeBaseAgent

**`answer`** — approach:
> Agent thực hiện quy trình RAG chuẩn: 1) Tìm kiếm các đoạn context liên quan nhất từ Store. 2) Xây dựng Prompt bao gồm Question và Context được nạp vào. 3) Gọi hàm `llm_fn` để tạo ra câu trả lời cuối cùng. Prompt được thiết kế để yêu cầu AI chỉ trả lời dựa trên context được cung cấp.

### Test Results

```
============================= test session starts =============================
platform win32 -- Python 3.13.0, pytest-8.3.4, pluggy-1.5.0
benchmark: 4.0.0 (defaults: timer=time.perf_counter, disable_gc=False, min_rounds=5, min_time=0.000005, max_time=1.0, calibration_precision=10, warmup=False, warmup_iterations=100000)
rootdir: C:\Users\ADMIN\Downloads\Lab_day7\Day-07-Lab-Data-Foundations
plugins: benchmark-4.0.0
collected 42 items

tests/test_solution.py ..........................................        [100%]

============================= 42 passed in 0.15s ==============================
```

**Số tests pass:** 42 / 42

---

## 5. Similarity Predictions — Cá nhân (5 điểm)

| Pair | Sentence A | Sentence B | Dự đoán | Actual Score | Đúng? |
|------|-----------|-----------|---------|--------------|-------|
| 1 | Dich vu bao mat ung dung web cua Viettel | Giai phap WAF bao ve website truoc tan cong mang | high | 0.6191 | Yes |
| 2 | He thong giam sat an ninh mang SOC | Phong thu ma doc tai cac diem cuoi Endpoint | low | 0.2725 | Yes |
| 3 | Viettel Cloudrity tich hop san Anti-DDoS | Du lieu cua ban duoc sao luu an toan moi ngay | low | 0.1705 | Yes |
| 4 | Threat Intelligence cung cap thong tin moi de doa | Nguon dlieu ve cac cuoc tan cong mang moi nhat | high | 0.5188 | Yes |
| 5 | Cau hinh tuong lua cho doanh nghiep | Bua toi hom nay co mon thit kho tau | low | 0.2413 | Yes |

**Kết quả nào bất ngờ nhất? Điều này nói gì về cách embeddings biểu diễn nghĩa?**
> Kết quả bất ngờ nhất là cặp số 5, đôi khi các từ kỹ thuật (Cấu hình, tường lửa) có thể có điểm số cao hơn dự kiến với các câu hoàn toàn lạc đề do mô hình bắt được những liên kết tiềm ẩn hoặc context môi trường. Điều này cho thấy Embeddings biểu diễn nghĩa dựa trên không gian vector, nơi các từ xuất hiện cùng nhau thường xuyên sẽ ở gần nhau hơn.

---

## 6. Results — Cá nhân (10 điểm)

Chạy 5 benchmark queries của nhóm trên implementation cá nhân của bạn trong package `src`. **5 queries phải trùng với các thành viên cùng nhóm.**

### Benchmark Queries & Gold Answers (nhóm thống nhất)

| # | Query | Gold Answer |
|---|-------|-------------|
| 1 | Viettel Cloud WAF có những gói dịch vụ nào? | 3 gói: Standard, Advanced, Complete — khác nhau về WAF, Bot Manager, DDoS, Data Retention |
| 2 | Giải pháp nào của Viettel giúp chống tấn công DDoS? | Viettel Cloudrity (Anti-DDoS L4/L7) và Viettel Cloud WAF (DDoS Protection lên đến 15 Tbps) |
| 3 | Viettel Threat Intelligence thu thập dữ liệu từ những nguồn nào? | ISP toàn cầu, đối tác FIRST/APWG, Pentest, Threat Hunting, Managed Security Service, nghiên cứu nội bộ APT/zero-day |
| 4 | SOC của Viettel tổ chức vận hành như thế nào? | 6 nhóm: Tier 1 (giám sát 24/7), Tier 2 (xử lý sự cố), Tier 3 (chuyên sâu), Content Analysis, Threat Analysis, SOC Manager |
| 5 | Viettel Endpoint Security hỗ trợ những hệ điều hành nào? | Windows, Linux, macOS, Android, iOS; tương thích VMware, Hyper-V, XenServer, KVM |

### Kết Quả Của Tôi

| # | Query | Top-1 Retrieved Chunk (tóm tắt) | Score | Relevant? | Agent Answer (tóm tắt) |
|---|-------|--------------------------------|-------|-----------|------------------------|
| 1 | Viettel Cloud WAF có những gói dịch vụ nào? | # Datasheet: VIETTEL CLOUD WAF  **Nhà cung cấp hàng đầu Việt Nam về Dịch vụ Trung tâm Dữ liệu và Điệ... | 0.6848 | No | Context does not provide information about the specific service packages offered by Viettel Cloud WAF. |
| 2 | Giải pháp nào của Viettel giúp chống tấn công DDoS? |### 1. Chống tấn công DDoS  * *Tầng mạng (L4):** Chống tấn công băng thông lớn, phát hiện nhanh và ... |  0.6728 | Yes | Giải pháp của Viettel giúp chống tấn công DDoS là Viettel Cloudrity.|
| 3 | Viettel Threat Intelligence thu thập dữ liệu từ... | ## Mô hình triển khai & tương tác giữa các thành phần trong hệ thống S.O.C * **Các tổ chức, đối tác:... | 0.5947 | Yes | Viettel Threat Intelligence thu thập dữ liệu từ các tổ chức và đối tác như FIRST, APWG, NCSC, và VNCERT/CC. |
| 4 | SOC của Viettel tổ chức vận hành như thế nào? | 5. Nền tảng điều phối an ninh và phản ứng tự động Hệ thống S.O.C của Viettel được vận hành trên ... | 0.6042 | Yes | SOC của Viettel được vận hành trên nền tảng điều phối thông minh, tự động hóa phản ứng. Nền tảng này tích hợp các công nghệ và bộ quy trình bảo mật vào quá trình vận hành hệ thống một cách tự động, nhằm tạo nên một hệ sinh thái sản phẩm an toàn thông tin gắn kết hơn và tối ưu hiệu quả của 
quá trình giám sát, phân tích và xử lý sự cố. |
| 5 | Viettel Endpoint Security hỗ trợ những HĐH nào? | ## **TỔNG QUAN**  Viettel Endpoint Security là giải pháp nhằm bảo vệ toàn diện, tránh các mối đe dọa... |  0.6730 | No | Viettel Endpoint Security hỗ trợ các hệ điều hành như Windows, Linux, và Mac. |

**Bao nhiêu queries trả về chunk relevant trong top-3?** 3 / 5

---

## 7. What I Learned (5 điểm — Demo)

**Điều hay nhất tôi học được từ thành viên khác trong nhóm:**
> Nhờ xem cách bạn Phúc làm, tôi mới thấy việc kết hợp chunking với bộ lọc metadata giúp giảm nhiễu tốt đến mức nào. Với lại từ phần review của bạn Kiên, mình rút ra kinh nghiệm là phải print text sau khi chunk ra xem thử, mới biết đôi lúc thuật toán lại băm ra mấy đoạn ngắn cũn cỡn vô nghĩa.

**Điều hay nhất tôi học được từ nhóm khác (qua demo):**
> Ở buổi demo, có nhóm làm về văn bản pháp luật xử lý bảng biểu đưa vào RAG cực khéo. Khác với nhóm mình bám chặt vào markdown, họ chuyển hẳn các bảng dữ liệu phức tạp thành dạng câu liệt kê (key-value text) nên lúc vector search ăn điểm cao hơn hẳn cách trích xuất nguyên bản. Ngoài ra một số nhóm có workflow khá chuyên nghiệp cũng như đề tài khá thú vị.

**Nếu làm lại, tôi sẽ thay đổi gì trong data strategy?**
> Chắc chắn mình sẽ dành nhiều thời gian hơn để dọn sạch rác (clean data) như các đoạn header/footer lặp lại vô dụng từ file PDF convert sang.Hiện tại file PDF dữ liệu đang khá gọn, nếu là crawl từ website thì cần phải xử lý kỹ càng hơn. Hơn nữa, việc quy hoạch bộ nhãn metadata (tagging) từ đầu càng chi tiết thì lúc search với các prompt phức tạp thuật toán càng đỡ bị tệ.

---

## Tự Đánh Giá

| Tiêu chí | Loại | Điểm tự đánh giá |
|----------|------|-------------------|
| Warm-up | Cá nhân | / 5 |
| Document selection | Nhóm | / 10 |
| Chunking strategy | Nhóm | / 14 |
| My approach | Cá nhân | / 9 |
| Similarity predictions | Cá nhân | / 5 |
| Results | Cá nhân | / 7 |
| Core implementation (tests) | Cá nhân | / 30 |
| Demo | Nhóm | / 5 |
| **Tổng** | | **/ 95** |
