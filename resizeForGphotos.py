import os
from pathlib import Path
try:
    from PIL import Image
except ImportError:
    print("Pillowがインストールされていません。ターミナルで 'pip install Pillow' を実行してください。")
    exit()

def resize_for_gphotos(src_root, dest_root, max_size):
    """
    指定したフォルダ内の写真をリサイズし、フォルダ構造を維持したまま別フォルダへ保存する。
    既に保存先にファイルが存在する場合はスキップする。
    """
    src_root_path = Path(src_root)
    dest_root_path = Path(dest_root)

    # 4桁数字の年フォルダのみを抽出
    target_directories = [
        p for p in src_root_path.iterdir()
        if p.is_dir() and p.name.isdigit() and len(p.name) == 4
    ]
    target_directories = sorted(target_directories)

    if not target_directories:
        print(f"エラー: '{src_root}' に4桁数字の年フォルダが見つかりません。")
        return

    print(f"アップロード用フォルダ作成先: {dest_root_path.resolve()}")
    print("-" * 30)

    processed_count = 0
    already_exists_count = 0
    error_count = 0
    skipped_count = 0

    # 対応する画像フォーマット
    supported_extensions = ['.jpg', '.jpeg', '.png', '.webp', '.bmp']

    for target_dir in target_directories:
        print(f"\n[{target_dir.name}] フォルダの写真をチェック中...")

        for file_path in target_dir.rglob('*'):
            if file_path.is_file():
                # 拡張子チェック（非対応ファイルはスキップ）
                if file_path.suffix.lower() not in supported_extensions:
                    skipped_count += 1
                    continue

                # 保存先のパスを事前に計算
                # 例: src_root/2023/01-01/IMG.jpg -> dest_root/2023/01-01/IMG.jpg
                rel_path = file_path.relative_to(src_root_path)
                dest_path = dest_root_path / rel_path

                # 【追加】既にリサイズ済みのファイルが存在する場合はスキップ
                if dest_path.exists():
                    already_exists_count += 1
                    continue

                try:
                    with Image.open(file_path) as img:
                        # 1. EXIFデータを取得
                        exif = img.info.get('exif')

                        # 2. リサイズ処理
                        img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

                        # 保存先のフォルダが存在しない場合は作成
                        dest_path.parent.mkdir(parents=True, exist_ok=True)

                        # 3. 保存オプションの設定
                        save_kwargs = {}
                        if file_path.suffix.lower() in ['.jpg', '.jpeg']:
                            save_kwargs['quality'] = 85
                            if exif:
                                save_kwargs['exif'] = exif

                        # 画像を保存
                        img.save(dest_path, **save_kwargs)
                        processed_count += 1

                except Exception as e:
                    print(f"  [エラー] {file_path.relative_to(src_root_path)}: {e}")
                    error_count += 1

    print("\n" + "=" * 30)
    print(f"処理完了！")
    print(f" - 新規リサイズ保存: {processed_count} 枚")
    if already_exists_count > 0:
        print(f" - 処理スキップ (リサイズ済み): {already_exists_count} 枚")
    if skipped_count > 0:
        print(f" - 処理スキップ (非対応ファイル): {skipped_count} 個")
    if error_count > 0:
        print(f" - エラー発生: {error_count} 個")
    print("=" * 30)


if __name__ == "__main__":
    # ==========================================
    # パスの設定
    # ==========================================

    # 1. 元の写真が入っている大元のフォルダ (前回と同じ)
    ROOT_DIRECTORY = r"D:/Picture"

    # 2. リサイズ後の写真を保存する新しいフォルダ (Googleフォトアップロード用)
    UPLOAD_DIRECTORY = r"D:/Picture/Photos_For_GooglePhotos"

    # 3. リサイズするサイズの長辺 (px)
    MAX_EDGE_SIZE = 400

    # ==========================================

    resize_for_gphotos(ROOT_DIRECTORY, UPLOAD_DIRECTORY, MAX_EDGE_SIZE)
