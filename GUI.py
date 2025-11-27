import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from PIL import Image, ImageTk
import os
import pickle
import sys

# Import logic modules
from lossless_algorithms import LosslessLogic
from lossy_algorithms import LossyLogic

class DataCompressionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Data Compression Project")
        self.root.geometry("950x750")
        
        # State variables
        self.file_path = None
        self.file_content = None
        self.decomp_file_content = None # For decompression
        self.decompressed_text = None
        self.image_path = None
        self.original_image = None
        self.compressed_image = None
        
        # Checkbox variables (Compression)
        self.chk_rle_var = tk.BooleanVar()
        self.chk_huff_var = tk.BooleanVar()
        self.chk_golomb_var = tk.BooleanVar()
        self.chk_lzw_var = tk.BooleanVar()
        
        # Radio variable (Decompression)
        self.decomp_algo_var = tk.StringVar(value="")

        # Styles
        self.style = ttk.Style()
        self.style.configure("Title.TLabel", font=("Helvetica", 24, "bold"))
        self.style.configure("Header.TLabel", font=("Helvetica", 14, "bold"))
        
        self.container = tk.Frame(self.root)
        self.container.pack(fill="both", expand=True)
        
        self.show_home()

    def clear_frame(self):
        for widget in self.container.winfo_children():
            widget.destroy()

    # --- SCREEN: HOME ---
    def show_home(self):
        self.clear_frame()
        
        frame = tk.Frame(self.container)
        frame.place(relx=0.5, rely=0.5, anchor="center")
        
        lbl_title = ttk.Label(frame, text="Data Compression", style="Title.TLabel")
        lbl_title.pack(pady=40)
        
        # Buttons Container
        btn_frame = tk.Frame(frame)
        btn_frame.pack()
        
        btn_lossless = tk.Button(btn_frame, text="Lossless Compression", font=("Arial", 12), 
                                 width=25, height=2, bg="#e1f5fe",
                                 command=self.show_lossless)
        btn_lossless.grid(row=0, column=0, padx=10, pady=10)
        
        btn_decomp = tk.Button(btn_frame, text="Lossless Decompression", font=("Arial", 12),
                               width=25, height=2, bg="#e0f2f1",
                               command=self.show_decompression)
        btn_decomp.grid(row=0, column=1, padx=10, pady=10)
        
        btn_lossy = tk.Button(frame, text="Lossy Compression", font=("Arial", 12), 
                              width=25, height=2, bg="#ffebee",
                              command=self.show_lossy)
        btn_lossy.pack(pady=10)

    # --- SCREEN: LOSSLESS COMPRESSION ---
    def show_lossless(self):
        self.clear_frame()
        self.file_path = None
        self.file_content = None
        
        top_frame = tk.Frame(self.container)
        top_frame.pack(side="top", fill="x", padx=10, pady=10)
        tk.Button(top_frame, text="< Back", command=self.show_home).pack(side="left")
        ttk.Label(top_frame, text="Lossless Compression", style="Header.TLabel").pack(side="left", padx=20)

        main_frame = tk.Frame(self.container)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left: Algorithms
        left_frame = ttk.LabelFrame(main_frame, text="1. Select Algorithms")
        left_frame.place(relx=0.0, rely=0.0, relwidth=0.4, relheight=0.4)
        
        tk.Checkbutton(left_frame, text="Run-Length Encoding (RLE)", variable=self.chk_rle_var, font=("Arial", 11), command=self.check_lossless_ready).pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(left_frame, text="Huffman Coding", variable=self.chk_huff_var, font=("Arial", 11), command=self.check_lossless_ready).pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(left_frame, text="Golomb Coding", variable=self.chk_golomb_var, font=("Arial", 11), command=self.check_lossless_ready).pack(anchor="w", padx=10, pady=5)
        tk.Checkbutton(left_frame, text="LZW Coding", variable=self.chk_lzw_var, font=("Arial", 11), command=self.check_lossless_ready).pack(anchor="w", padx=10, pady=5)

        # Right: Upload
        right_frame = ttk.LabelFrame(main_frame, text="2. Upload Text File")
        right_frame.place(relx=0.45, rely=0.0, relwidth=0.55, relheight=0.4)
        
        self.lbl_file_status = tk.Label(right_frame, text="No file selected", fg="gray")
        self.lbl_file_status.pack(pady=20)
        tk.Button(right_frame, text="Browse File", bg="#cfb940", fg="white", command=self.upload_text_file).pack(pady=5)

        # Bottom: Action & Results
        bottom_frame = tk.Frame(main_frame)
        bottom_frame.place(relx=0.0, rely=0.45, relwidth=1.0, relheight=0.55)
        
        self.btn_compress_lossless = tk.Button(bottom_frame, text="COMPRESS", 
                                              font=("Arial", 12, "bold"), bg="#2196f3", fg="white",
                                              state=tk.DISABLED, command=self.perform_lossless_compression)
        self.btn_compress_lossless.pack(pady=10)
        
        self.results_area = tk.Frame(bottom_frame)
        self.results_area.pack(fill="both", expand=True, pady=10)

    # --- SCREEN: LOSSLESS DECOMPRESSION ---
    def show_decompression(self):
        self.clear_frame()
        self.file_path = None
        self.decomp_file_content = None
        self.decompressed_text = None
        self.decomp_algo_var.set("") # Reset selection

        top_frame = tk.Frame(self.container)
        top_frame.pack(side="top", fill="x", padx=10, pady=10)
        tk.Button(top_frame, text="< Back", command=self.show_home).pack(side="left")
        ttk.Label(top_frame, text="Lossless Decompression", style="Header.TLabel").pack(side="left", padx=20)

        main_frame = tk.Frame(self.container)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        # Left: Algorithm Selection (Radio)
        left_frame = ttk.LabelFrame(main_frame, text="1. Select Algorithm (Pick One)")
        left_frame.place(relx=0.0, rely=0.0, relwidth=0.4, relheight=0.4)
        
        tk.Radiobutton(left_frame, text="Run-Length Encoding (RLE)", variable=self.decomp_algo_var, value="RLE", font=("Arial", 11), command=self.check_decomp_ready).pack(anchor="w", padx=10, pady=5)
        tk.Radiobutton(left_frame, text="Huffman Coding", variable=self.decomp_algo_var, value="Huffman", font=("Arial", 11), command=self.check_decomp_ready).pack(anchor="w", padx=10, pady=5)
        tk.Radiobutton(left_frame, text="Golomb Coding", variable=self.decomp_algo_var, value="Golomb", font=("Arial", 11), command=self.check_decomp_ready).pack(anchor="w", padx=10, pady=5)
        tk.Radiobutton(left_frame, text="LZW Coding", variable=self.decomp_algo_var, value="LZW", font=("Arial", 11), command=self.check_decomp_ready).pack(anchor="w", padx=10, pady=5)

        # Right: Upload
        right_frame = ttk.LabelFrame(main_frame, text="2. Upload Compressed File")
        right_frame.place(relx=0.45, rely=0.0, relwidth=0.55, relheight=0.4)
        
        self.lbl_decomp_file = tk.Label(right_frame, text="No file selected", fg="gray")
        self.lbl_decomp_file.pack(pady=20)
        tk.Button(right_frame, text="Browse File", bg="#cfb940", fg="white", command=self.upload_compressed_file).pack(pady=5)

        # Bottom: Action & Preview
        bottom_frame = tk.Frame(main_frame)
        bottom_frame.place(relx=0.0, rely=0.45, relwidth=1.0, relheight=0.55)

        self.btn_decompress = tk.Button(bottom_frame, text="DECOMPRESS", 
                                        font=("Arial", 12, "bold"), bg="#f44336", fg="white",
                                        state=tk.DISABLED, command=self.perform_decompression)
        self.btn_decompress.pack(pady=10)

        # Preview Area
        preview_frame = ttk.LabelFrame(bottom_frame, text="Preview")
        preview_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.txt_preview = scrolledtext.ScrolledText(preview_frame, height=8, state=tk.DISABLED)
        self.txt_preview.pack(fill="both", expand=True, padx=5, pady=5)
        
        self.btn_download_decomp = tk.Button(preview_frame, text="Download Decompressed Text", bg="#4caf50", fg="white",
                                             state=tk.DISABLED, command=self.save_decompressed_text)
        self.btn_download_decomp.pack(pady=5)

    # --- LOGIC: LOSSLESS COMPRESSION ---
    def upload_text_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")])
        if path:
            self.file_path = path
            self.lbl_file_status.config(text=os.path.basename(path), fg="black")
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    self.file_content = f.read()
                self.check_lossless_ready()
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file: {e}")

    def check_lossless_ready(self):
        any_algo = (self.chk_rle_var.get() or self.chk_huff_var.get() or 
                    self.chk_golomb_var.get() or self.chk_lzw_var.get())
        if any_algo and self.file_path:
            self.btn_compress_lossless.config(state=tk.NORMAL)
        else:
            self.btn_compress_lossless.config(state=tk.DISABLED)

    def perform_lossless_compression(self):
        data = self.file_content
        original_bits = len(data) * 8
        if original_bits == 0: return
        entropy = LosslessLogic.calculate_entropy(data)
        
        for widget in self.results_area.winfo_children():
            widget.destroy()
            
        header_font = ("Arial", 11, "bold")
        headers = ["Algorithm", "CR", "Efficiency (%)", "Avg Len (bits)", "Action"]
        
        for col_idx, text in enumerate(headers):
            lbl = tk.Label(self.results_area, text=text, font=header_font, relief="groove", padx=10, pady=5, bg="#eeeeee")
            lbl.grid(row=0, column=col_idx, sticky="nsew")
            self.results_area.columnconfigure(col_idx, weight=1)

        row_idx = 1
        
        def add_row(name, ratio, eff, avg, dl_cmd):
            tk.Label(self.results_area, text=name, relief="sunken", padx=5, pady=5).grid(row=row_idx, column=0, sticky="nsew")
            tk.Label(self.results_area, text=f"{ratio:.2f}", relief="sunken", padx=5, pady=5).grid(row=row_idx, column=1, sticky="nsew")
            tk.Label(self.results_area, text=f"{eff:.2f}%", relief="sunken", padx=5, pady=5).grid(row=row_idx, column=2, sticky="nsew")
            tk.Label(self.results_area, text=f"{avg:.2f}", relief="sunken", padx=5, pady=5).grid(row=row_idx, column=3, sticky="nsew")
            
            f = tk.Frame(self.results_area, relief="sunken", borderwidth=1)
            f.grid(row=row_idx, column=4, sticky="nsew")
            tk.Button(f, text="Download", command=dl_cmd, bg="#4caf50", fg="white").pack(pady=2)

        # 1. RLE
        if self.chk_rle_var.get():
            encoded = LosslessLogic.rle_compress(data)
            comp_bits = LosslessLogic.rle_bit_length(encoded)
            ratio = original_bits / comp_bits if comp_bits > 0 else 0
            avg_len = comp_bits / len(data)
            eff = (entropy / avg_len * 100) if avg_len > 0 else 0
            
            def save_rle():
                f = filedialog.asksaveasfilename(defaultextension=".rle", filetypes=[("RLE Data", "*.rle")])
                if f:
                    with open(f, 'wb') as outfile:
                        pickle.dump(encoded, outfile)
            add_row("RLE", ratio, eff, avg_len, save_rle)
            row_idx += 1

        # 2. Huffman
        if self.chk_huff_var.get():
            tree, code_str = LosslessLogic.huffman_compress(data)
            comp_bits = len(code_str)
            overhead = len(pickle.dumps(tree)) * 8 
            total_bits = comp_bits + overhead
            
            ratio = original_bits / total_bits if total_bits > 0 else 0
            avg_len = total_bits / len(data)
            eff = (entropy / avg_len * 100) if avg_len > 0 else 0
            
            def save_huff():
                f = filedialog.asksaveasfilename(defaultextension=".huff", filetypes=[("Huffman Data", "*.huff")])
                if f:
                    with open(f, 'wb') as outfile:
                        pickle.dump({"tree": tree, "data": code_str}, outfile)
            add_row("Huffman", ratio, eff, avg_len, save_huff)
            row_idx += 1

        # 3. Golomb
        if self.chk_golomb_var.get():
            mapping, m, code_str = LosslessLogic.golomb_compress(data)
            comp_bits = len(code_str)
            overhead = len(pickle.dumps(mapping)) * 8
            total_bits = comp_bits + overhead
            
            ratio = original_bits / total_bits if total_bits > 0 else 0
            avg_len = total_bits / len(data)
            eff = (entropy / avg_len * 100) if avg_len > 0 else 0
            
            def save_golomb():
                f = filedialog.asksaveasfilename(defaultextension=".gol", filetypes=[("Golomb Data", "*.gol")])
                if f:
                    with open(f, 'wb') as outfile:
                        pickle.dump({"m": m, "map": mapping, "data": code_str}, outfile)
            add_row("Golomb", ratio, eff, avg_len, save_golomb)
            row_idx += 1

        # 4. LZW
        if self.chk_lzw_var.get():
            indices, alphabet = LosslessLogic.lzw_compress(data)
            comp_bits = LosslessLogic.lzw_bit_length(indices)
            
            ratio = original_bits / comp_bits if comp_bits > 0 else 0
            avg_len = comp_bits / len(data)
            eff = (entropy / avg_len * 100) if avg_len > 0 else 0
            
            def save_lzw():
                f = filedialog.asksaveasfilename(defaultextension=".lzw", filetypes=[("LZW Data", "*.lzw")])
                if f:
                    with open(f, 'wb') as outfile:
                        # Modified: Save alphabet for decompression!
                        pickle.dump({"indices": indices, "alphabet": alphabet}, outfile)
            add_row("LZW", ratio, eff, avg_len, save_lzw)
            row_idx += 1

    # --- LOGIC: LOSSLESS DECOMPRESSION ---
    def upload_compressed_file(self):
        # Allow relevant extensions
        ftypes = [("Compressed Files", "*.rle *.huff *.gol *.lzw"), ("All Files", "*.*")]
        path = filedialog.askopenfilename(filetypes=ftypes)
        if path:
            self.file_path = path
            self.lbl_decomp_file.config(text=os.path.basename(path), fg="black")
            try:
                with open(path, 'rb') as f:
                    self.decomp_file_content = pickle.load(f)
                self.check_decomp_ready()
            except Exception as e:
                messagebox.showerror("Error", f"Could not load compressed file: {e}")
                self.file_path = None

    def check_decomp_ready(self):
        if self.decomp_algo_var.get() and self.file_path:
            self.btn_decompress.config(state=tk.NORMAL)
        else:
            self.btn_decompress.config(state=tk.DISABLED)

    def perform_decompression(self):
        algo = self.decomp_algo_var.get()
        data = self.decomp_file_content
        text = ""
        
        try:
            if algo == "RLE":
                # Expecting list of tuples
                text = LosslessLogic.rle_decompress(data)
            
            elif algo == "Huffman":
                # Expecting dict {"tree": node, "data": str}
                if isinstance(data, dict) and "tree" in data and "data" in data:
                    text = LosslessLogic.huffman_decompress(data["data"], data["tree"])
                else:
                    raise ValueError("Invalid file format for Huffman.")

            elif algo == "Golomb":
                # Expecting dict {"m": int, "map": dict, "data": str}
                if isinstance(data, dict) and "m" in data and "map" in data and "data" in data:
                    text = LosslessLogic.golomb_decompress(data["data"], data["m"], data["map"])
                else:
                    raise ValueError("Invalid file format for Golomb.")

            elif algo == "LZW":
                # Expecting dict {"indices": list, "alphabet": list} OR just list (backward compat check)
                if isinstance(data, list):
                    # Old format crash prevention (though not supported fully)
                    raise ValueError("Old LZW file format detected. Please re-compress using this version.")
                elif isinstance(data, dict) and "indices" in data and "alphabet" in data:
                    text = LosslessLogic.lzw_decompress(data["indices"], data["alphabet"])
                else:
                    raise ValueError("Invalid file format for LZW.")
            
            self.decompressed_text = text
            
            # Show Preview
            self.txt_preview.config(state=tk.NORMAL)
            self.txt_preview.delete(1.0, tk.END)
            self.txt_preview.insert(tk.END, text[:2000] + ("\n...[Truncated]" if len(text) > 2000 else ""))
            self.txt_preview.config(state=tk.DISABLED)
            
            self.btn_download_decomp.config(state=tk.NORMAL)
            
        except Exception as e:
            messagebox.showerror("Decompression Error", f"Failed to decompress: {e}")

    def save_decompressed_text(self):
        if self.decompressed_text:
            f = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text File", "*.txt")])
            if f:
                with open(f, 'w', encoding='utf-8') as outfile:
                    outfile.write(self.decompressed_text)

    # --- LOGIC: LOSSY ---
    def show_lossy(self):
        self.clear_frame()
        self.image_path = None
        self.original_image = None
        self.compressed_image = None
        
        top_frame = tk.Frame(self.container)
        top_frame.pack(side="top", fill="x", padx=10, pady=10)
        tk.Button(top_frame, text="< Back", command=self.show_home).pack(side="left")
        ttk.Label(top_frame, text="Lossy Compression (Quantization)", style="Header.TLabel").pack(side="left", padx=20)

        content_frame = tk.Frame(self.container)
        content_frame.pack(fill="both", expand=True, padx=20)

        upload_frame = tk.Frame(content_frame)
        upload_frame.pack(pady=10)
        
        tk.Button(upload_frame, text="Upload Image (JPEG/PNG)", bg="#cfb940", fg="white", command=self.upload_image).pack(side="left", padx=10)
        self.lbl_img_name = tk.Label(upload_frame, text="No image selected", fg="gray")
        self.lbl_img_name.pack(side="left")

        self.btn_compress_lossy = tk.Button(content_frame, text="COMPRESS (Scalar Quantization)", 
                                           bg="#2196f3", fg="white", font=("Arial", 12, "bold"),
                                           state=tk.DISABLED, command=self.perform_lossy_compression)
        self.btn_compress_lossy.pack(pady=10)
        
        self.vis_frame = tk.Frame(content_frame)
        self.vis_frame.pack(fill="both", expand=True, pady=10)
        
        self.panel_orig = tk.Label(self.vis_frame, text="Original Image", bg="#eee")
        self.panel_orig.place(relx=0.0, rely=0.0, relwidth=0.48, relheight=0.8)
        
        self.panel_comp = tk.Label(self.vis_frame, text="Compressed (Quantized) Image", bg="#eee")
        self.panel_comp.place(relx=0.52, rely=0.0, relwidth=0.48, relheight=0.8)
        
        self.dl_frame = tk.Frame(self.vis_frame)
        self.dl_frame.place(relx=0.52, rely=0.85, relwidth=0.48, height=40)
        self.btn_dl_lossy = tk.Button(self.dl_frame, text="Download Result", bg="#4caf50", fg="white", state=tk.DISABLED, command=self.save_lossy)
        self.btn_dl_lossy.pack()

    def upload_image(self):
        path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.image_path = path
            self.lbl_img_name.config(text=os.path.basename(path), fg="black")
            
            img = Image.open(path)
            display_img = img.copy()
            display_img.thumbnail((400, 350))
            self.tk_orig = ImageTk.PhotoImage(display_img)
            self.panel_orig.config(image=self.tk_orig, text="")
            self.original_image = img 
            
            self.btn_compress_lossy.config(state=tk.NORMAL)
            self.panel_comp.config(image="", text="Compressed (Quantized) Image")
            self.btn_dl_lossy.config(state=tk.DISABLED)

    def perform_lossy_compression(self):
        if not self.original_image: return
        self.compressed_image = LossyLogic.scalar_quantization(self.original_image, levels=8)
        
        display_img = self.compressed_image.copy()
        display_img.thumbnail((400, 350))
        self.tk_comp = ImageTk.PhotoImage(display_img)
        self.panel_comp.config(image=self.tk_comp, text="")
        
        self.btn_dl_lossy.config(state=tk.NORMAL)
        
    def save_lossy(self):
        if self.compressed_image:
            f = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG Image", "*.png"), ("JPEG Image", "*.jpg")])
            if f:
                self.compressed_image.save(f)


if __name__ == "__main__":
    root = tk.Tk()
    app = DataCompressionApp(root)
    root.mainloop()