import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

fig, ax = plt.subplots(figsize=(13, 9.5))
ax.set_xlim(0, 13)
ax.set_ylim(0, 9.5)
ax.axis('off')

c_input = '#3E7CB1'
c_process = '#4C9A4C'
c_crypto = '#B8524E'
c_output = '#7B5EA7'
c_text = 'white'


def box(x, y, w, h, text, color, fontsize=9.5):
    b = FancyBboxPatch((x, y), w, h,
                        boxstyle="round,pad=0.06,rounding_size=0.1",
                        linewidth=1.3, edgecolor='#2b2b2b',
                        facecolor=color, zorder=3)
    ax.add_patch(b)
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center',
             fontsize=fontsize, color=c_text, weight='bold', zorder=4,
             linespacing=1.5)


def down_arrow(x, y_top, y_bottom, color='#2b2b2b', lw=1.7):
    a = FancyArrowPatch((x, y_top), (x, y_bottom), arrowstyle='-|>',
                         mutation_scale=15, linewidth=lw, color=color,
                         zorder=2, shrinkA=0, shrinkB=0)
    ax.add_patch(a)


def side_arrow(x1, y, x2, color='#8a8a8a', lw=1.4):
    a = FancyArrowPatch((x1, y), (x2, y), arrowstyle='-|>',
                         mutation_scale=15, linewidth=lw, color=color,
                         zorder=2, shrinkA=0, shrinkB=0)
    ax.add_patch(a)


# ---- Title ----
ax.text(6.5, 9.2, 'QR Code Generator & Scanner — System Architecture',
        ha='center', fontsize=16, weight='bold')
ax.text(6.5, 8.82, 'End-to-End Encrypted (Argon2id + AES) · Fully Offline · Python + OpenCV',
        ha='center', fontsize=10, style='italic', color='#555555')

col_w = 3.6
gx, gcx = 0.6, 0.6 + 1.8       # generation column
sx, scx = 8.8, 8.8 + 1.8       # scanning column

# ============ GENERATION ============
ax.text(gcx, 8.25, 'GENERATION', ha='center', fontsize=13, weight='bold', color=c_input)

y = 7.45
box(gx, y, col_w, 0.62, 'User Input\n(text / URL / data)', c_input)
down_arrow(gcx, y, y - 0.42)

y -= 1.02
box(gx, y, col_w, 0.62, 'Choose: encrypt with\npassphrase, or send as plain text', c_process, fontsize=8.8)
down_arrow(gcx, y, y - 0.42)

y -= 1.15
box(gx, y, col_w, 0.75,
    'If encrypting:\nJSON-wrap + expiry -> zlib compress\n-> Argon2id derive key -> Fernet\n(AES) encrypt',
    c_crypto, fontsize=8.3)
down_arrow(gcx, y, y - 0.42)

y -= 1.02
box(gx, y, col_w, 0.62, 'qrcode library\n(builds the QR module grid)', c_process, fontsize=9)
down_arrow(gcx, y, y - 0.42)

y -= 1.02
box(gx, y, col_w, 0.62, 'QR Code Image\n(.png saved to disk)', c_output)
gen_bottom_y = y

# ============ SCANNING ============
ax.text(scx, 8.25, 'SCANNING', ha='center', fontsize=13, weight='bold', color=c_input)

y = 7.45
box(sx, y, col_w, 0.62, 'QR Image / Webcam Frame', c_input, fontsize=9)
down_arrow(scx, y, y - 0.42)

y -= 1.02
box(sx, y, col_w, 0.62, 'OpenCV QRCodeDetector\n(detectAndDecode)', c_process, fontsize=8.8)
down_arrow(scx, y, y - 0.42)

y -= 1.02
box(sx, y, col_w, 0.62, 'Check for format tag\n(ENC1 / ENC2 / ENC3)', c_process, fontsize=8.8)
down_arrow(scx, y, y - 0.42)

y -= 1.25
box(sx, y, col_w, 0.85,
    'If tag found:\nprompt passphrase -> derive key\n(Argon2id, or legacy PBKDF2 for\nold codes) -> decrypt -> decompress\n-> check expiry',
    c_crypto, fontsize=8)
down_arrow(scx, y, y - 0.42)

y -= 1.02
box(sx, y, col_w, 0.62, 'Original Data\n(displayed to user)', c_output)
scan_bottom_y = y

# ---- connector between the two flows ----
mid_y = gen_bottom_y + 0.31
side_arrow(gx + col_w + 0.05, mid_y, sx - 0.05)
ax.text(6.5, mid_y + 0.22, 'physical / digital QR transfer', ha='center', fontsize=8.3,
        style='italic', color='#6f6f6f')

# ---- bottom note ----
ax.text(6.5, 1.05,
        'All processing — generation, compression, Argon2id key derivation, encryption, decoding, decryption — runs 100% locally.\n'
        'No internet or external API is required at any step.',
        ha='center', fontsize=9.5, color='#222222', linespacing=1.7,
        bbox=dict(boxstyle='round,pad=0.55', facecolor='#F3F3F3', edgecolor='#999999'))

# ---- legend ----
legend_items = [
    mpatches.Patch(color=c_input, label='Input / Output'),
    mpatches.Patch(color=c_process, label='Processing'),
    mpatches.Patch(color=c_crypto, label='Encryption / Decryption'),
    mpatches.Patch(color=c_output, label='Final Result'),
]
ax.legend(handles=legend_items, loc='lower center', ncol=4, bbox_to_anchor=(0.5, -0.02),
          frameon=False, fontsize=9)

plt.tight_layout()
plt.savefig('/home/claude/qr_project/architecture_diagram.png', dpi=220, bbox_inches='tight', facecolor='white')
print("Saved.")
