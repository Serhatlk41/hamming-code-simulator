import customtkinter as ctk
from tkinter import messagebox

# =========================
# COLOR CONSTANTS
# =========================
PARITY_COLOR = "#1F6AA5"
DATA_COLOR = "#4A4A4A"
ERROR_COLOR = "#C62828"
CORRECTED_COLOR = "#00E676"

HOVER_PARITY = "#144870"
HOVER_DATA = "#333333"
HOVER_ERROR = "#B71C1C"
CORRECTED_HOVER = "#00C853"

# =========================
# HAMMING CODE LOGIC
# =========================
class HammingCodec:

    @staticmethod
    def calculate_parity_count(m):
        p = 0
        while (2 ** p) < (m + p + 1):
            p += 1
        return p

    @staticmethod
    def is_parity_position(pos):
        return (pos & (pos - 1)) == 0

    @staticmethod
    def encode(data_str):
        m = len(data_str)
        p = HammingCodec.calculate_parity_count(m)
        n = m + p

        hamming_code = [0] * (n + 1)
        k = 0

        for i in range(1, n + 1):
            if HammingCodec.is_parity_position(i):
                continue
            hamming_code[i] = int(data_str[k])
            k += 1

        # Calculate parity bits
        for j in range(p):
            parity_pos = 2 ** j
            parity_val = 0
            for i in range(1, n + 1):
                if i & parity_pos:
                    parity_val ^= hamming_code[i]
            hamming_code[parity_pos] = parity_val

        return hamming_code[1:], p, n

    @staticmethod
    def decode(memory_bits, p, n):
        syndrome = 0
        read_code = [0] + memory_bits
        failed_parities = []

        for j in range(p):
            parity_pos = 2 ** j
            parity_val = 0
            for i in range(1, n + 1):
                if i & parity_pos:
                    parity_val ^= read_code[i]

            if parity_val != 0:
                failed_parities.append(parity_pos)
                syndrome |= parity_pos

        return syndrome, failed_parities


# =========================
# MAIN APPLICATION
# =========================
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class HammingSimulatorUI(ctk.CTk):

    def __init__(self):
        super().__init__()
        self.title("Hamming Code Simulator")
        self.geometry("1050x820")
        self.minsize(950, 750)
        self.grid_columnconfigure(0, weight=1)

        # State variables
        self.original_data = ""
        self.encoded_bits = []
        self.memory_bits = []
        self.bit_buttons = []
        self.bit_labels = []

        self.corrected_index = -1
        self.corrupted_index = -1
        self.p_count = 0
        self.n_count = 0

        self.setup_ui()

    def setup_ui(self):
        self.lbl_title = ctk.CTkLabel(
            self,
            text="HAMMING ERROR-CORRECTING CODE SIMULATOR",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold")
        )
        self.lbl_title.grid(row=0, column=0, padx=20, pady=(20, 10))

        # --- INPUT SECTION ---
        self.frame_input = ctk.CTkFrame(self, corner_radius=10)
        self.frame_input.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        self.frame_input.grid_columnconfigure(1, weight=1)

        lbl_input = ctk.CTkLabel(self.frame_input, text="1. Data In (Binary Data):", font=ctk.CTkFont(weight="bold"))
        lbl_input.grid(row=0, column=0, padx=15, pady=15, sticky="w")

        self.entry_data = ctk.CTkEntry(
            self.frame_input,
            placeholder_text="e.g., 10110011 (8, 16, or 32 bits)",
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_data.grid(row=0, column=1, padx=15, pady=15, sticky="ew")

        btn_generate = ctk.CTkButton(
            self.frame_input,
            text="Write to Memory (Encode)",
            command=self.process_input,
            fg_color="#2E7D32",
            hover_color="#1B5E20"
        )
        btn_generate.grid(row=0, column=2, padx=15, pady=15)

        # --- MEMORY SECTION ---
        self.frame_memory = ctk.CTkFrame(self, corner_radius=10)
        self.frame_memory.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")

        lbl_mem_title = ctk.CTkLabel(self.frame_memory, text="2. Memory (Click bits to inject errors)", font=ctk.CTkFont(weight="bold"))
        lbl_mem_title.pack(pady=(15, 5))

        self.memory_display_frame = ctk.CTkFrame(self.frame_memory, fg_color="transparent")
        self.memory_display_frame.pack(
            pady=10,
            padx=10,
            expand=True
        )

        self.lbl_mem_info = ctk.CTkLabel(self.frame_memory, text="Waiting...", text_color="gray", font=ctk.CTkFont(size=12))
        self.lbl_mem_info.pack(pady=(0, 5))

        self.btn_reset = ctk.CTkButton(
            self.frame_memory,
            text="🔄 Reset Memory to Original",
            command=self.reset_memory,
            fg_color="#F57C00",
            hover_color="#EF6C00",
            height=28,
            state="disabled"
        )
        self.btn_reset.pack(pady=(0, 15))

        # --- COMPARE BUTTON ---
        self.btn_check = ctk.CTkButton(
            self,
            text="⚡ Compare (Calculate Syndrome & Correct)",
            command=self.check_and_correct,
            height=40,
            font=ctk.CTkFont(weight="bold", size=14)
        )
        self.btn_check.grid(row=3, column=0, padx=20, pady=10, sticky="ew")

        # --- OUTPUT SECTION ---
        self.frame_output = ctk.CTkFrame(self, corner_radius=10)
        self.frame_output.grid(row=4, column=0, padx=20, pady=(10, 20), sticky="nsew")

        lbl_out_title = ctk.CTkLabel(self.frame_output, text="3. Output Analysis", font=ctk.CTkFont(weight="bold"))
        lbl_out_title.pack(anchor="w", padx=15, pady=(10, 5))

        font_mono = ctk.CTkFont(family="Consolas", size=14)

        self.lbl_explanation = ctk.CTkLabel(
            self.frame_output,
            text="",
            font=ctk.CTkFont(size=14, slant="italic"),
            text_color="#B0BEC5",
            justify="left"
        )
        self.lbl_explanation.pack(anchor="w", padx=20, pady=(0, 15))

        self.lbl_syndrome = ctk.CTkLabel(self.frame_output, text="Syndrome Value: -", font=font_mono)
        self.lbl_syndrome.pack(anchor="w", padx=20, pady=2)

        self.lbl_error_signal = ctk.CTkLabel(self.frame_output, text="Error Status: -", font=font_mono)
        self.lbl_error_signal.pack(anchor="w", padx=20, pady=2)

        self.lbl_corrected_memory = ctk.CTkLabel(self.frame_output, text="Corrected Memory: -", font=font_mono)
        self.lbl_corrected_memory.pack(anchor="w", padx=20, pady=2)

        self.lbl_data_out = ctk.CTkLabel(
            self.frame_output,
            text="Data Out: -",
            font=ctk.CTkFont(family="Consolas", size=16, weight="bold"),
            text_color=CORRECTED_COLOR
        )
        self.lbl_data_out.pack(anchor="w", padx=20, pady=(10, 15))

    def process_input(self):
        data = self.entry_data.get().strip()

        if not data:
            messagebox.showerror("Error", "Data input cannot be empty.")
            return
        if not all(c in '01' for c in data):
            messagebox.showerror("Error", "Please enter only 0s and 1s.")
            return
        if len(data) not in [8, 16, 32]:
            messagebox.showerror("Error", f"Data length must be 8, 16, or 32 bits.\n(Current: {len(data)})")
            return

        self.original_data = data
        self.encoded_bits, self.p_count, self.n_count = HammingCodec.encode(data)
        self.memory_bits = list(self.encoded_bits)

        self.corrected_index = -1
        self.corrupted_index = -1

        self.btn_reset.configure(state="normal")
        self.render_memory(force_rebuild=True)

        for btn in self.bit_buttons:
            btn.configure(state="normal")
        
        self.btn_check.configure(state="normal")

        self.clear_outputs()

    def reset_memory(self):
        if not self.encoded_bits:
            return

        self.memory_bits = list(self.encoded_bits)
        self.corrected_index = -1
        self.corrupted_index = -1

        self.render_memory(force_rebuild=False)

        for btn in self.bit_buttons:
            btn.configure(state="normal")
        
        self.btn_check.configure(state="normal")

        self.clear_outputs()

    def clear_outputs(self):
        self.corrected_index = -1
        self.lbl_explanation.configure(text="")
        self.lbl_syndrome.configure(text="Syndrome Value: -")
        self.lbl_error_signal.configure(text="Error Status: -", text_color="white")
        self.lbl_corrected_memory.configure(text="Corrected Memory: -")
        self.lbl_data_out.configure(text="Data Out (Extracted Data): -")
        self.refresh_all_buttons()

    def render_memory(self, force_rebuild=False):
        if force_rebuild or len(self.bit_buttons) != len(self.memory_bits):
            for widget in self.memory_display_frame.winfo_children():
                widget.destroy()

            self.bit_buttons.clear()
            self.bit_labels.clear()

            # 32 BIT EKRAN TAŞMASINI ENGELLEYEN GÜNCELLEME (Grid Wrapping)
            for i, bit in enumerate(self.memory_bits):
                pos = i + 1
                
                # Her 16 bitte bir alt satıra geçmek için matematik
                row_offset = (i // 16) * 2 
                col_idx = i % 16

                lbl = ctk.CTkLabel(self.memory_display_frame, text=str(pos), font=ctk.CTkFont(size=10))
                lbl.grid(row=row_offset, column=col_idx, padx=3, pady=(10 if row_offset > 0 else 2, 2))
                self.bit_labels.append(lbl)

                btn = ctk.CTkButton(
                    self.memory_display_frame,
                    width=35,
                    height=35,
                    font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
                    command=lambda idx=i: self.flip_bit(idx)
                )
                btn.grid(row=row_offset + 1, column=col_idx, padx=3, pady=5)
                self.bit_buttons.append(btn)

        self.refresh_all_buttons()
        self.lbl_mem_info.configure(text="(Blue: Parity Bits | Grey: Data Bits)")

    def update_button_style(self, idx):
        btn = self.bit_buttons[idx]
        current_val = self.memory_bits[idx]
        pos = idx + 1
        is_parity = HammingCodec.is_parity_position(pos)

        btn.configure(text=str(current_val))

        if self.corrected_index == idx:
            btn.configure(fg_color=CORRECTED_COLOR, hover_color=CORRECTED_HOVER, text_color="black")
        elif current_val != self.encoded_bits[idx]:
            btn.configure(fg_color=ERROR_COLOR, hover_color=HOVER_ERROR, text_color="white")
        else:
            color = PARITY_COLOR if is_parity else DATA_COLOR
            hover = HOVER_PARITY if is_parity else HOVER_DATA
            btn.configure(fg_color=color, hover_color=hover, text_color="white")

    def refresh_all_buttons(self):
        for i in range(len(self.memory_bits)):
            self.update_button_style(i)

    def flip_bit(self, idx):
        if self.corrupted_index != -1 and self.corrupted_index != idx:
            messagebox.showwarning(
                "Restriction",
                "Only one bit can be corrupted at a time.\n\n"
                "Please restore the red bit first."
            )
            return

        self.memory_bits[idx] ^= 1

        if self.memory_bits[idx] != self.encoded_bits[idx]:
            self.corrupted_index = idx
        else:
            self.corrupted_index = -1

        self.corrected_index = -1
        self.update_button_style(idx)
        self.clear_outputs()

    # ==========================================
    # ANIMATION AND CORRECTION LOGIC
    # ==========================================
    def check_and_correct(self):
        """Bu fonksiyon butona basılınca tetiklenir ve animasyonu başlatır."""
        if not self.memory_bits:
            messagebox.showwarning("Warning", "You must enter data first.")
            return

        self.btn_check.configure(state="disabled")
        
        # Animasyon esnasında bitlerin değiştirilmesini engelle
        for btn in self.bit_buttons:
            btn.configure(state="disabled")

        self.lbl_explanation.configure(
            text="Starting step-by-step parity verification...",
            text_color="#90CAF9"
        )

        self.animate_parity_check()

    def animate_parity_check(self, j=0, syndrome=0, failed_parities=None, temp_read=None):
        """Parity bitlerini tek tek vurgulayarak görsel şölen sunar."""
        if failed_parities is None:
            failed_parities = []
        if temp_read is None:
            temp_read = [0] + self.memory_bits

        parity_pos = 2 ** j

        # Tüm parity'ler kontrol edildiyse bitir
        if parity_pos > self.n_count:
            self.after(400, lambda: self.finish_correction(syndrome, failed_parities))
            return

        # Parity hesapla
        parity_val = 0
        for i in range(1, self.n_count + 1):
            if i & parity_pos:
                parity_val ^= temp_read[i]

        # UI highlight (parity bit vurgula)
        self.bit_buttons[parity_pos - 1].configure(
            fg_color="#FFD54F",  # sarı highlight
            text_color="black"
        )

        # UI açıklama
        self.lbl_explanation.configure(
            text=f"Checking Parity P{parity_pos}...\nComputed XOR = {parity_val}",
            text_color="#FFD54F"
        )

        # failed parity log
        if parity_val != 0:
            failed_parities.append(parity_pos)
            syndrome |= parity_pos

        def next_step():
            # eski rengi geri yükle
            self.update_button_style(parity_pos - 1)
            # bir sonraki adıma geç
            self.animate_parity_check(j + 1, syndrome, failed_parities, temp_read)

        # 700ms bekle ve sonraki parity'e geç
        self.after(700, next_step)

    def finish_correction(self, syndrome, failed_parities):
        """Animasyon bittiğinde nihai sonucu ekrana basar ve gerekiyorsa düzeltir."""
        syndrome_bin = format(syndrome, f'0{self.p_count}b')

        self.lbl_syndrome.configure(
            text=f"Syndrome Value: {syndrome} (Binary: {syndrome_bin})"
        )

        corrected_bits = list(self.memory_bits)
        self.corrected_index = -1

        if syndrome == 0:
            explanation_text = (
                "✅ Mathematical Balance: Perfect.\n"
                "All parity equations passed XOR verification.\n"
                "Result: Memory is error-free."
            )
            self.lbl_explanation.configure(text=explanation_text, text_color="#A5D6A7")
            self.lbl_error_signal.configure(text="Error Status: NO ERROR.", text_color=CORRECTED_COLOR)
        else:
            failed_str = " & ".join([f"P{p}" for p in failed_parities])
            math_str = " + ".join(map(str, failed_parities))

            explanation_text = (
                "❌ Mathematical Balance Disrupted!\n"
                f"Parity bits {failed_str} failed XOR verification.\n"
                f"Algorithm Calculation: {math_str} = {syndrome}"
            )
            self.lbl_explanation.configure(text=explanation_text, text_color="#FFCC80")
            self.lbl_error_signal.configure(text=f"Error Status: Error located at bit {syndrome}", text_color="#FFB300")

            err_idx = syndrome - 1
            corrected_bits[err_idx] ^= 1
            self.corrected_index = err_idx
            
            # Düzeltilen dizilim ana belleğe aktarılıyor
            self.memory_bits = list(corrected_bits)
            self.refresh_all_buttons()

        corr_str = "".join(map(str, corrected_bits))
        self.lbl_corrected_memory.configure(text=f"Corrected Memory: {corr_str}")

        data_out = "".join(
            str(corrected_bits[i - 1])
            for i in range(1, self.n_count + 1)
            if not HammingCodec.is_parity_position(i)
        )
        self.lbl_data_out.configure(text=f"Data Out: {data_out}")

        # İşlem bittikten sonra butonların kilitli kalmasını sağlama
        for btn in self.bit_buttons:
            btn.configure(state="disabled")

if __name__ == "__main__":
    app = HammingSimulatorUI()
    app.mainloop()