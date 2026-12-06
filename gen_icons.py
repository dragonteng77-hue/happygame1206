"""
PWA 圖示自動產生腳本（生日蛋糕大作戰）
執行後會在同層 icons/ 資料夾輸出 PWA 規範所需的全部尺寸 PNG 圖示。
依賴套件：Pillow （安裝指令：pip install pillow）
執行方式：python gen_icons.py
"""
import os
from PIL import Image, ImageDraw

# ===== 設定參數 =====
OUTPUT_FOLDER = "icons"
# PWA 規範標準尺寸
ICON_SIZES = [72, 96, 128, 144, 152, 192, 384, 512]

# 主題配色（與遊戲頁面一致）
BG_COLOR = (255, 42, 133)        # 主題粉紅
BG_COLOR_DARK = (194, 24, 91)    # 深粉（漸層底部）
CREAM = (255, 253, 249)          # 奶油白
CAKE_PINK = (255, 126, 179)      # 蛋糕第一層
CAKE_YELLOW = (255, 224, 102)    # 蛋糕第二層
CHERRY = (255, 0, 68)            # 櫻桃紅
CANDLE = (0, 210, 255)           # 蠟燭藍


def draw_cake(draw: ImageDraw.ImageDraw, size: int) -> None:
    """在畫布中央繪製可愛三層小蛋糕（座標以 512 基準縮放）。"""
    s = size / 512.0

    def rect(x1, y1, x2, y2, fill):
        draw.rounded_rectangle(
            [x1 * s, y1 * s, x2 * s, y2 * s],
            radius=int(24 * s), fill=fill
        )

    # 底盤
    rect(116, 372, 396, 396, CREAM)
    # 第一層（粉）
    rect(140, 300, 372, 372, CAKE_PINK)
    # 第一層奶油頂
    rect(136, 284, 376, 312, CREAM)
    # 第二層（黃）
    rect(184, 224, 328, 284, CAKE_YELLOW)
    # 第二層奶油頂
    rect(180, 210, 332, 236, CREAM)

    # 頂部櫻桃
    cx, cy, r = 256, 188, 22
    draw.ellipse([cx - r * s, cy - r * s, cx + r * s, cy + r * s], fill=CHERRY)

    # 中央蠟燭與火焰
    draw.rectangle([250 * s, 150 * s, 262 * s, 200 * s], fill=CANDLE)
    draw.ellipse([248 * s, 128 * s, 264 * s, 152 * s], fill=(255, 221, 0))


def make_base_icon(base_size: int = 512) -> Image.Image:
    """建立基礎大尺寸圖示：粉紅漸層圓角底 + 蛋糕圖案。"""
    img = Image.new("RGBA", (base_size, base_size), BG_COLOR)
    draw = ImageDraw.Draw(img)

    # 簡易垂直漸層背景
    for y in range(base_size):
        ratio = y / base_size
        r = int(BG_COLOR[0] * (1 - ratio) + BG_COLOR_DARK[0] * ratio)
        g = int(BG_COLOR[1] * (1 - ratio) + BG_COLOR_DARK[1] * ratio)
        b = int(BG_COLOR[2] * (1 - ratio) + BG_COLOR_DARK[2] * ratio)
        draw.line([(0, y), (base_size, y)], fill=(r, g, b))

    # 圓角遮罩（Android maskable 圖示建議保留安全邊距）
    mask = Image.new("L", (base_size, base_size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, base_size, base_size], radius=int(base_size * 0.22), fill=255
    )
    rounded = Image.new("RGBA", (base_size, base_size), (0, 0, 0, 0))
    rounded.paste(img, (0, 0), mask)

    # 在圓角圖上繪製蛋糕
    draw_cake(ImageDraw.Draw(rounded), base_size)
    return rounded


def main() -> None:
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)
        print(f"✅ 已建立 {OUTPUT_FOLDER} 資料夾")

    base_icon = make_base_icon(512)

    for size in ICON_SIZES:
        resized = base_icon.resize((size, size), Image.Resampling.LANCZOS)
        save_path = os.path.join(OUTPUT_FOLDER, f"icon-{size}x{size}.png")
        resized.save(save_path, "PNG")
        print(f"✅ 已生成: {save_path}")

    print("\n🎉 所有 PWA 圖示生成完畢！")
    print(f"圖示存放路徑：{os.path.abspath(OUTPUT_FOLDER)}")


if __name__ == "__main__":
    main()
