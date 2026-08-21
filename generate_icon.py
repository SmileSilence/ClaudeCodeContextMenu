"""
图标生成器 — 纯 Python 标准库生成 Agent 启动级联菜单的 .ico 文件。
生成多分辨率图标（16/32/48/256px），Windows 右键菜单使用。
一次性生成五个图标：
  - claude.ico（Claude 暖橙色）
  - codex.ico（Codex 青色）
  - dsh.ico（DeepSeek Harness 品牌蓝）
  - agent.ico（Agent 中性蓝）
  - mimocode.ico（MiMoCode 紫罗兰色）
共享同一套「圆角深色背景 + 星形火花」绘制逻辑，仅主色不同。
"""

import struct
from pathlib import Path

# 各图标主色（星形火花颜色）
CLAUDE_ORANGE = (217, 119, 87)    # #D97757 - Claude 暖橙
CODEX_CYAN = (45, 212, 191)       # #2DD4BF - Codex 青色
DSH_BLUE = (77, 107, 254)         # #4D6BFE - DeepSeek Harness 品牌蓝
AGENT_BLUE = (96, 165, 250)       # #60A5FA - Agent 中性蓝
MIMOCODE_PURPLE = (167, 139, 250) # #A78BFA - MiMoCode 紫罗兰色

# 深色背景（所有图标共用，保持 Claude 风格）
BG_DARK = (30, 30, 30)            # #1E1E1E


def _make_bmp(width: int, height: int, primary: tuple, bpp: int = 32) -> bytearray:
    """
    构建 BMP 像素数据（不含 BITMAPFILEHEADER，含 BITMAPINFOHEADER）。
    primary: 主色 (R, G, B)，用于绘制星形火花。
    返回整个 BMP 数据块，可直接写入 .ico 文件。
    """
    # 每行 4 字节对齐
    row_bytes = ((width * bpp + 31) // 32) * 4
    pixel_array_size = row_bytes * height

    # BITMAPINFOHEADER (40 bytes)
    bi_size = 40
    planes = 1
    compression = 0
    x_pels = 0
    y_pels = 0
    clr_used = 0
    clr_important = 0
    headers_size = bi_size

    # 对于 32bpp，还需要位掩码（12 bytes）如果是 BI_BITFIELDS
    # 这里用 32bpp 的非压缩格式
    data_size = headers_size + pixel_array_size

    buf = bytearray(data_size)
    # BITMAPINFOHEADER
    struct.pack_into("<IiiHHIIiiII", buf, 0,
        bi_size, width, height * 2,  # height*2 = 双倍高度（含 AND mask，实际是 top-down 用负高度）
        planes, bpp, compression,
        pixel_array_size, x_pels, y_pels,
        clr_used, clr_important)

    # 像素数据：从上到下逐行
    for y in range(height):
        row_start = headers_size + y * row_bytes
        for x in range(width):
            r, g, b, a = _pixel_at(x, y, width, height, primary)
            offset = row_start + x * 4
            buf[offset:offset + 4] = bytes([b, g, r, a])

    return buf


def _pixel_at(x: int, y: int, w: int, h: int, primary: tuple) -> tuple:
    """
    计算像素颜色 (R, G, B, A)。
    绘制风格：深色圆角矩形 + 主色星形/火花图案。
    primary: 主色 (R, G, B)，决定火花颜色。
    """
    # 归一化坐标 (0~1)
    nx = x / (w - 1) if w > 1 else 0
    ny = y / (h - 1) if h > 1 else 0

    # 背景：圆角矩形（深色）
    radius = 0.18
    alpha = 255

    # 检查是否在圆角矩形内
    if not _in_rounded_rect(nx, ny, radius):
        return (0, 0, 0, 0)  # 完全透明

    # 深色背景
    bg_r, bg_g, bg_b = BG_DARK

    # 居中绘制一个简化的火花/星形图案
    cx, cy = 0.5, 0.5
    dx, dy = nx - cx, ny - cy
    dist = (dx * dx + dy * dy) ** 0.5

    # 火花效果：在中心区域绘制主色光晕
    inner_radius = 0.22
    if dist < inner_radius:
        # 在中心区域混合主色
        t = 1.0 - (dist / inner_radius)
        r = int(bg_r + (primary[0] - bg_r) * t)
        g = int(bg_g + (primary[1] - bg_g) * t)
        b = int(bg_b + (primary[2] - bg_b) * t)
        return (r, g, b, alpha)

    # 绘制多条射线（抽象火花）
    angle = _get_angle(dx, dy)
    ray_strength = _ray_strength(angle, dist, 0.42)

    if ray_strength > 0:
        r = int(bg_r + (primary[0] - bg_r) * ray_strength)
        g = int(bg_g + (primary[1] - bg_g) * ray_strength)
        b = int(bg_b + (primary[2] - bg_b) * ray_strength)
        return (r, g, b, alpha)

    return (bg_r, bg_g, bg_b, alpha)


def _in_rounded_rect(nx: float, ny: float, r: float) -> bool:
    """检查点是否在圆角矩形内。"""
    if r <= nx <= 1 - r and 0 <= ny <= 1:
        return True
    if r <= ny <= 1 - r and 0 <= nx <= 1:
        return True
    # 四个圆角
    corners = [(r, r), (1 - r, r), (r, 1 - r), (1 - r, 1 - r)]
    for cx, cy in corners:
        dx, dy = nx - cx, ny - cy
        if (dx * dx + dy * dy) <= r * r:
            return True
    return False


def _get_angle(dx: float, dy: float) -> float:
    """返回角度（弧度），范围 [-pi, pi]"""
    import math
    return math.atan2(dy, dx)


def _ray_strength(angle: float, dist: float, max_dist: float) -> float:
    """计算射线强度。绘制 4 条射线形成星形。"""
    import math
    # 4 条射线，间隔 90 度，从 -45 度开始（形成类似十字星的形状）
    num_rays = 4
    base_offset = -math.pi / 4  # -45度开始

    best = 0.0
    for i in range(num_rays):
        ray_angle = base_offset + i * (2 * math.pi / num_rays)
        angle_diff = abs(_normalize_angle(angle - ray_angle))
        # 射线角度范围
        ray_width = math.pi / 8  # 22.5 度宽
        if angle_diff < ray_width:
            # 在射线角度内
            angle_factor = 1.0 - (angle_diff / ray_width)
            dist_factor = 1.0 - (dist / max_dist)
            if dist_factor > 0:
                strength = angle_factor * dist_factor
                best = max(best, strength)
    return best


def _normalize_angle(a: float) -> float:
    """归一化角度到 [-pi, pi]"""
    import math
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


def generate_ico(output_path: str, primary: tuple, sizes: list = None) -> Path:
    """
    生成 .ico 文件，包含多个分辨率。
    primary: 主色 (R, G, B)。
    """
    if sizes is None:
        sizes = [16, 32, 48, 256]

    # 为每个尺寸生成 BMP 数据
    images = []
    for size in sizes:
        bmp_data = bytes(_make_bmp(size, size, primary))
        images.append((size, size, bmp_data))

    # 计算偏移量
    header_size = 6  # ICO header
    dir_entry_size = 16
    dir_size = header_size + len(images) * dir_entry_size

    # 构建 ICO 文件
    out = bytearray()
    # ICO header
    out.extend(struct.pack("<HHH", 0, 1, len(images)))  # reserved, type=ico, count

    # 目录项 + 计算偏移
    offset = dir_size
    for w, h, data in images:
        size = len(data)
        # 尺寸超过 256 时写 0
        entry_w = w if w < 256 else 0
        entry_h = h if h < 256 else 0
        out.extend(struct.pack("<BBBBHHII",
            entry_w, entry_h, 0, 0,        # width, height, colors, reserved
            1, 32,                          # planes, bpp
            size, offset                    # size, offset
        ))
        offset += size

    # 图像数据
    for _, _, data in images:
        out.extend(data)

    path = Path(output_path)
    path.write_bytes(bytes(out))
    return path


def generate_icons(output_dir) -> list:
    """一次性生成全部五个图标，返回生成的 Path 列表。"""
    specs = [
        ("claude.ico", CLAUDE_ORANGE),
        ("codex.ico", CODEX_CYAN),
        ("dsh.ico", DSH_BLUE),
        ("agent.ico", AGENT_BLUE),
        ("mimocode.ico", MIMOCODE_PURPLE),
    ]
    generated = []
    for filename, primary in specs:
        path = Path(output_dir) / filename
        generate_ico(str(path), primary=primary)
        generated.append(path)
    return generated


if __name__ == "__main__":
    out_dir = Path(__file__).parent
    for path in generate_icons(out_dir):
        print(f"已生成图标: {path} ({path.stat().st_size} bytes)")
