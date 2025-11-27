import math
import collections
import heapq

class LosslessLogic:
    @staticmethod
    def _finalize_output(decoded_list):
        """Helper to return string if data is chars, or list if data is numbers."""
        if not decoded_list:
            return ""
        # If the first element is a string, assume all are strings and join them
        if isinstance(decoded_list[0], str):
            return "".join(decoded_list)
        # Otherwise return the raw list (e.g., for integers)
        return decoded_list

    @staticmethod
    def calculate_entropy(data):
        if not data:
            return 0
        frequency = collections.Counter(data)
        total_len = len(data)
        entropy = 0
        for count in frequency.values():
            p = count / total_len
            entropy -= p * math.log2(p)
        return entropy

    # --- 1. Run-Length Encoding (RLE) ---
    @staticmethod
    def rle_compress(data):
        if not data:
            return "" if isinstance(data, str) else []
        encoded = []
        count = 1
        for i in range(1, len(data)):
            if data[i] == data[i - 1]:
                count += 1
            else:
                encoded.append((data[i - 1], count))
                count = 1
        encoded.append((data[-1], count))
        return encoded

    @staticmethod
    def rle_decompress(encoded_data):
        decoded = []
        for val, count in encoded_data:
            decoded.extend([val] * count)
        
        return LosslessLogic._finalize_output(decoded)

    @staticmethod
    def rle_bit_length(encoded_data):
        if not encoded_data:
            return 0
            
        max_val = 0
        max_count_val = 0
        
        for char, count in encoded_data:
            if isinstance(char, int):
                c_val = char
            else:
                c_val = ord(char)
                
            if c_val > max_val:
                max_val = c_val
            
            if count > max_count_val:
                max_count_val = count
                
        val_bits = max_val.bit_length()
        if val_bits == 0: val_bits = 8 
        
        count_bits = max_count_val.bit_length()
        if count_bits == 0: count_bits = 1
        
        return (val_bits + count_bits) * len(encoded_data)

    # --- 2. Huffman Coding (Functional Implementation) ---
    @staticmethod
    def huffman_compress(data):
        if not data: return {}, ""
        
        # 1. Build Frequency
        freq = collections.Counter(data)
        
        # 2. Build Heap
        # Structure: [weight, [char, code]]
        heap = [[weight, [char, ""]] for char, weight in freq.items()]
        heapq.heapify(heap)
        
        # 3. Build Codes
        while len(heap) > 1:
            smallest = heapq.heappop(heap)      # Smallest weight
            secsmallest = heapq.heappop(heap)   # Second smallest
            
            # Prepend '0' to all codes in the left branch (smallest)
            # smallest[1:] iterates over the lists of [char, code] associated with this node
            for pair in smallest[1:]:
                pair[1] = "0" + pair[1]
                
            # Prepend '1' to all codes in the right branch (secsmallest)
            for pair in secsmallest[1:]:
                pair[1] = "1" + pair[1]
                
            # Combine into a new node
            # New Weight = w1 + w2
            # New Content = [weight] + list_of_pairs_from_1 + list_of_pairs_from_2
            heapq.heappush(heap, [smallest[0] + secsmallest[0]] + smallest[1:] + secsmallest[1:])
            
        # The heap now contains one element: [total_weight, [char1, code1], [char2, code2]...]
        # Convert the list of pairs into a dictionary
        huff_codes = dict(heap[0][1:])
        
        # 4. Encode Text
        encoded_str = "".join([huff_codes[ch] for ch in data])
        
        return huff_codes, encoded_str

    # --- 3. Golomb Coding ---
    @staticmethod
    def golomb_compress(data, m=None):
        is_text = isinstance(data, str)
        freq = collections.Counter(data)
        
        # Grid Search for Optimal M
        if m is None:
            best_m = 1
            min_total_bits = float('inf')
            
            for candidate_m in range(1, 257):
                current_total_bits = 0
                
                if candidate_m > 1:
                    b = math.ceil(math.log2(candidate_m))
                else:
                    b = 0
                
                limit = (2 ** b) - candidate_m
                
                for item_val, count in freq.items():
                    if is_text:
                        x = ord(item_val)
                    else:
                        x = item_val
                    
                    if x < 0: raise ValueError("Golomb requires non-negative integers")

                    q = x // candidate_m
                    r = x % candidate_m
                    
                    unary_len = q + 1
                    
                    if candidate_m == 1:
                        binary_len = 0
                    elif r < limit:
                        binary_len = b - 1
                    else:
                        binary_len = b
                        
                    current_total_bits += count * (unary_len + binary_len)
                
                if current_total_bits < min_total_bits:
                    min_total_bits = current_total_bits
                    best_m = candidate_m
            
            m = best_m
            
        # Perform actual compression
        encoded_bits = ""
        for item in data:
            if is_text:
                x = ord(item)
            else:
                x = item
            
            if x < 0: raise ValueError("Golomb requires non-negative integers")

            q = x // m
            r = x % m
            
            encoded_bits += "1" * q + "0"
            
            b = math.ceil(math.log2(m)) if m > 1 else 0
            limit = (2 ** b) - m
            
            if m > 1:
                if r < limit:
                    format_str = f"{{0:0{b-1}b}}"
                    encoded_bits += format_str.format(r)
                else:
                    format_str = f"{{0:0{b}b}}"
                    encoded_bits += format_str.format(r + limit)
        
        metadata = {'is_text': is_text}
        return metadata, m, encoded_bits

    @staticmethod
    def golomb_decompress(encoded_bits, m, mapping):
        is_text = mapping.get('is_text', False)
        decoded = []
        
        if m > 1:
            b = math.ceil(math.log2(m))
            limit = (2 ** b) - m
        else:
            b = 0
            limit = 0
        
        idx = 0
        n = len(encoded_bits)
        while idx < n:
            q = 0
            while idx < n and encoded_bits[idx] == '1':
                q += 1
                idx += 1
            idx += 1 
            
            if idx >= n and m > 1: break 
            
            r = 0
            if m > 1:
                if idx + (b-1) > n: break
                
                if b - 1 > 0:
                    temp_r = int(encoded_bits[idx : idx + b - 1], 2)
                    idx += b - 1
                else:
                    temp_r = 0
                
                if temp_r < limit:
                    r = temp_r
                else:
                    if idx >= n: break
                    last_bit = int(encoded_bits[idx])
                    idx += 1
                    val = (temp_r * 2) + last_bit
                    r = val - limit
            
            x = q * m + r
            
            if is_text:
                decoded.append(chr(x))
            else:
                decoded.append(x)
                
        return LosslessLogic._finalize_output(decoded)

    # --- 4. LZW Coding (Updated to Classical Byte-Based) ---
    @staticmethod
    def lzw_compress(data):
        # 1. Prepare Data: Convert text to UTF-8 bytes to treat as standard 0-255 stream
        # This handles emojis/special chars correctly using the standard LZW 0-255 initialization
        if isinstance(data, str):
            data_bytes = data.encode('utf-8')
        else:
            # Assuming list of integers 0-255
            data_bytes = data 
        
        # 2. Initialize Dictionary (0-255)
        # Keys are bytes objects to allow simple concatenation
        dictionary = {bytes([i]): i for i in range(256)}
        
        next_code = 256
        current_seq = b""
        result = []
        
        for byte_val in data_bytes:
            # Convert integer to single-byte bytes object
            next_byte = bytes([byte_val])
            combined = current_seq + next_byte
            
            if combined in dictionary:
                current_seq = combined
            else:
                result.append(dictionary[current_seq])
                # Add new sequence to dictionary
                dictionary[combined] = next_code
                next_code += 1
                current_seq = next_byte
                
        if current_seq:
            result.append(dictionary[current_seq])
            
        # Return Tuple (Indices, None) to maintain compatibility with GUI unpacking
        return result, None

    @staticmethod
    def lzw_decompress(compressed, alphabet=None):
        # alphabet argument is now ignored (Classical LZW rebuilds it)
        if not compressed: return ""
        
        # 1. Initialize Dictionary (0-255)
        # Maps Integer Code -> Bytes Sequence
        dictionary = {i: bytes([i]) for i in range(256)}
        next_code = 256
        
        decoded_bytes = []
        
        # Read first code
        old_code = compressed[0]
        s = dictionary[old_code]
        decoded_bytes.append(s)
        
        # Loop through remaining codes
        for new_code in compressed[1:]:
            if new_code in dictionary:
                entry = dictionary[new_code]
            elif new_code == next_code:
                # Special case: cScSc ... c
                entry = s + s[:1] 
            else:
                raise ValueError(f"Bad compressed code: {new_code}")
            
            decoded_bytes.append(entry)
            
            # Add to dictionary
            dictionary[next_code] = s + entry[:1]
            next_code += 1
            
            s = entry
            
        # 2. Convert bytes back to string
        final_bytes = b"".join(decoded_bytes)
        try:
            return final_bytes.decode('utf-8')
        except UnicodeDecodeError:
            # Fallback for non-text data or if decode fails
            return str(final_bytes)

    @staticmethod
    def lzw_bit_length(compressed_indices):
        if not compressed_indices: return 0
        max_val = max(compressed_indices)
        bits_per_symbol = max_val.bit_length()
        return len(compressed_indices) * bits_per_symbol