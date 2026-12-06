"""
PWA 圖示自動產生腳本
自動輸出所有標準尺寸的 PWA 圖示至 icons 資料夾
依賴套件：Pillow (安裝指令：pip install pillow)
"""
import os
from PIL import Image, ImageDraw, ImageFont

# 設定參數
OUTPUT_FOLDER = "icons"
# PWA 規範標準尺寸
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]
# 圖示主題色（可自行修改）
BACKGROUND_COLOR = (37, 99, 235)  # 主題藍
TEXT_COLOR = (255, 255, 255)      # 白色文字


def create_sample_icon(base_size=512):
    """建立範例圖示（若有自有 Logo，可替換為讀取本地圖片）"""
    image = Image.new('RGBA', (base_size, base_size), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(image)

    # 繪製範例文字
    try:
        font = ImageFont.truetype("arial.ttf", size=int(base_size * 0.35))
    except IOError:
        font = ImageFont.load_default(size=int(base_size * 0.35))

    text = "PWA"
    bbox = draw.textbbox((0, 0), text, font=font)
    text_w = bbox[2] - bbox[0]
    text_h = bbox[3] - bbox[1]
    x = (base_size - text_w) // 2
    y = (base_size - text_h) // 2 - bbox[1]

    draw.text((x, y), text, fill=TEXT_COLOR, font=font)
    return image


def main():
    # 建立輸出資料夾
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"✅ 已建立 {OUTPUT_FOLDER} 資料夾")

    # 生成基礎大尺寸圖示
    base_icon = create_sample_icon(512)

    # 輸出各尺寸
    for size in ICON_SIZES:
        resized_icon = base_icon.resize((size, size), Image.Resampling.LANCZOS)
        save_path = os.path.join(OUTPUT_FOLDER, f"icon-{size}x{size}.png")
        resized_icon.save(save_path, "PNG")
        print(f"✅ 已生成: {save_path}")

    print("\n🎉 所有圖示生成完畢！")
    print(f"圖示存放路徑：{os.path.abspath(OUTPUT_FOLDER)}")


if __name__ == "__main__":
    main()
