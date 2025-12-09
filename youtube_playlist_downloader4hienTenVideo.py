import os
import yt_dlp

ROOT_DIR = "download"
os.makedirs(ROOT_DIR, exist_ok=True)


# ====== LABEL FORMAT ======
def human_label_from_format(f):
    height = f.get("height") or "?"
    fps = f.get("fps") or "?"
    ext = f.get("ext") or "?"
    size = f.get("filesize") or f.get("filesize_approx") or 0
    size_text = f"{size / (1024 * 1024):.1f} MB" if size else "?"
    return f"{height}p - {fps}fps - {ext} - {size_text}"


# ====== LẤY CHẤT LƯỢNG ======
def list_formats(sample_video_url):
    print("🔍 Đang lấy danh sách chất lượng...\n")
    ydl_opts = {"quiet": True}
    formats = []

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(sample_video_url, download=False)

        for f in info.get("formats", []):
            if f.get("vcodec") != "none" and f.get("acodec") != "none":
                fmt = {
                    "format_id": f["format_id"],
                    "height": f.get("height") or 0,
                    "ext": f.get("ext"),
                    "fps": f.get("fps"),
                    "filesize": f.get("filesize") or f.get("filesize_approx"),
                }
                fmt["label"] = human_label_from_format(f)
                formats.append(fmt)

    # lọc unique + sort
    unique = {}
    for f in formats:
        key = (f["height"], f["ext"])
        if key not in unique:
            unique[key] = f

    result = sorted(unique.values(), key=lambda x: x["height"], reverse=True)
    return [{"format_id": r["format_id"], "label": r["label"]} for r in result]


# ====== TẢI MP4 ======
def download_playlist_mp4(url, format_id, start_i, end_i):
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    title = info.get("title", "Playlist")
    safe_title = "".join(c for c in title if c not in r'\/:*?"<>|')
    folder = os.path.join(ROOT_DIR, safe_title)
    os.makedirs(folder, exist_ok=True)

    print("\n📂 Lưu MP4 vào thư mục:", folder)

    ydl_opts = {
        "format": format_id,
        "merge_output_format": "mp4",
        "quiet": False,
        "outtmpl": os.path.join(folder, "%(playlist_index)03d - %(title)s.%(ext)s"),
        "playliststart": start_i,
        "playlistend": end_i,
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print("\n🎉 Tải MP4 hoàn tất.")


# ====== TẢI MP3 ======
def download_playlist_mp3(url, start_i, end_i):
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        info = ydl.extract_info(url, download=False)

    title = info.get("title", "Playlist")
    safe_title = "".join(c for c in title if c not in r'\/:*?"<>|')
    folder = os.path.join(ROOT_DIR, safe_title + "_MP3")
    os.makedirs(folder, exist_ok=True)

    print("\n📂 Lưu MP3 vào thư mục:", folder)

    ydl_opts = {
        "format": "bestaudio/best",
        "quiet": False,
        "playliststart": start_i,
        "playlistend": end_i,
        "outtmpl": os.path.join(folder, "%(playlist_index)03d - %(title)s.%(ext)s"),
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])

    print("\n🎉 Tải MP3 hoàn tất.")


# ====== MAIN ======
if __name__ == "__main__":
    playlist_url = input("Nhập link playlist YouTube: ").strip()

    # Lấy thông tin playlist
    with yt_dlp.YoutubeDL({"quiet": True}) as ydl:
        pl_info = ydl.extract_info(playlist_url, download=False)

    entries = [e for e in pl_info["entries"] if e]
    total_videos = len(entries)

    print(f"\n📌 Playlist có tổng cộng: **{total_videos} video**\n")

    # Nhập khoảng tải
    while True:
        try:
            start_i = int(input(f"Tải từ video số (1–{total_videos}): "))
            end_i = int(input(f"Tới video số (1–{total_videos}): "))
            if 1 <= start_i <= end_i <= total_videos:
                break
            print("❗ Khoảng không hợp lệ, nhập lại.")
        except:
            print("❗ Vui lòng nhập số.")

    # ======= HIỆN TÊN VIDEO TRONG KHOẢNG =======
    print("\n📄 Danh sách video sẽ tải:")

    for idx in range(start_i - 1, end_i):
        vid = entries[idx]
        print(f"{idx+1}. {vid.get('title')}")

    print("\n(Tổng số:", end_i - start_i + 1, "video)\n")

    # ======= CHỌN CHẾ ĐỘ =======
    print("""
Chọn chế độ tải:
1) Tải Video MP4 (có chọn chất lượng)
2) Tải MP3 (audio-only)
""")
    mode = input("Chọn (1/2): ").strip()

    # Chế độ MP3 — tải ngay
    if mode == "2":
        download_playlist_mp3(playlist_url, start_i, end_i)
        exit()

    # Chế độ MP4 — lấy chất lượng
    first_video = entries[start_i - 1]
    sample_url = first_video.get("webpage_url")

    formats = list_formats(sample_url)

    print("\n🎬 Danh sách chất lượng:")
    for i, f in enumerate(formats):
        print(f"{i+1}. {f['label']}")

    choice = int(input("\nChọn chất lượng (1..n): ")) - 1
    format_id = formats[choice]["format_id"]

    download_playlist_mp4(playlist_url, format_id, start_i, end_i)
