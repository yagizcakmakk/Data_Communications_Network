import time
import os
import matplotlib.pyplot as plt

class MultiCRCSimulator:
    def __init__(self):
        # Polynomial Definitions (Standard Network Configurations)
        self.poly8 = 0x07        # CRC-8 (ATM / HEC)
        self.poly16 = 0x1021     # CRC-16 (CCITT / XMODEM)
        self.poly32 = 0x04C11DB7 # CRC-32 (IEEE 802.3 Ethernet)

        # Pre-computed Lookup Tables
        self.table8 = []
        self.table16 = []
        self.table32 = []
        self._initialize_all_tables()

    def _initialize_all_tables(self):
        """Generates 256-entry lookup tables for 8-bit, 16-bit, and 32-bit CRCs."""
        for i in range(256):
            # CRC-8 Table Generation
            crc8 = i
            for _ in range(8):
                crc8 = (crc8 << 1) ^ self.poly8 if (crc8 & 0x80) else crc8 << 1
            self.table8.append(crc8 & 0xFF)

            # CRC-16 Table Generation
            crc16 = i << 8
            for _ in range(8):
                crc16 = (crc16 << 1) ^ self.poly16 if (crc16 & 0x8000) else crc16 << 1
            self.table16.append(crc16 & 0xFFFF)

            # CRC-32 Table Generation
            crc32 = i << 24
            for _ in range(8):
                crc32 = (crc32 << 1) ^ self.poly32 if (crc32 & 0x80000000) else crc32 << 1
            self.table32.append(crc32 & 0xFFFFFFFF)

    # ==================== BIT-BY-BIT IMPLEMENTATIONS ====================
    def crc8_bit(self, data: bytes) -> int:
        crc = 0x00
        for byte in data:
            for i in range(8):
                bit = (byte >> (7 - i)) & 1
                crc_msb = (crc >> 7) & 1
                crc = (crc << 1) & 0xFF
                if crc_msb ^ bit:
                    crc ^= self.poly8
        return crc

    def crc16_bit(self, data: bytes) -> int:
        crc = 0x0000
        for byte in data:
            for i in range(8):
                bit = (byte >> (7 - i)) & 1
                crc_msb = (crc >> 15) & 1
                crc = (crc << 1) & 0xFFFF
                if crc_msb ^ bit:
                    crc ^= self.poly16
        return crc

    def crc32_bit(self, data: bytes) -> int:
        crc = 0xFFFFFFFF
        for byte in data:
            for i in range(8):
                bit = (byte >> (7 - i)) & 1
                crc_msb = (crc >> 31) & 1
                crc = (crc << 1) & 0xFFFFFFFF
                if crc_msb ^ bit:
                    crc ^= self.poly32
        return crc ^ 0xFFFFFFFF

    # ==================== LOOKUP TABLE IMPLEMENTATIONS ====================
    def crc8_table(self, data: bytes) -> int:
        crc = 0x00
        for byte in data:
            crc = self.table8[crc ^ byte]
        return crc

    def crc16_table(self, data: bytes) -> int:
        crc = 0x0000
        for byte in data:
            table_index = ((crc >> 8) ^ byte) & 0xFF
            crc = ((crc << 8) ^ self.table16[table_index]) & 0xFFFF
        return crc

    def crc32_table(self, data: bytes) -> int:
        crc = 0xFFFFFFFF
        for byte in data:
            table_index = ((crc >> 24) ^ byte) & 0xFF
            crc = ((crc << 8) ^ self.table32[table_index]) & 0xFFFFFFFF
        return crc ^ 0xFFFFFFFF


if __name__ == "__main__":
    sim = MultiCRCSimulator()
    
    # 1 MB test payload simulating dense network stream traffic
    payload_size = 1024 * 1024
    test_payload = os.urandom(payload_size) 
    
    # Format Input Array Preview (Hex format of first 16 and last 16 bytes)
    input_start = test_payload[:16].hex(' ').upper()
    input_end = test_payload[-16:].hex(' ').upper()
    
    print("=" * 85)
    print(f"INPUT DATA SUMMARY")
    print(f"Total Size  : {payload_size} bytes (1 MB)")
    print(f"Array Start : [ {input_start} ]")
    print(f"Array End   : [ {input_end} ]")
    print("=" * 85)
    
    print(f"{'Algorithm Standard':<20} | {'Implementation':<16} | {'Execution Time (ms)':<22} | {'Output (Hex)':<12}")
    print("=" * 85)

    # Benchmark Configurations
    configs = [
        ("CRC-8 (ATM)", sim.crc8_bit, sim.crc8_table),
        ("CRC-16 (CCITT)", sim.crc16_bit, sim.crc16_table),
        ("CRC-32 (Ethernet)", sim.crc32_bit, sim.crc32_table)
    ]

    # Lists to store metrics for plotting
    labels = []
    bit_times = []
    table_times = []

    for name, bit_func, table_func in configs:
        # Benchmark Bit-by-Bit
        t0 = time.perf_counter()
        res_bit = bit_func(test_payload)
        time_bit = (time.perf_counter() - t0) * 1000

        # Benchmark Lookup Table
        t1 = time.perf_counter()
        res_table = table_func(test_payload)
        time_table = (time.perf_counter() - t1) * 1000

        assert res_bit == res_table, f"Error matching integrity in {name}"

        print(f"{name:<20} | {'Bit-by-Bit':<16} | {time_bit:>18.2f} ms | {hex(res_bit)}")
        print(f"{name:<20} | {'Lookup Table':<16} | {time_table:>18.2f} ms | {hex(res_table)}")
        print("-" * 85)

        # Append data for visualization
        labels.append(name)
        bit_times.append(time_bit)
        table_times.append(time_table)

    # ==================== VISUALIZATION LAYER (MATPLOTLIB) ====================
    print("\n[System Info] Generating performance visualization window...")
    
    # Create side-by-side plots for comprehensive analysis
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle('Empirical Performance Analysis of CRC Topologies (1 MB Payload)', fontsize=14, fontweight='bold')

    x = range(len(labels))
    width = 0.35

    # Plot 1: Execution Time Comparison
    rects1 = ax1.bar([i - width/2 for i in x], bit_times, width, label='Bit-by-Bit', color='#e74c3c')
    rects2 = ax1.bar([i + width/2 for i in x], table_times, width, label='Lookup Table', color='#2ecc71')
    
    ax1.set_ylabel('Execution Time (milliseconds)', fontsize=11)
    ax1.set_title('Latency Comparison (Lower is Better)', fontsize=12, fontweight='semibold')
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.legend()
    ax1.grid(axis='y', linestyle='--', alpha=0.7)

    # Add values on top of bars in Plot 1
    ax1.bar_label(rects1, padding=3, fmt='%.1f ms')
    ax1.bar_label(rects2, padding=3, fmt='%.1f ms')

    # Plot 2: Speedup Factor (How many times faster is Lookup Table)
    speedups = [b / t for b, t in zip(bit_times, table_times)]
    rects3 = ax2.bar(labels, speedups, width=0.4, color='#3498db', edgecolor='#2980b9')
    
    ax2.set_ylabel('Acceleration Factor (Times Faster)', fontsize=11)
    ax2.set_title('Lookup Table Speedup Factor over Bit-by-Bit', fontsize=12, fontweight='semibold')
    ax2.grid(axis='y', linestyle='--', alpha=0.7)
    
    # Add values on top of bars in Plot 2
    ax2.bar_label(rects3, padding=3, fmt='%.1fx')

    plt.tight_layout()
    plt.show()