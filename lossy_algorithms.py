from PIL import Image

class LossyLogic:
    # --- Lossy: Scalar Uniform Quantization ---
    @staticmethod
    def scalar_quantization(image, levels=4):
        img_data = image.load()
        width, height = image.size
        bin_size = 256 // levels
        
        quantized_image = Image.new("RGB", (width, height))
        q_data = quantized_image.load()

        for y in range(height):
            for x in range(width):
                r, g, b = img_data[x, y]
                
                # Quantize: (Value // BinSize) * BinSize + (BinSize / 2)
                # Adding BinSize/2 centers the reconstruction
                qr = (r // bin_size) * bin_size + (bin_size // 2)
                qg = (g // bin_size) * bin_size + (bin_size // 2)
                qb = (b // bin_size) * bin_size + (bin_size // 2)
                
                # Clamp values 0-255
                qr = min(255, max(0, qr))
                qg = min(255, max(0, qg))
                qb = min(255, max(0, qb))
                
                q_data[x, y] = (int(qr), int(qg), int(qb))
                
        return quantized_image