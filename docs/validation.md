# Engineering Verification (`docs/validation.md`)

เอกสารนี้บันทึกการเปรียบเทียบผลลัพธ์จริงจากโปรแกรม `jfet-analyzer` (`python main.py`) กับการคำนวณมืออ้างอิงตามแบบจำลอง DC Shockley และวงจร Self-Bias (ระบบหน่วย: `mA`, `kΩ`, `V`)

---

## 1. การคำนวณอ้างอิงด้วยมือ (Manual Reference Calculations)

### 1.1 กรณี Transfer Characteristic (Case J3)
**ข้อมูลเข้า:** $I_{DSS} = 8\text{ mA}$, $V_P = -4\text{ V}$, $V_{GS} = -2\text{ V}$

1. ตรวจสอบช่วงการทำงาน: $V_P \le V_{GS} \le 0 \implies -4 \le -2 \le 0\text{ V}$ (อยู่ในช่วงใช้งานสมการ Shockley)
2. แทนค่าในสมการ Shockley:
   $$I_D = I_{DSS}\left(1 - \frac{V_{GS}}{V_P}\right)^2 = 8\left(1 - \frac{-2}{-4}\right)^2 = 8(1 - 0.5)^2 = 8(0.25) = 2.00\text{ mA}$$

---

### 1.2 กรณี Self-Bias Q-Point และการเลือกรากทางฟิสิกส์ (Case J4 & J5)
**ข้อมูลเข้า (Case J4):** $I_{DSS} = 8\text{ mA}$, $V_P = -4\text{ V}$, $V_{DD} = 15\text{ V}$, $R_D = 2\text{ k}\Omega$, $R_S = 1\text{ k}\Omega$

1. สมการ Self-Bias ($I_G \approx 0$):
   $$V_{GS} = -I_D R_S = -I_D(1) = -I_D$$
2. แทนลงในสมการ Shockley:
   $$I_D = 8\left(1 - \frac{-I_D}{-4}\right)^2 = 8\left(1 - \frac{I_D}{4}\right)^2 = 8\left(1 - \frac{I_D}{2} + \frac{I_D^2}{16}\right) = 0.5 I_D^2 - 4 I_D + 8$$
   จัดรูปสมการกำลังสอง:
   $$0.5 I_D^2 - 5 I_D + 8 = 0 \implies I_D^2 - 10 I_D + 16 = 0 \implies (I_D - 2)(I_D - 8) = 0$$
3. ได้ราก 2 ค่า และ **คัดเลือกรากที่ถูกต้องทางฟิสิกส์** ($V_P \le V_{GS} \le 0$):
   * รากที่ 1: $I_D = 2.00\text{ mA} \implies V_{GS} = -2.00\text{ V}$ (อยู่ในช่วง $[-4, 0]\text{ V}$ $\rightarrow$ **เลือกค่านี้**)
   * รากที่ 2: $I_D = 8.00\text{ mA} \implies V_{GS} = -8.00\text{ V}$ (ต่ำกว่า $V_P = -4\text{ V}$ เกิน Cutoff $\rightarrow$ **ตัดทิ้ง**)
4. คำนวณ $V_{DSQ}$ และตรวจสอบย่าน Saturation ($V_{DSQ} \ge V_{GSQ} - V_P$):
   * **Case J4 ($V_{DD} = 15\text{ V}$):**
     $$V_{DSQ} = V_{DD} - I_{DQ}(R_D + R_S) = 15 - 2(2 + 1) = 9.00\text{ V}$$
     $$V_{GSQ} - V_P = -2 - (-4) = 2.00\text{ V}$$
     เนื่องจาก $9.00\text{ V} \ge 2.00\text{ V}$ $\rightarrow$ **Saturation (Valid)**
   * **Case J5 ($V_{DD} = 6\text{ V}$):**
     $$V_{DSQ} = 6 - 2(2 + 1) = 0.00\text{ V}$$
     เนื่องจาก $0.00\text{ V} < 2.00\text{ V}$ $\rightarrow$ **หลุดจากย่าน Saturation (Ohmic)** สมมติฐานของสมการ Shockley ไม่เป็นจริง ต้องแสดง `WARNING: Model not applicable`

---

## 2. ตารางบันทึกผลการทดสอบจริง (Verification Results)

ทดสอบด้วยการรันคำสั่ง `python main.py` ในโหมดที่เกี่ยวข้อง:

| Case | อินพุต / เงื่อนไข | Expected (คำนวณมือ / ข้อกำหนด) | Observed (ผลรันจริงจากโปรแกรม) | Result |
| :--- | :--- | :--- | :--- | :---: |
| **J1** | โหมด 1: $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=0\text{ V}$ | $I_D = 8.0000\text{ mA}$, `Active / Shockley` | `VGS = 0.0000 V`, `ID = 8.0000 mA`, `Status = Active / Shockley`, บันทึก `outputs/transfer_curve.png` | **PASS** |
| **J2** | โหมด 1: $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=-4\text{ V}$ | $I_D = 0.0000\text{ mA}$, `Cutoff` | `VGS = -4.0000 V`, `ID = 0.0000 mA`, `Status = Cutoff` | **PASS** |
| **J3** | โหมด 1: $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=-2\text{ V}$ | $I_D = 2.0000\text{ mA}$, `Active / Shockley` | `VGS = -2.0000 V`, `ID = 2.0000 mA`, `Status = Active / Shockley` | **PASS** |
| **J4** | โหมด 2: $V_{DD}=15\text{ V}, R_D=2\text{ k}\Omega, R_S=1\text{ k}\Omega, I_{DSS}=8\text{ mA}, V_P=-4\text{ V}$ | เลือกราก $I_{DQ}=2.00\text{ mA}, V_{GSQ}=-2.00\text{ V}, V_{DSQ}=9.00\text{ V}$, `Saturation (Valid)` | `Root 1: 2.0000 mA` (SELECTED), `Root 2: 8.0000 mA` (REJECTED), `IDQ = 2.0000 mA`, `VGSQ = -2.0000 V`, `VDSQ = 9.0000 V`, `Status = Saturation (Valid)`, บันทึก `outputs/self_bias_qpoint.png` | **PASS** |
| **J5** | โหมด 2: เปลี่ยนเฉพาะ $V_{DD}=6\text{ V}$ จาก J4 | $V_{DSQ}=0.00\text{ V} < 2.00\text{ V}$, แสดง `WARNING` ไม่รับรองผล | `VDSQ = 0.0000 V`, `VGSQ - VP = 2.0000 V`, `Status = WARNING: Model not applicable` พร้อมข้อความเตือนและป้ายสีแดงบนกราฟ | **PASS** |
| **J6** | Input Validation: $V_P = 4\text{ V}$ หรือ $V_{GS} = 1\text{ V}$ หรือ $R_S = 0\text{ k}\Omega$ | ปฏิเสธการคำนวณและแสดง Error Message ที่ชัดเจน | `Error: VP must be < 0 V for N-channel JFET`, `Error: VGS > 0 V is outside Lab 5 scope`, `Error: RS must be > 0 kΩ for self-bias` (ไม่แสดงผลเท็จ) | **PASS** |

---

## 3. ตัวอย่างภาพกราฟที่โปรแกรมสร้างขึ้น

* **Transfer Characteristic (`outputs/transfer_curve.png`):**

  ![Transfer Characteristic Curve](../outputs/transfer_curve.png)

* **Self-Bias Q-Point (`outputs/self_bias_qpoint.png`):**

  ![Self-Bias Q-Point Analysis](../outputs/self_bias_qpoint.png)
