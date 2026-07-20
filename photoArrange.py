import os
import hashlib
import shutil
from pathlib import Path

def calculate_hash(file_path, chunk_size=8192):
    """ファイルのハッシュ値（MD5）を計算して返す"""
    hasher = hashlib.md5()
    with open(file_path, 'rb') as f:
        while chunk := f.read(chunk_size):
            hasher.update(chunk)
    return hasher.hexdigest()

def deduplicate_multiple_folders(target_dirs, duplicate_dir):
    """複数のフォルダを横断して重複ファイルを検知し、指定フォルダに移動する"""
    dup_path = Path(duplicate_dir)
    dup_path.mkdir(parents=True, exist_ok=True)

    # フォルダをまたいで重複を判定するために、辞書をループの外で初期化
    seen_hashes = {}
    total_duplicates = 0

    print("\nファイルの解析を開始します...\n")

    # 1. すべての年フォルダを順番に処理
    for target_dir in target_dirs:
        target_path = Path(target_dir)

        # フォルダが存在しない場合はスキップ
        if not target_path.exists() or not target_path.is_dir():
            print(f"[スキップ] 見つからない、またはフォルダではありません: {target_dir}")
            continue

        print(f"--- {target_path.name} フォルダをチェック中 ---")

        for file_path in target_path.rglob('*'):
            if file_path.is_file():
                file_hash = calculate_hash(file_path)

                # すでに別の年/日付フォルダで同じ中身の画像が見つかっているか判定
                if file_hash in seen_hashes:
                    total_duplicates += 1

                    # 移動先でファイル名が被る場合のリネーム処理
                    dest_file = dup_path / file_path.name
                    counter = 1
                    while dest_file.exists():
                        dest_file = dup_path / f"{file_path.stem}_{counter}{file_path.suffix}"
                        counter += 1

                    print(f"  [重複] {file_path.relative_to(target_path)} -> 隔離しました")
                    shutil.move(str(file_path), str(dest_file))
                else:
                    # 初めて見るファイルは辞書に記録
                    seen_hashes[file_hash] = file_path

        # 2. 中身が空になった日付フォルダを削除
        for dir_path in sorted(target_path.rglob('*'), key=lambda x: len(x.parts), reverse=True):
            if dir_path.is_dir():
                if not any(dir_path.iterdir()):
                    print(f"  [削除] 空フォルダ: {dir_path.relative_to(target_path)}")
                    dir_path.rmdir()

        print(f"{target_path.name} のチェック完了\n")

    print(f"すべての処理が完了しました！ 合計 {total_duplicates} 個の重複ファイルを隔離しました。")


if __name__ == "__main__":
    # ==========================================
    # 実行前に以下の2つのパスをご自身の環境に合わせて書き換えてください
    # ==========================================

    # 1. 年フォルダ（2021, 2022など）が入っている大元のフォルダのパス
    ROOT_DIRECTORY = r"D:/Picture"

    # 2. 重複した写真を一時的に退避させる先のフォルダのパス
    DUPLICATE_DIRECTORY = r"D:/Picture/Photos_Duplicates"

    # ==========================================

    # フォルダ名が数字のみ かつ 4文字のもの（年フォルダ）だけをリスト化
    target_directories_raw = [
        p for p in Path(ROOT_DIRECTORY).iterdir()
        if p.is_dir() and p.name.isdigit() and len(p.name) == 4
    ]

    # 年が古い順から処理するようにソート（古い年のファイルが「原本」として残るようになります）
    TARGET_DIRECTORIES = sorted(target_directories_raw)

    # 処理対象のフォルダを事前に画面に表示
    print("以下のフォルダを処理対象とします:")
    for d in TARGET_DIRECTORIES:
        print(f" - {d.name}")
    print("-" * 30)

    # 対象フォルダが1つ以上あれば処理を開始
    if TARGET_DIRECTORIES:
        deduplicate_multiple_folders(TARGET_DIRECTORIES, DUPLICATE_DIRECTORY)
    else:
        print(f"エラー: '{ROOT_DIRECTORY}' の中に4桁数字の年フォルダが見つかりませんでした。パスが正しいか確認してください。")
