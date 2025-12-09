import os
import yt_dlp

ROOT_DIR = "download"
os.makedirs(ROOT_DIR, exist_ok=True)


# ================================
# LẤY DANH SÁCH CHẤT LƯỢNG TỪ VIDEO ĐẦU PLAYLIST
# ================================
def list_formats(sample_video_url):
    print("🔍 Đang lấy danh sách chất lượng từ video đầu playlist...\n")

    ydl_opts = {"quiet": True}
    formats = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(sample_video_url, download=False)
        for f in info.get("formats", []):
            # Chỉ lấy video có cả âm thanh (progressive)
            if f.get("vcodec") != "none" and f.get("acodec") != "none" and f.get("ext") == "mp4":
                height = f.get("height")
                fps = f.get("fps")
                size = f.get("filesize") or f.get("filesize_approx")
                if size:
                    size_text = f"{size / 1024 / 1024:.1f} MB"
                else:
                    size_text = "?"

                formats.append({
                    "format_id": f["format_id"],
                    "height": height,
                    "fps": fps,
                    "size": size_text
                })

    # Loại trùng + sắp giảm dần theo độ phân giải
    unique = {f["format_id"]: f for f in formats}
    result = sorted(unique.values(), key=lambda x: x["height"], reverse=True)
    return result


# ================================
# TẢI TOÀN PLAYLIST THEO CHẤT LƯỢNG ĐÃ CHỌN
# ================================
def download_playlist(url, format_id):
    print("🔍 Đang phân tích playlist...\n")

    # Lấy thông tin playlist (để lấy title + index)
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = info.get("title", "Playlist")
    playlist_folder = os.path.join(ROOT_DIR, playlist_title)

    os.makedirs(playlist_folder, exist_ok=True)

    print(f"📁 Playlist: {playlist_title}")
    print(f"📂 Lưu vào thư mục: {playlist_folder}\n")

    # Thiết lập yt-dlp cho playlist
    ydl_opts = {
        "outtmpl": os.path.join(playlist_folder, "%(playlist_index)s - %(title)s.%(ext)s"),

        # Format người dùng chọn
        "format": format_id,

        "merge_output_format": "mp4",

        # 🚀 TĂNG TỐC
        "fragment_threads": 10,
        "concurrent_fragment_downloads": 10,
        "http_chunk_size": 10485760,
        "retries": 20,
        "file_access_retries": 20,

        "quiet": False,
    }

    print("⬇️ Đang tải playlist...\n")
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print("\n🎉 Tải hoàn tất!")
        print("📁 Lưu tại:", playlist_folder)

    except Exception as e:
        print("❌ Lỗi:", e)


# ================================
# CHƯƠNG TRÌNH CHÍNH
# ================================
if __name__ == "__main__":
    playlist_url = input("Nhập link playlist YouTube: ").strip()

    # Lấy video đầu tiên để phân tích chất lượng
    print("🔁 Đang lấy video đầu tiên trong playlist...\n")
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        pl_info = ydl.extract_info(playlist_url, download=False)
        first_video = pl_info["entries"][0]["url"]

    # Lấy danh sách chất lượng
    formats = list_formats(first_video)

    if not formats:
        print("❌ Không tìm thấy chất lượng MP4 + audio.")
        exit()

    print("🎬 Danh sách chất lượng video:")
    for i, f in enumerate(formats):
        print(f"{i+1}. {f['height']}p - {f['fps']}fps - {f['size']}  (ID: {f['format_id']})")

    # Người dùng chọn format
    choice = int(input("\nChọn chất lượng (1,2,3,...): ")) - 1
    format_id = formats[choice]["format_id"]

    print(f"\n📌 Chọn chất lượng: {formats[choice]['height']}p\n")

    # Tải playlist theo chất lượng đã chọn
    download_playlist(playlist_url, format_id)
