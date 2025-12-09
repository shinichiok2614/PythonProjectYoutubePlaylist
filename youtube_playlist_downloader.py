import os
import yt_dlp

ROOT_DIR = "download"
os.makedirs(ROOT_DIR, exist_ok=True)

def download_playlist(url):
    print("🔍 Đang phân tích playlist...\n")

    # Lấy thông tin playlist để tạo folder riêng
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    playlist_title = info.get("title", "Playlist")
    playlist_folder = os.path.join(ROOT_DIR, playlist_title)

    # Tạo thư mục riêng cho playlist
    os.makedirs(playlist_folder, exist_ok=True)

    print(f"📁 Playlist: {playlist_title}")
    print(f"📂 Lưu tại: {playlist_folder}\n")

    # Thiết lập tải video
    ydl_opts = {
        "outtmpl": os.path.join(playlist_folder, "%(playlist_index)s - %(title)s.%(ext)s"),

        # Tải video có cả audio + video (progressive)
        "format": "mp4[ext=mp4][vcodec!=none][acodec!=none]/best",

        # 🚀 Tăng tốc (Cách 1)
        "fragment_threads": 10,
        "concurrent_fragment_downloads": 10,
        "http_chunk_size": 10485760,
        "retries": 20,
        "file_access_retries": 20,

        "quiet": False,
    }

    print("⬇️ Đang tải toàn bộ playlist...\n")

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        print("\n🎉 Hoàn tất playlist!")
        print("📁 Lưu tại thư mục:", playlist_folder)

    except Exception as e:
        print("❌ Lỗi:", e)


if __name__ == "__main__":
    url = input("Nhập link playlist YouTube: ").strip()
    download_playlist(url)
