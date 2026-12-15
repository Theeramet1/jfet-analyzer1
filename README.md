# N-Channel JFET Self-Bias & Transfer Analyzer (`jfet-analyzer`)

เครื่องมือ CLI ภาษา Python สำหรับวิเคราะห์ **DC Transfer Characteristic** และ **DC Self-Bias Q-Point** ของทรานซิสเตอร์ **N-channel JFET** ตามแบบจำลอง Shockley (ENG29 2121 · Lab 05)

## คุณสมบัติหลัก
* **โหมด 1 — Transfer Characteristic (`src/jfet_model.py`):**
  * คำนวณ $I_D = I_{DSS}(1 - V_{GS}/V_P)^2$ ในช่วง $V_P \le V_{GS} \le 0\text{ V}$ และจัดการย่าน Cutoff ($V_{GS} \le V_P \Rightarrow I_D = 0\text{ mA}$)
  * สร้างตารางจุดตัวอย่างและบันทึกกราฟ $I_D\text{ (mA)}$ vs $V_{GS}\text{ (V)}$ ที่ `outputs/transfer_curve.png`
* **โหมด 2 — Self-Bias Q-Point Analysis (`src/self_bias.py`):**
  * แก้สมการร่วมกับ $V_{GS} = -I_D R_S$ และคัดเลือกรากทางฟิสิกส์ที่อยู่ในช่วง $V_P \le V_{GSQ} \le 0$
  * คำนวณ $I_{DQ}, V_{GSQ}, V_S, V_D, V_{DSQ}$ และตรวจสอบย่าน Saturation ($V_{DSQ} \ge V_{GSQ} - V_P$)
  * แสดง `WARNING: Model not applicable` พร้อมเครื่องหมายเตือนสีแดงบนกราฟ `outputs/self_bias_qpoint.png` เมื่อวงจรหลุดจากย่าน Saturation
* **การตรวจสอบหน่วยและขอบเขต (`src/validation.py`):**
  * ใช้ระบบหน่วย `mA`, `kΩ`, `V` สอดคล้องกันทั้งระบบ ($\text{mA} \times \text{k}\Omega = \text{V}$)
  * ปฏิเสธค่าผิดเงื่อนไข ($I_{DSS} \le 0$, $V_P \ge 0$, $V_{GS} > 0$, $V_{DD} \le 0$, $R_D < 0$, $R_S \le 0$)

---

## การติดตั้งและรันโปรแกรม

### ความต้องการของระบบ
* Python 3.10+
* `matplotlib`

### ติดตั้งแพ็กเกจ
```powershell
python -m pip install matplotlib
```

### คำสั่งรันโปรแกรม
* **โหมด CLI (Terminal):**
```powershell
python main.py
```
* **โหมด Web UI (เปิดหน้าเว็บที่ `http://127.0.0.1:8000`):**
```powershell
python web_app.py
```
*(หรือเลือกเมนู `3` หลังรัน `python main.py`)*

---

## ตัวอย่าง Input / Output

### ตัวอย่างโหมด 1 (Transfer Curve & Single-point Check)
```text
Select mode [1/2]: 1
Enter IDSS (mA, > 0): 8
Enter VP (V, < 0): -4
Enter VGS (V, <= 0) for single-point check [Enter to skip]: -2

Single-Point Evaluation:
  VGS    = -2.0000 V
  ID     = 2.0000 mA
  Status = Active / Shockley

Saved transfer curve plot to: outputs\transfer_curve.png
```

### ตัวอย่างโหมด 2 (Self-Bias Q-Point)
```text
Select mode [1/2]: 2
Enter IDSS (mA, > 0): 8
Enter VP (V, < 0): -4
Enter VDD (V, > 0): 15
Enter RD (kΩ, >= 0): 2
Enter RS (kΩ, > 0): 1

Self-Bias Operating Point (Units: mA, kΩ, V):
  IDQ          = 2.0000 mA
  VGSQ         = -2.0000 V
  VS           = 2.0000 V
  VD           = 11.0000 V
  VDSQ         = 9.0000 V
  VGSQ - VP    = 2.0000 V
  Status       = Saturation (Valid)

Saved self-bias plot to: outputs\self_bias_qpoint.png
```

---

## ตัวอย่างกราฟผลลัพธ์

### 1. Transfer Characteristic (`outputs/transfer_curve.png`)
![Transfer Characteristic Curve](outputs/transfer_curve.png)

### 2. Self-Bias Load Line & Q-Point (`outputs/self_bias_qpoint.png`)
![Self-Bias Q-Point Analysis](outputs/self_bias_qpoint.png)

---

## โครงสร้างโปรเจกต์
```text
jfet-analyzer/
├── main.py                  # จุดเริ่มต้นโปรแกรม CLI (มีเมนูเปิด Web UI ด้วย)
├── web_app.py               # จุดเริ่มต้นเซิร์ฟเวอร์ Web UI (http://127.0.0.1:8000)
├── README.md                # คู่มือติดตั้งและใช้งาน
├── src/
│   ├── __init__.py
│   ├── cli.py               # เมนูโต้ตอบและแสดงผล
│   ├── validation.py        # ตรวจสอบชนิดและขอบเขต Input
│   ├── jfet_model.py        # แบบจำลอง Shockley Transfer Curve
│   ├── self_bias.py         # คำนวณ Q-point และตรวจย่านการทำงาน
│   ├── plotter.py           # วาดและบันทึกกราฟ .png
│   └── web_server.py        # HTTP server + JSON APIs สำหรับ Web UI
├── web/
│   └── index.html           # หน้าเว็บคำนวณและวาดกราฟโต้ตอบ
├── docs/
│   ├── ideas.md             # แนวคิด Before AI และผล AI Review
│   ├── design.md            # Requirements, Contract, Data Flow Diagram
│   └── validation.md        # ผลเปรียบเทียบการคำนวณมือกับโปรแกรม (J1–J6)
└── outputs/
    ├── transfer_curve.png   # กราฟ Transfer Characteristic
    └── self_bias_qpoint.png # กราฟ Self-Bias Load Line และ Q-point
```

## ข้อจำกัดของแบบจำลอง (Scope Limitations)
* ใช้แบบจำลอง DC Shockley แบบอุดมคติสำหรับ N-channel JFET แบบ Self-Bias เท่านั้น (ไม่รวม P-channel, MOSFET, AC analysis หรือเอฟเฟกต์ความต้านทานเอาต์พุต $r_o$)
* หากวงจรอยู่นอกย่าน Saturation ($V_{DSQ} < V_{GSQ} - V_P$) โปรแกรมจะแจ้งเตือนว่าแบบจำลองใช้ไม่ได้แทนการยืนยันค่า Q-point
