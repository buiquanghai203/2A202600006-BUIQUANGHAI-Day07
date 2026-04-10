import os
from pathlib import Path
from src.chunking import ChunkingStrategyComparator

def main():
    comparator = ChunkingStrategyComparator()
    
    # 1. Liệt kê danh sách các file trong data/
    data_dir = Path("data")
    
    # Sửa lỗi glob: Lấy tất cả file .md và .txt
    files = []
    for ext in ["*.md", "*.txt"]:
        files.extend(list(data_dir.glob(ext)))
    
    if not files:
        print("❌ Không tìm thấy file .md hoặc .txt nào trong thư mục data/.")
        return

    # Sắp xếp theo tên cho dễ nhìn
    files.sort(key=lambda x: x.name)

    print("\n📚 DANH SÁCH TÀI LIỆU CÓ SẴN:")
    for i, file in enumerate(files, start=1):
        print(f"  {i}. {file.name}")

    # 2. Cho người dùng chọn file
    try:
        user_input = input("\n👉 Nhập số thứ tự file bạn muốn so sánh (hoặc 'q' để thoát): ")
        if user_input.lower() == 'q':
            return
            
        choice = int(user_input)
        if choice < 1 or choice > len(files):
            print("❌ Lựa chọn không hợp lệ.")
            return
        selected_file = files[choice - 1]
    except ValueError:
        print("❌ Vui lòng nhập một con số.")
        return

    # 3. Đọc dữ liệu và so sánh
    try:
        text = selected_file.read_text(encoding="utf-8")
    except Exception as e:
        print(f"❌ Không thể đọc file: {e}")
        return
    
    print("\n" + "="*60)
    print(f"📄 Đang so sánh trên file: {selected_file.name}")
    print(f"📏 Tổng độ dài văn bản: {len(text)} ký tự")
    print("-" * 60)

    # Chạy so sánh (mặc định chunk_size=300)
    results = comparator.compare(text, chunk_size=300)

    # In kết quả dạng bảng
    print(f"{'Chiến lược':<20} | {'Số lượng Chunk':<15} | {'Độ dài TB':<15}")
    print("-" * 60)
    
    for strategy, stats in results.items():
        print(f"{strategy:<20} | {stats['count']:<15} | {stats['avg_length']:<15.2f}")

    print("-" * 60)
    print("\n🧐 NHẬN XÉT CHI KIẾT CHUNKING MỚI (markdown_headers):")
    headers_chunks = results.get('markdown_headers', {}).get('chunks', [])
    if headers_chunks:
        print(f"  - Tổng cộng {len(headers_chunks)} đoạn được tách theo Tiêu Đề.")
        print(f"  - Nội dung mẩu tin đầu tiên: \"{headers_chunks[0][:100].replace(chr(10), ' ')}...\"")
    else:
        print("  - Không tìm thấy tiêu đề Markdown (#) trong file này or chiến lược không tạo ra chunk.")

if __name__ == "__main__":
    main()
