import csv
import json
from datetime import datetime
from yt_dlp import YoutubeDL

BASE = "/home/kazu/vocaloid/"
CSV_FILE = BASE + "views_timeseries.csv"

# 🔥 プレイリストURL
PLAYLIST_URL = "https://www.youtube.com/playlist?list=PL8g1KpLwZtvkVd4dXI7TofPMLnOzXkYvE"

# 🔥 タイトル → 短縮名
SHORT = {
    "Goodbye Declaration / Chinozo": "グッバイ宣言",
    "siinamota - Young Girl A (Official video with English sub)": "少女A",
    "Mesmerizer / Hatsune Miku＆Kasane Teto": "メズマライザー",
    "【VOCALOID Original】ECHO【Gumi English】": "ECHO",
    "Tetoris / Kasane Teto": "テトリス",
    "Kikuo - Love me, Love me, Love me": "ラブミー",
    "DECO*27 - Rabbit Hole feat. Hatsune Miku": "ラビットホール",
    "DECO*27 - Monitoring feat. Hatsune Miku": "モニタリング",
    "Yukopi - 強風オールバック (feat.歌愛ユキ)": "強風オールバック",
    "きゅうくらりん / いよわ feat.可不（Kyu-kurarin / Iyowa feat.Kafu）": "きゅうくらりん",
    "【GUMI】KING【Kanaria】": "KING",
    "オーバーライド - 重音テトSV[吉田夜世]": "オーバーライド",
    "BUTCHER VANITY ft. Yi Xi": "ブッチャーバニティ",
    "inabakumori - Lagtrain (Vo. Kaai Yuki)": "ラグトレイン",
    "DECO*27 - The Vampire feat. Hatsune Miku": "ヴァンパイア",
    "混沌ブギ / jon-YAKITORY, 初音ミク -Konton Boogie / jon-YAKITORY, Hatsune Miku-": "混沌ブギ",
    "ハチ - 砂の惑星 feat.初音ミク , HACHI - DUNE ft.Miku Hatsune": "砂の惑星",
    "inabakumori - Lost Umbrella (Vo. Kaai Yuki)": "ロストアンブレラ",
    "PinocchioP - God-ish feat. Hatsune Miku": "ゴッディッシュ",
    "mikitoP『 ROKI 』MV": "ロキ"
}

# 🔥 yt-dlp の共通オプション
YDL_OPTS = {
    "skip_download": True,
}

# 🔥 プレイリストから動画一覧を取得（yt_dlp モジュール版）
def get_playlist_videos(url):
    with YoutubeDL(YDL_OPTS) as ydl:
        info = ydl.extract_info(url, download=False)
    return [(e["title"], e["id"]) for e in info["entries"]]

# 🔥 短縮名に変換した動画リストを作る
def get_short_video_list(url):
    videos = get_playlist_videos(url)
    result = []
    for title, vid in videos:
        short = SHORT.get(title, title)
        result.append((short, vid))
    return result

# 🔥 再生数を取得（yt_dlp モジュール版）
def get_views(video_id):
    url = f"https://www.youtube.com/watch?v={video_id}"
    with YoutubeDL(YDL_OPTS) as ydl:
        info = ydl.extract_info(url, download=False)
    return info.get("view_count", 0)

# 🔥 CSV 初期化
def init_csv(videos):
    try:
        open(CSV_FILE, "r")
    except FileNotFoundError:
        with open(CSV_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header = ["timestamp"] + [v[0] for v in videos]
            writer.writerow(header)

# 🔥 メイン処理
def main():
    videos = get_short_video_list(PLAYLIST_URL)
    videos = videos[:20]  # 20動画に制限

    init_csv(videos)

    now = datetime.now().isoformat(timespec="seconds")
    row = [now]

    for short, vid in videos:
        views = get_views(vid)
        row.append(views)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(row)

    print("Saved playlist view timeseries.")

main()
