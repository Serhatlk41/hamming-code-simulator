# 🧠 Hamming Code Simulator (Python + CustomTkinter)

A visual educational simulator for understanding **Hamming Error-Correcting Code (SEC - Single Error Correction)** using a modern GUI built with Python and CustomTkinter.

---

## 🎯 Features

- 🔢 Encode binary data using Hamming Code
- 🧮 Automatic parity bit calculation
- ⚡ Step-by-step error detection (syndrome calculation)
- 🔧 Single-bit error correction
- 🎨 Interactive GUI with color-coded memory bits
- 🖱️ Click-to-inject error simulation
- 🔄 Reset functionality
- 📊 Live output analysis

---

## 🧠 How It Works

1. Input binary data (8, 16, or 32 bits)
2. System inserts parity bits automatically
3. Data is stored in simulated memory
4. User can inject a single-bit error
5. Syndrome is calculated using XOR parity checks
6. Error location is detected and corrected

---

## 🖥️ Technologies Used

- Python 3
- CustomTkinter (modern GUI)
- Tkinter messagebox
- Hamming Code algorithm (SEC)

---

## 📸 UI Overview

- 🟦 Blue → Parity bits  
- ⚫ Gray → Data bits  
- 🔴 Red → Error detected bits  
- 🟢 Green → Corrected bits  

---

## 🚀 How to Run

### 1. Install dependencies
```bash
pip install customtkinter