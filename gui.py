"""
gui.py
------
Modern CustomTkinter Graphical User Interface for the QR Code Generator & Scanner.
Featuring:
1. QR Generator:
   - Dynamic templates: Plain Text, URL, Wi-Fi, vCard, Email, SMS
   - Live Preview canvas
   - Center Logo/Icon embedding
   - Custom Foreground and Background color pickers with visual swatches
   - End-to-End Encryption (AES-128 Fernet with Argon2id/PBKDF2) & Expiration
   - Multi-format Export (PNG, JPG, PDF, SVG) and Copy to Clipboard
2. QR Scanner:
   - File scanner for QR code images
   - Embedded real-time webcam feed with live green bounding box detection
   - Automatic decryption prompt for password-protected QR codes
   - Action buttons: Copy to Clipboard, Open URL in Browser
3. Batch Generator:
   - Bulk QR code generation from text lines or CSV files
   - Multi-core parallel CPU execution support
4. History & Logs:
   - Searchable log table of generated and scanned QR codes
   - CSV export and log clearing capabilities
"""

import os
import sys
import time
import threading
import webbrowser
import subprocess
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser, simpledialog, ttk
from typing import Optional

import cv2
from PIL import Image, ImageTk
import customtkinter as ctk

# Local imports
from generator import create_qr_image, generate_qr, generate_batch, generate_batch_parallel
from scanner import is_encrypted, decrypt_data
import templates
import history_manager

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class QRApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("QR Code Generator & Scanner — Professional Suite")
        self.geometry("1080x740")
        self.minsize(920, 640)

        # State variables
        self.current_qr_img: Optional[Image.Image] = None
        self.current_qr_preview: Optional[ImageTk.PhotoImage] = None
        self.fg_color = "#000000"
        self.bg_color = "#FFFFFF"
        self.logo_path: Optional[str] = None

        # Camera state
        self.webcam_running = False
        self.cap: Optional[cv2.VideoCapture] = None
        self.webcam_thread: Optional[threading.Thread] = None

        # Configure layout
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # Build UI
        self._create_sidebar()
        self._create_main_frames()
        self._show_frame("generate")

        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # -------------------------------------------------------------
    # SIDEBAR NAVIGATION
    # -------------------------------------------------------------
    def _create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(6, weight=1)

        # App Logo / Title Banner
        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="⚡ QR SUITE",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 5))

        self.sub_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Enterprise Edition",
            font=ctk.CTkFont(size=12, slant="italic"),
            text_color="gray"
        )
        self.sub_label.grid(row=1, column=0, padx=20, pady=(0, 20))

        # Navigation Buttons
        self.nav_buttons = {}

        nav_items = [
            ("generate", "🎨 Generate QR", self._show_generate),
            ("scan", "📷 Scan & Decode", self._show_scan),
            ("batch", "⚡ Batch Engine", self._show_batch),
            ("history", "📜 History & Logs", self._show_history),
        ]

        for idx, (key, label, cmd) in enumerate(nav_items, start=2):
            btn = ctk.CTkButton(
                self.sidebar_frame,
                text=label,
                corner_radius=8,
                height=40,
                border_spacing=10,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray70", "gray30"),
                anchor="w",
                font=ctk.CTkFont(size=14, weight="bold"),
                command=cmd
            )
            btn.grid(row=idx, column=0, padx=15, pady=6, sticky="ew")
            self.nav_buttons[key] = btn

        # Theme Selector
        self.appearance_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Appearance Mode:",
            anchor="w",
            font=ctk.CTkFont(size=12)
        )
        self.appearance_label.grid(row=7, column=0, padx=20, pady=(10, 0), sticky="w")

        self.appearance_option = ctk.CTkOptionMenu(
            self.sidebar_frame,
            values=["Dark", "Light", "System"],
            command=self._change_appearance_mode
        )
        self.appearance_option.grid(row=8, column=0, padx=20, pady=(5, 20), sticky="ew")
        self.appearance_option.set("Dark")

    def _show_frame(self, name: str):
        for key, btn in self.nav_buttons.items():
            if key == name:
                btn.configure(fg_color=("gray75", "gray25"), text_color=("blue", "white"))
            else:
                btn.configure(fg_color="transparent", text_color=("gray10", "gray90"))

        for frame_key, frame in self.frames.items():
            if frame_key == name:
                frame.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
            else:
                frame.grid_forget()

    def _show_generate(self):
        self._show_frame("generate")

    def _show_scan(self):
        self._show_frame("scan")

    def _show_batch(self):
        self._show_frame("batch")

    def _show_history(self):
        self._refresh_history_table()
        self._show_frame("history")

    def _change_appearance_mode(self, new_mode: str):
        ctk.set_appearance_mode(new_mode)

    # -------------------------------------------------------------
    # MAIN CONTAINERS
    # -------------------------------------------------------------
    def _create_main_frames(self):
        self.frames = {
            "generate": ctk.CTkFrame(self, corner_radius=10, fg_color="transparent"),
            "scan": ctk.CTkFrame(self, corner_radius=10, fg_color="transparent"),
            "batch": ctk.CTkFrame(self, corner_radius=10, fg_color="transparent"),
            "history": ctk.CTkFrame(self, corner_radius=10, fg_color="transparent"),
        }

        self._build_generate_tab()
        self._build_scan_tab()
        self._build_batch_tab()
        self._build_history_tab()

    # -------------------------------------------------------------
    # 1. GENERATE TAB
    # -------------------------------------------------------------
    def _build_generate_tab(self):
        parent = self.frames["generate"]
        parent.grid_columnconfigure(0, weight=3)
        parent.grid_columnconfigure(1, weight=2)
        parent.grid_rowconfigure(0, weight=1)

        # Left Column - Scrollable Controls
        left_scroll = ctk.CTkScrollableFrame(parent, label_text="QR Code Customization & Options")
        left_scroll.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        left_scroll.grid_columnconfigure(0, weight=1)

        # Section 1: Template
        sec1 = ctk.CTkFrame(left_scroll)
        sec1.pack(fill="x", pady=(0, 10), padx=5, ipady=5)

        lbl1 = ctk.CTkLabel(sec1, text="1. Payload Template", font=ctk.CTkFont(size=14, weight="bold"))
        lbl1.pack(anchor="w", padx=10, pady=(8, 4))

        self.payload_type_var = ctk.StringVar(value="Plain Text / URL")
        type_combo = ctk.CTkOptionMenu(
            sec1,
            variable=self.payload_type_var,
            values=["Plain Text / URL", "Wi-Fi Network", "vCard Contact", "Email", "SMS"],
            command=self._on_template_selected
        )
        type_combo.pack(fill="x", padx=10, pady=5)

        self.content_fields_frame = ctk.CTkFrame(sec1, fg_color="transparent")
        self.content_fields_frame.pack(fill="x", padx=10, pady=5)
        self._render_text_template_fields()

        # Section 2: Security & Encryption
        sec2 = ctk.CTkFrame(left_scroll)
        sec2.pack(fill="x", pady=10, padx=5, ipady=5)

        lbl2 = ctk.CTkLabel(sec2, text="2. Security & Encryption", font=ctk.CTkFont(size=14, weight="bold"))
        lbl2.pack(anchor="w", padx=10, pady=(8, 4))

        self.encrypt_var = ctk.BooleanVar(value=False)
        chk_enc = ctk.CTkSwitch(
            sec2,
            text="Enable AES-128 Encryption",
            variable=self.encrypt_var,
            command=self._toggle_encryption_fields
        )
        chk_enc.pack(anchor="w", padx=10, pady=5)

        self.passphrase_entry = ctk.CTkEntry(sec2, placeholder_text="Passphrase / Key", show="*", state="disabled")
        self.passphrase_entry.pack(fill="x", padx=10, pady=4)

        self.expiry_entry = ctk.CTkEntry(sec2, placeholder_text="Expiration (Seconds, Optional)", state="disabled")
        self.expiry_entry.pack(fill="x", padx=10, pady=4)

        # Section 3: Styling & Logo
        sec3 = ctk.CTkFrame(left_scroll)
        sec3.pack(fill="x", pady=10, padx=5, ipady=5)

        lbl3 = ctk.CTkLabel(sec3, text="3. Styling & Branding", font=ctk.CTkFont(size=14, weight="bold"))
        lbl3.pack(anchor="w", padx=10, pady=(8, 4))

        # Colors Frame
        colors_frame = ctk.CTkFrame(sec3, fg_color="transparent")
        colors_frame.pack(fill="x", padx=10, pady=4)

        self.btn_fg_color = ctk.CTkButton(
            colors_frame, text="Fill Color: #000000", fg_color="#000000",
            hover_color="#222222", text_color="#FFFFFF", command=self._pick_fg_color
        )
        self.btn_fg_color.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.btn_bg_color = ctk.CTkButton(
            colors_frame, text="Background: #FFFFFF", fg_color="#FFFFFF",
            hover_color="#E0E0E0", text_color="#000000", command=self._pick_bg_color
        )
        self.btn_bg_color.pack(side="right", expand=True, fill="x", padx=(5, 0))

        # Center Logo
        logo_frame = ctk.CTkFrame(sec3, fg_color="transparent")
        logo_frame.pack(fill="x", padx=10, pady=6)

        self.btn_choose_logo = ctk.CTkButton(logo_frame, text="🖼️ Select Center Logo", command=self._choose_logo)
        self.btn_choose_logo.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.btn_clear_logo = ctk.CTkButton(logo_frame, text="Clear", fg_color="gray40", hover_color="gray30", command=self._clear_logo)
        self.btn_clear_logo.pack(side="right", padx=(5, 0))

        self.logo_lbl = ctk.CTkLabel(sec3, text="No center logo selected", font=ctk.CTkFont(size=11, slant="italic"), text_color="gray")
        self.logo_lbl.pack(anchor="w", padx=10, pady=(0, 4))

        # Error Correction Level
        lbl_ec = ctk.CTkLabel(sec3, text="Error Correction Level:", font=ctk.CTkFont(size=12))
        lbl_ec.pack(anchor="w", padx=10, pady=(4, 2))

        self.ec_var = ctk.StringVar(value="M (15%)")
        ec_combo = ctk.CTkOptionMenu(
            sec3,
            variable=self.ec_var,
            values=["L (7%)", "M (15%)", "Q (25%)", "H (30% - Best with Logo)"]
        )
        ec_combo.pack(fill="x", padx=10, pady=(0, 8))

        # Generate Button
        btn_gen = ctk.CTkButton(
            left_scroll,
            text="✨ Generate Live Preview",
            font=ctk.CTkFont(size=15, weight="bold"),
            height=45,
            command=self._generate_preview
        )
        btn_gen.pack(fill="x", pady=15, padx=5)

        # Right Column - Preview & Actions
        right_frame = ctk.CTkFrame(parent)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        preview_header = ctk.CTkLabel(right_frame, text="Live Preview", font=ctk.CTkFont(size=16, weight="bold"))
        preview_header.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        # Preview Container
        self.preview_container = ctk.CTkFrame(right_frame, fg_color=("gray85", "gray15"), corner_radius=8)
        self.preview_container.grid(row=1, column=0, padx=15, pady=10, sticky="nsew")
        self.preview_container.grid_rowconfigure(0, weight=1)
        self.preview_container.grid_columnconfigure(0, weight=1)

        self.preview_canvas = ctk.CTkLabel(
            self.preview_container,
            text="Your QR code preview will appear here",
            font=ctk.CTkFont(size=13),
            text_color="gray"
        )
        self.preview_canvas.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Action Buttons
        action_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        action_frame.grid(row=2, column=0, padx=15, pady=15, sticky="ew")
        action_frame.grid_columnconfigure((0, 1), weight=1)

        btn_save = ctk.CTkButton(action_frame, text="💾 Save to File...", height=38, command=self._save_qr_file)
        btn_save.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        btn_copy = ctk.CTkButton(action_frame, text="📋 Copy Image", height=38, fg_color="gray40", hover_color="gray30", command=self._copy_image_to_clipboard)
        btn_copy.grid(row=0, column=1, padx=(5, 0), sticky="ew")

    def _on_template_selected(self, choice: str):
        for child in self.content_fields_frame.winfo_children():
            child.destroy()

        if choice == "Plain Text / URL":
            self._render_text_template_fields()
        elif choice == "Wi-Fi Network":
            self._render_wifi_template_fields()
        elif choice == "vCard Contact":
            self._render_vcard_template_fields()
        elif choice == "Email":
            self._render_email_template_fields()
        elif choice == "SMS":
            self._render_sms_template_fields()

    def _render_text_template_fields(self):
        lbl = ctk.CTkLabel(self.content_fields_frame, text="Content / Text / URL:", font=ctk.CTkFont(size=12))
        lbl.pack(anchor="w", pady=(2, 2))

        self.text_input = ctk.CTkTextbox(self.content_fields_frame, height=110, font=("Consolas", 12))
        self.text_input.pack(fill="x", pady=2)
        self.text_input.insert("1.0", "https://antigravity.google")

    def _render_wifi_template_fields(self):
        box = ctk.CTkFrame(self.content_fields_frame)
        box.pack(fill="x", pady=2, ipady=4)

        ctk.CTkLabel(box, text="Network Name (SSID):").pack(anchor="w", padx=8, pady=(4, 0))
        self.wifi_ssid_var = ctk.StringVar()
        ctk.CTkEntry(box, textvariable=self.wifi_ssid_var, placeholder_text="My Home Wi-Fi").pack(fill="x", padx=8, pady=2)

        ctk.CTkLabel(box, text="Password:").pack(anchor="w", padx=8, pady=(4, 0))
        self.wifi_pass_var = ctk.StringVar()
        ctk.CTkEntry(box, textvariable=self.wifi_pass_var, show="*", placeholder_text="Network Password").pack(fill="x", padx=8, pady=2)

        ctk.CTkLabel(box, text="Security Type:").pack(anchor="w", padx=8, pady=(4, 0))
        self.wifi_sec_var = ctk.StringVar(value="WPA")
        ctk.CTkOptionMenu(box, variable=self.wifi_sec_var, values=["WPA", "WEP", "NOPASS"]).pack(fill="x", padx=8, pady=2)

        self.wifi_hidden_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(box, text="Hidden Network", variable=self.wifi_hidden_var).pack(anchor="w", padx=8, pady=(6, 4))

    def _render_vcard_template_fields(self):
        box = ctk.CTkFrame(self.content_fields_frame)
        box.pack(fill="x", pady=2, ipady=4)

        fields = [
            ("Full Name:", "vcard_name_var", "John Doe"),
            ("Phone:", "vcard_phone_var", "+1234567890"),
            ("Email:", "vcard_email_var", "john@example.com"),
            ("Company:", "vcard_org_var", "Acme Corp"),
            ("Job Title:", "vcard_title_var", "Software Engineer"),
            ("Website:", "vcard_url_var", "https://example.com"),
        ]
        for label, attr, ph in fields:
            setattr(self, attr, ctk.StringVar())
            ctk.CTkLabel(box, text=label).pack(anchor="w", padx=8, pady=(3, 0))
            ctk.CTkEntry(box, textvariable=getattr(self, attr), placeholder_text=ph).pack(fill="x", padx=8, pady=1)

    def _render_email_template_fields(self):
        box = ctk.CTkFrame(self.content_fields_frame)
        box.pack(fill="x", pady=2, ipady=4)

        self.email_to_var = ctk.StringVar()
        self.email_subject_var = ctk.StringVar()
        self.email_body_var = ctk.StringVar()

        ctk.CTkLabel(box, text="Recipient Email:").pack(anchor="w", padx=8, pady=(4, 0))
        ctk.CTkEntry(box, textvariable=self.email_to_var, placeholder_text="target@example.com").pack(fill="x", padx=8, pady=2)

        ctk.CTkLabel(box, text="Subject:").pack(anchor="w", padx=8, pady=(4, 0))
        ctk.CTkEntry(box, textvariable=self.email_subject_var, placeholder_text="Inquiry").pack(fill="x", padx=8, pady=2)

        ctk.CTkLabel(box, text="Body:").pack(anchor="w", padx=8, pady=(4, 0))
        ctk.CTkEntry(box, textvariable=self.email_body_var, placeholder_text="Hello...").pack(fill="x", padx=8, pady=2)

    def _render_sms_template_fields(self):
        box = ctk.CTkFrame(self.content_fields_frame)
        box.pack(fill="x", pady=2, ipady=4)

        self.sms_phone_var = ctk.StringVar()
        self.sms_msg_var = ctk.StringVar()

        ctk.CTkLabel(box, text="Phone Number:").pack(anchor="w", padx=8, pady=(4, 0))
        ctk.CTkEntry(box, textvariable=self.sms_phone_var, placeholder_text="+1234567890").pack(fill="x", padx=8, pady=2)

        ctk.CTkLabel(box, text="Message Text:").pack(anchor="w", padx=8, pady=(4, 0))
        ctk.CTkEntry(box, textvariable=self.sms_msg_var, placeholder_text="Hello!").pack(fill="x", padx=8, pady=2)

    def _toggle_encryption_fields(self):
        state = "normal" if self.encrypt_var.get() else "disabled"
        self.passphrase_entry.configure(state=state)
        self.expiry_entry.configure(state=state)

    def _pick_fg_color(self):
        color = colorchooser.askcolor(color=self.fg_color, title="Select QR Code Color")[1]
        if color:
            self.fg_color = color
            # Contrast calculation for text
            text_col = "#FFFFFF" if self._is_dark_hex(color) else "#000000"
            self.btn_fg_color.configure(text=f"Fill: {color.upper()}", fg_color=color, hover_color=color, text_color=text_col)

    def _pick_bg_color(self):
        color = colorchooser.askcolor(color=self.bg_color, title="Select Background Color")[1]
        if color:
            self.bg_color = color
            text_col = "#FFFFFF" if self._is_dark_hex(color) else "#000000"
            self.btn_bg_color.configure(text=f"Background: {color.upper()}", fg_color=color, hover_color=color, text_color=text_col)

    def _is_dark_hex(self, hex_color: str) -> bool:
        try:
            hex_color = hex_color.lstrip("#")
            r, g, b = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
            luminance = (0.299 * r + 0.587 * g + 0.114 * b)
            return luminance < 128
        except Exception:
            return True

    def _choose_logo(self):
        path = filedialog.askopenfilename(
            title="Select Logo Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.ico")]
        )
        if path:
            self.logo_path = path
            self.logo_lbl.configure(text=f"Selected: {os.path.basename(path)}", text_color="#2FA572")

    def _clear_logo(self):
        self.logo_path = None
        self.logo_lbl.configure(text="No center logo selected", text_color="gray")

    def _get_payload_string(self) -> str:
        template = self.payload_type_var.get()
        if template == "Plain Text / URL":
            return self.text_input.get("1.0", tk.END).strip()
        elif template == "Wi-Fi Network":
            ssid = self.wifi_ssid_var.get().strip()
            if not ssid:
                raise ValueError("Wi-Fi SSID network name cannot be empty.")
            return templates.format_wifi(ssid, self.wifi_pass_var.get(), self.wifi_sec_var.get(), self.wifi_hidden_var.get())
        elif template == "vCard Contact":
            name = self.vcard_name_var.get().strip()
            if not name:
                raise ValueError("Contact name cannot be empty.")
            return templates.format_vcard(name, self.vcard_phone_var.get(), self.vcard_email_var.get(),
                                           self.vcard_org_var.get(), self.vcard_title_var.get(), self.vcard_url_var.get())
        elif template == "Email":
            to = self.email_to_var.get().strip()
            if not to:
                raise ValueError("Email recipient cannot be empty.")
            return templates.format_email(to, self.email_subject_var.get(), self.email_body_var.get())
        elif template == "SMS":
            phone = self.sms_phone_var.get().strip()
            if not phone:
                raise ValueError("Phone number cannot be empty.")
            return templates.format_sms(phone, self.sms_msg_var.get())
        return ""

    def _generate_preview(self):
        try:
            raw_data = self._get_payload_string()
            if not raw_data:
                messagebox.showwarning("Warning", "Please enter data or URL to generate.")
                return

            passphrase = self.passphrase_entry.get().strip() if self.encrypt_var.get() else None
            valid_for_seconds = None
            if passphrase and self.expiry_entry.get().strip():
                try:
                    valid_for_seconds = float(self.expiry_entry.get().strip())
                except ValueError:
                    messagebox.showwarning("Invalid Expiry", "Expiry must be a valid number of seconds.")
                    return

            ec_code = self.ec_var.get()[0]

            img = create_qr_image(
                data=raw_data,
                fill_color=self.fg_color,
                back_color=self.bg_color,
                error_correction=ec_code,
                logo_path=self.logo_path,
                passphrase=passphrase,
                valid_for_seconds=valid_for_seconds
            )

            self.current_qr_img = img

            # Display with CustomTkinter Image
            preview_img = img.copy()
            preview_img.thumbnail((340, 340), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=preview_img, dark_image=preview_img, size=preview_img.size)

            self.preview_canvas.configure(image=ctk_img, text="")
            self.preview_canvas.image = ctk_img
        except Exception as e:
            messagebox.showerror("Error Generating QR", str(e))

    def _save_qr_file(self):
        if not self.current_qr_img:
            self._generate_preview()
            if not self.current_qr_img:
                return

        path = filedialog.asksaveasfilename(
            title="Save QR Code",
            defaultextension=".png",
            filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg"), ("PDF Document", "*.pdf"), ("SVG Vector", "*.svg")]
        )
        if not path:
            return

        try:
            raw_data = self._get_payload_string()
            passphrase = self.passphrase_entry.get().strip() if self.encrypt_var.get() else None
            valid_for = float(self.expiry_entry.get().strip()) if (passphrase and self.expiry_entry.get().strip()) else None

            generate_qr(
                data=raw_data,
                filename=path,
                fill_color=self.fg_color,
                back_color=self.bg_color,
                error_correction=self.ec_var.get()[0],
                overwrite=True,
                passphrase=passphrase,
                valid_for_seconds=valid_for,
                logo_path=self.logo_path
            )
            messagebox.showinfo("Saved", f"QR Code successfully saved to:\n{path}")
            self._refresh_history_table()
        except Exception as e:
            messagebox.showerror("Save Failed", str(e))

    def _copy_image_to_clipboard(self):
        if not self.current_qr_img:
            messagebox.showwarning("Warning", "Generate a QR code first.")
            return

        try:
            temp_path = os.path.join(os.environ.get("TEMP", "/tmp"), "qr_clip_temp.png")
            self.current_qr_img.save(temp_path, "PNG")
            if sys.platform == "win32":
                ps_cmd = f"Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Clipboard]::SetImage([System.Drawing.Image]::FromFile('{temp_path}'))"
                subprocess.run(["powershell", "-Command", ps_cmd], check=True, creationflags=subprocess.CREATE_NO_WINDOW)
            else:
                # Linux xclip fallback if available
                subprocess.run(["xclip", "-selection", "clipboard", "-t", "image/png", "-i", temp_path], check=False)
            messagebox.showinfo("Clipboard", "QR Code image copied to clipboard!")
        except Exception as e:
            messagebox.showerror("Clipboard Error", f"Could not copy to clipboard: {e}")

    # -------------------------------------------------------------
    # 2. SCAN TAB
    # -------------------------------------------------------------
    def _build_scan_tab(self):
        parent = self.frames["scan"]
        parent.grid_columnconfigure(0, weight=3)
        parent.grid_columnconfigure(1, weight=2)
        parent.grid_rowconfigure(0, weight=1)

        # Left Column: Controls & Live Stream
        left_frame = ctk.CTkFrame(parent)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        left_frame.grid_rowconfigure(1, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        btn_box = ctk.CTkFrame(left_frame, fg_color="transparent")
        btn_box.grid(row=0, column=0, padx=15, pady=15, sticky="ew")
        btn_box.grid_columnconfigure((0, 1), weight=1)

        btn_load_img = ctk.CTkButton(btn_box, text="📂 Scan Image File...", height=38, command=self._scan_file_dialog)
        btn_load_img.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.btn_webcam_toggle = ctk.CTkButton(btn_box, text="📹 Start Live Webcam", height=38, fg_color="#1F6AA5", hover_color="#144870", command=self._toggle_webcam)
        self.btn_webcam_toggle.grid(row=0, column=1, padx=(5, 0), sticky="ew")

        # Camera Display View
        self.scan_display_container = ctk.CTkFrame(left_frame, fg_color=("gray85", "gray15"), corner_radius=8)
        self.scan_display_container.grid(row=1, column=0, padx=15, pady=(0, 15), sticky="nsew")
        self.scan_display_container.grid_rowconfigure(0, weight=1)
        self.scan_display_container.grid_columnconfigure(0, weight=1)

        self.scan_display = ctk.CTkLabel(
            self.scan_display_container,
            text="Webcam video feed or loaded image will appear here",
            font=ctk.CTkFont(size=14),
            text_color="gray"
        )
        self.scan_display.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

        # Right Column: Results & Actions
        right_frame = ctk.CTkFrame(parent)
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=0)
        right_frame.grid_rowconfigure(1, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        res_header = ctk.CTkLabel(right_frame, text="Decoded Result & Payload", font=ctk.CTkFont(size=16, weight="bold"))
        res_header.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        self.scan_result_text = ctk.CTkTextbox(right_frame, font=("Consolas", 12))
        self.scan_result_text.grid(row=1, column=0, padx=15, pady=10, sticky="nsew")

        self.enc_status_lbl = ctk.CTkLabel(right_frame, text="Status: Ready to scan", font=ctk.CTkFont(size=12, slant="italic"), text_color="gray")
        self.enc_status_lbl.grid(row=2, column=0, padx=15, pady=(0, 5), sticky="w")

        actions = ctk.CTkFrame(right_frame, fg_color="transparent")
        actions.grid(row=3, column=0, padx=15, pady=15, sticky="ew")
        actions.grid_columnconfigure((0, 1), weight=1)

        btn_copy_text = ctk.CTkButton(actions, text="📋 Copy Text", height=38, command=self._copy_scanned_text)
        btn_copy_text.grid(row=0, column=0, padx=(0, 5), sticky="ew")

        self.btn_open_url = ctk.CTkButton(actions, text="🌐 Open URL", height=38, state="disabled", command=self._open_decoded_url)
        self.btn_open_url.grid(row=0, column=1, padx=(5, 0), sticky="ew")

    def _scan_file_dialog(self):
        self._stop_webcam()
        path = filedialog.askopenfilename(
            title="Select QR Code Image",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.bmp *.webp *.tiff")]
        )
        if not path:
            return

        try:
            cv_img = cv2.imread(path)
            if cv_img is None:
                messagebox.showerror("Error", "Could not load the specified image.")
                return

            # Display loaded image preview
            rgb_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb_img)
            pil_img.thumbnail((440, 340), Image.Resampling.LANCZOS)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)

            self.scan_display.configure(image=ctk_img, text="")
            self.scan_display.image = ctk_img

            # Scan raw data
            detector = cv2.QRCodeDetector()
            raw, _, _ = detector.detectAndDecode(cv_img)

            if not raw:
                self._display_scan_result("No QR code was detected in this image.", status="No QR found")
                return

            if is_encrypted(raw):
                pw = simpledialog.askstring("Encrypted QR Code", "This QR code is encrypted. Enter passphrase:", show="*")
                if not pw:
                    self._display_scan_result("[Encrypted QR code — passphrase not entered]", status="Encrypted (Locked)")
                    return
                try:
                    plaintext = decrypt_data(raw, pw)
                    self._display_scan_result(plaintext, status="Decrypted successfully")
                    history_manager.log_event("scan", plaintext[:120], content_type=templates.parse_payload_type(plaintext), encrypted=True)
                    self._refresh_history_table()
                except Exception as e:
                    self._display_scan_result(f"[Decryption error: {e}]", status="Decryption failed")
            else:
                self._display_scan_result(raw, status="Decoded successfully")
                history_manager.log_event("scan", raw[:120], content_type=templates.parse_payload_type(raw), encrypted=False)
                self._refresh_history_table()

        except Exception as e:
            messagebox.showerror("Scan Error", str(e))

    def _toggle_webcam(self):
        if self.webcam_running:
            self._stop_webcam()
        else:
            self._start_webcam()

    def _start_webcam(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            messagebox.showerror("Webcam Error", "Could not open webcam feed.")
            return

        self.webcam_running = True
        self.btn_webcam_toggle.configure(text="🛑 Stop Webcam", fg_color="#C0392B", hover_color="#962D22")
        self.webcam_thread = threading.Thread(target=self._webcam_loop, daemon=True)
        self.webcam_thread.start()

    def _stop_webcam(self):
        self.webcam_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.btn_webcam_toggle.configure(text="📹 Start Live Webcam", fg_color="#1F6AA5", hover_color="#144870")

    def _webcam_loop(self):
        detector = cv2.QRCodeDetector()
        last_detected_raw = None
        last_detect_time = 0

        while self.webcam_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret or frame is None:
                break

            now = time.time()
            if now - last_detect_time > 0.3:
                data, points, _ = detector.detectAndDecode(frame)
                if data and data != last_detected_raw:
                    last_detected_raw = data
                    last_detect_time = now
                    self.after(0, self._handle_live_detection, data)

                if points is not None and len(points) > 0:
                    pts = points[0].astype(int)
                    for i in range(len(pts)):
                        pt1 = tuple(pts[i])
                        pt2 = tuple(pts[(i + 1) % len(pts)])
                        cv2.line(frame, pt1, pt2, (0, 255, 0), 3)

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_img = Image.fromarray(rgb)
            pil_img.thumbnail((480, 360), Image.Resampling.NEAREST)
            ctk_img = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=pil_img.size)

            self.scan_display.configure(image=ctk_img, text="")
            self.scan_display.image = ctk_img

            time.sleep(0.03)

    def _handle_live_detection(self, raw_data: str):
        if is_encrypted(raw_data):
            self._stop_webcam()
            pw = simpledialog.askstring("Encrypted QR Code Detected",
                                        "Detected encrypted QR code. Enter passphrase to decrypt:", show="*")
            if pw:
                try:
                    plain = decrypt_data(raw_data, pw)
                    self._display_scan_result(plain, status="Decrypted successfully")
                    history_manager.log_event("scan", plain[:120], content_type=templates.parse_payload_type(plain), encrypted=True)
                    self._refresh_history_table()
                except Exception as e:
                    self._display_scan_result(f"[Decryption failed: {e}]", status="Decryption failed")
            else:
                self._display_scan_result("[Encrypted QR code — passphrase required]", status="Encrypted")
        else:
            self._display_scan_result(raw_data, status="Decoded successfully from webcam")
            history_manager.log_event("scan", raw_data[:120], content_type=templates.parse_payload_type(raw_data), encrypted=False)
            self._refresh_history_table()

    def _display_scan_result(self, text: str, status: str = ""):
        self.scan_result_text.delete("1.0", tk.END)
        self.scan_result_text.insert("1.0", text)
        self.enc_status_lbl.configure(text=f"Status: {status}")

        if text.startswith("http://") or text.startswith("https://"):
            self.btn_open_url.configure(state="normal")
        else:
            self.btn_open_url.configure(state="disabled")

    def _copy_scanned_text(self):
        text = self.scan_result_text.get("1.0", tk.END).strip()
        if text:
            self.clipboard_clear()
            self.clipboard_append(text)
            messagebox.showinfo("Copied", "Decoded text copied to clipboard!")

    def _open_decoded_url(self):
        text = self.scan_result_text.get("1.0", tk.END).strip()
        if text.startswith("http://") or text.startswith("https://"):
            webbrowser.open(text)

    # -------------------------------------------------------------
    # 3. BATCH GENERATOR TAB
    # -------------------------------------------------------------
    def _build_batch_tab(self):
        parent = self.frames["batch"]
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        header = ctk.CTkLabel(parent, text="Batch Parallel QR Generator", font=ctk.CTkFont(size=18, weight="bold"))
        header.grid(row=0, column=0, padx=15, pady=(15, 2), sticky="w")

        sub = ctk.CTkLabel(parent, text="Generate bulk QR codes with multi-core parallel CPU execution.", font=ctk.CTkFont(size=12), text_color="gray")
        sub.grid(row=1, column=0, padx=15, pady=(0, 10), sticky="w")

        self.batch_text = ctk.CTkTextbox(parent, font=("Consolas", 12))
        self.batch_text.grid(row=2, column=0, padx=15, pady=5, sticky="nsew")
        self.batch_text.insert("1.0", "https://antigravity.google\nhttps://github.com\nWi-Fi: Guest Network\nContact: Dietrich")

        opts = ctk.CTkFrame(parent)
        opts.grid(row=3, column=0, padx=15, pady=10, sticky="ew")
        opts.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(opts, text="Output Directory:").grid(row=0, column=0, padx=10, pady=8, sticky="w")
        self.batch_dir_var = ctk.StringVar(value=os.path.abspath("qrcodes"))
        ctk.CTkEntry(opts, textvariable=self.batch_dir_var).grid(row=0, column=1, padx=5, pady=8, sticky="ew")
        ctk.CTkButton(opts, text="Browse...", width=90, command=self._browse_batch_dir).grid(row=0, column=2, padx=10, pady=8)

        self.parallel_var = ctk.BooleanVar(value=True)
        ctk.CTkSwitch(opts, text="Enable Multi-core Parallel Processing", variable=self.parallel_var).grid(row=1, column=0, columnspan=3, padx=10, pady=(2, 8), sticky="w")

        # Bottom Bar
        btn_bar = ctk.CTkFrame(parent, fg_color="transparent")
        btn_bar.grid(row=4, column=0, padx=15, pady=(0, 15), sticky="ew")
        btn_bar.grid_columnconfigure(0, weight=1)

        self.batch_progress = ctk.CTkProgressBar(btn_bar)
        self.batch_progress.set(0)
        self.batch_progress.grid(row=0, column=0, columnspan=2, padx=0, pady=(0, 10), sticky="ew")

        btn_import = ctk.CTkButton(btn_bar, text="📂 Load File...", fg_color="gray40", hover_color="gray30", height=40, command=self._load_batch_file)
        btn_import.grid(row=1, column=0, padx=(0, 5), sticky="ew")

        self.btn_run_batch = ctk.CTkButton(btn_bar, text="🚀 Generate Batch Now", font=ctk.CTkFont(size=14, weight="bold"), height=40, command=self._run_batch)
        self.btn_run_batch.grid(row=1, column=1, padx=(5, 0), sticky="ew")

        self.batch_status_lbl = ctk.CTkLabel(parent, text="", font=ctk.CTkFont(size=12))
        self.batch_status_lbl.grid(row=5, column=0, padx=15, pady=(0, 10), sticky="w")

    def _load_batch_file(self):
        path = filedialog.askopenfilename(
            title="Select Text or CSV file",
            filetypes=[("Text / CSV files", "*.txt *.csv"), ("All files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
            self.batch_text.delete("1.0", tk.END)
            self.batch_text.insert("1.0", content)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file: {e}")

    def _browse_batch_dir(self):
        d = filedialog.askdirectory(title="Select Output Folder")
        if d:
            self.batch_dir_var.set(d)

    def _run_batch(self):
        raw = self.batch_text.get("1.0", tk.END).strip()
        lines = [line.strip() for line in raw.split("\n") if line.strip()]
        if not lines:
            messagebox.showwarning("Warning", "No entries to generate.")
            return

        out_dir = self.batch_dir_var.get().strip() or "qrcodes"
        use_parallel = self.parallel_var.get()

        self.btn_run_batch.configure(state="disabled")
        self.batch_progress.configure(mode="indeterminate")
        self.batch_progress.start()
        self.batch_status_lbl.configure(text=f"Generating {len(lines)} QR codes in progress...")

        def worker():
            start_t = time.time()
            if use_parallel and len(lines) >= 4:
                paths = generate_batch_parallel(lines, output_dir=out_dir)
            else:
                paths = generate_batch(lines, output_dir=out_dir)
            dur = time.time() - start_t

            self.after(0, lambda: self._on_batch_complete(len(paths), out_dir, dur))

        threading.Thread(target=worker, daemon=True).start()

    def _on_batch_complete(self, count: int, folder: str, duration: float):
        self.batch_progress.stop()
        self.batch_progress.configure(mode="determinate")
        self.batch_progress.set(1.0)
        self.btn_run_batch.configure(state="normal")
        self.batch_status_lbl.configure(text=f"Successfully generated {count} QR codes in {duration:.2f}s -> {folder}")
        messagebox.showinfo("Batch Complete", f"Generated {count} QR codes in {duration:.2f}s!\nSaved to: {folder}")
        self._refresh_history_table()

    # -------------------------------------------------------------
    # 4. HISTORY TAB
    # -------------------------------------------------------------
    def _build_history_tab(self):
        parent = self.frames["history"]
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        header = ctk.CTkLabel(parent, text="Activity Logs & History", font=ctk.CTkFont(size=18, weight="bold"))
        header.grid(row=0, column=0, padx=15, pady=(15, 5), sticky="w")

        top_bar = ctk.CTkFrame(parent, fg_color="transparent")
        top_bar.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        top_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(top_bar, text="Filter:").grid(row=0, column=0, padx=(0, 5))
        self.history_search_var = ctk.StringVar()
        self.history_search_var.trace_add("write", lambda *_: self._refresh_history_table())
        search_entry = ctk.CTkEntry(top_bar, textvariable=self.history_search_var, placeholder_text="Search logs...")
        search_entry.grid(row=0, column=1, padx=5, sticky="ew")

        ctk.CTkButton(top_bar, text="🔄 Refresh", width=90, fg_color="gray40", hover_color="gray30", command=self._refresh_history_table).grid(row=0, column=2, padx=4)
        ctk.CTkButton(top_bar, text="📊 Export CSV", width=100, command=self._export_history_csv).grid(row=0, column=3, padx=4)
        ctk.CTkButton(top_bar, text="🗑️ Clear", width=80, fg_color="#C0392B", hover_color="#962D22", command=self._clear_history).grid(row=0, column=4, padx=(4, 0))

        # Styled TTK Treeview container
        tree_container = ctk.CTkFrame(parent)
        tree_container.grid(row=2, column=0, padx=15, pady=(5, 15), sticky="nsew")
        tree_container.grid_columnconfigure(0, weight=1)
        tree_container.grid_rowconfigure(0, weight=1)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        style.configure("Treeview",
                        background="#2b2b2b",
                        foreground="#ffffff",
                        fieldbackground="#2b2b2b",
                        rowheight=28,
                        font=("Segoe UI", 10))
        style.configure("Treeview.Heading",
                        background="#1f1f1f",
                        foreground="#ffffff",
                        relief="flat",
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#1f538d")], foreground=[("selected", "#ffffff")])

        cols = ("Timestamp", "Action", "Type", "Encrypted", "Content Preview")
        self.tree = ttk.Treeview(tree_container, columns=cols, show="headings", selectmode="browse")

        self.tree.heading("Timestamp", text="Timestamp")
        self.tree.heading("Action", text="Action")
        self.tree.heading("Type", text="Type")
        self.tree.heading("Encrypted", text="Encrypted")
        self.tree.heading("Content Preview", text="Content Preview")

        self.tree.column("Timestamp", width=140, anchor="center")
        self.tree.column("Action", width=90, anchor="center")
        self.tree.column("Type", width=90, anchor="center")
        self.tree.column("Encrypted", width=80, anchor="center")
        self.tree.column("Content Preview", width=420, anchor="w")

        tree_scroll = ttk.Scrollbar(tree_container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew", padx=(5, 0), pady=5)
        tree_scroll.grid(row=0, column=1, sticky="ns", padx=(0, 5), pady=5)

        self.tree.bind("<Double-1>", self._on_history_double_click)

    def _refresh_history_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        q = self.history_search_var.get().strip()
        entries = history_manager.get_history(search_query=q)

        for e in entries:
            self.tree.insert("", "end", values=(
                e.get("timestamp", ""),
                e.get("action", "").upper(),
                e.get("content_type", "").upper(),
                "🔒 Yes" if e.get("encrypted") else "No",
                e.get("content", "")
            ))

    def _on_history_double_click(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        vals = self.tree.item(selected[0], "values")
        if vals:
            content = vals[4]
            self.clipboard_clear()
            self.clipboard_append(content)
            messagebox.showinfo("Copied", f"Copied to clipboard:\n\n{content}")

    def _clear_history(self):
        if messagebox.askyesno("Confirm Clear", "Are you sure you want to clear all recorded history?"):
            history_manager.clear_history()
            self._refresh_history_table()

    def _export_history_csv(self):
        path = filedialog.asksaveasfilename(
            title="Export History to CSV",
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv")]
        )
        if path:
            if history_manager.export_history_to_csv(path):
                messagebox.showinfo("Export Successful", f"History exported to:\n{path}")
            else:
                messagebox.showerror("Export Failed", "Could not write CSV file.")

    def _on_close(self):
        self._stop_webcam()
        self.destroy()


def launch_gui():
    app = QRApp()
    app.mainloop()


if __name__ == "__main__":
    launch_gui()
