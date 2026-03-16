import serial
import time
import random

def get_hamming_parity(d8):
    d = [(d8 >> i) & 1 for i in range(8)]
    # P1, P2, P4, P8 theo quy tắc Hamming(12,8)
    p1 = d[0] ^ d[1] ^ d[3] ^ d[4] ^ d[6]
    p2 = d[0] ^ d[2] ^ d[3] ^ d[5] ^ d[6]
    p4 = d[1] ^ d[2] ^ d[3] ^ d[7]
    p8 = d[4] ^ d[5] ^ d[6] ^ d[7]
    return (p8 << 3) | (p4 << 2) | (p2 << 1) | p1

try:
    ser = serial.Serial('COM1', 115200, timeout=1)
    print("=== UART TRANSMITTER: HIEN THI CHI TIET BIT DE GIAI MA ===")

    while True:
        user_input = input("\nNhap chuoi: ")
        if user_input.lower() == 'exit': break
        if not user_input: continue

        error_idx = random.randint(0, len(user_input) - 1)
        print(f"--> Chuoi: '{user_input}' | Loi tai ky tu thu: {error_idx + 1}")

        for i, char in enumerate(user_input):
            ascii_val = ord(char)
            parity = get_hamming_parity(ascii_val)
            full_packet = (parity << 8) | ascii_val
            
            # Logic đảo bit
            if i == error_idx:
                err_pos = random.randint(0, 11)
                corrupted = full_packet ^ (1 << err_pos)
                status = f" [!] LOI (Bit {err_pos})"
            else:
                corrupted = full_packet
                status = " [v] SACH"

            # Tách byte
            h_byte = (corrupted >> 8) & 0x0F
            l_byte = corrupted & 0xFF
            
            # HIỂN THỊ CHI TIẾT
            print(f"'{char}'{status}:")
            print(f"   - Byte High (4-bit Parity): {hex(h_byte)} | Bin: {bin(h_byte)[2:].zfill(4)}")
            print(f"   - Byte Low  (8-bit Data)  : {hex(l_byte)} | Bin: {bin(l_byte)[2:].zfill(8)}")
            
            ser.write(bytes([h_byte, l_byte]))
            time.sleep(0.02)

    ser.close()
except Exception as e:
    print(f"Loi: {e}")