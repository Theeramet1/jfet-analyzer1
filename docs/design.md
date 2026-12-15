# Software Design Specification: `jfet-analyzer`

## 1. Problem Statement
นักศึกษาวิศวกรรมไฟฟ้า ปี 2 ที่เรียนเรื่องวงจรไบอัส N-channel JFET แบบ Self-Bias มักสับสนในการคัดเลือกรากที่ถูกต้องทางฟิสิกส์ของสมการกำลังสอง รวมถึงการตรวจสอบเงื่อนไขย่านการทำงาน (Saturation vs. Ohmic) และต้องเสียเวลาวาดกราฟ Transfer Characteristic ด้วยมือ โปรแกรม `jfet-analyzer` จึงถูกออกแบบเป็นเครื่องมือ CLI ภาษา Python เพื่อรับพารามิเตอร์ตัวอุปกรณ์และวงจร ตรวจสอบความถูกต้องของข้อมูล คำนวณจุดทำงาน (Q-point) และกราฟ Transfer Curve พร้อมระบุคำเตือนเมื่อหลุดจากสมมติฐานของแบบจำลอง Shockley เพื่อใช้ตรวจสอบคำตอบจากการคำนวณมือได้อย่างรวดเร็วและแม่นยำ

---

## 2. Functional Requirements (FR)

* **FR-01 (Interactive CLI & Mode Selection):** โปรแกรมต้องแสดงเมนูให้ผู้ใช้เลือกโหมดการทำงานผ่าน `input()` ได้แก่
  * **โหมด 1:** Transfer Characteristic Curve และคำนวณ $I_D$ ที่จุด $V_{GS}$ ที่กำหนด
  * **โหมด 2:** Self-Bias Q-Point Analysis พร้อมพล็อต Transfer Curve และเส้น Self-Bias Load Line
* **FR-02 (Input Validation):** ก่อนคำนวณทุกครั้ง โปรแกรมต้องตรวจสอบชนิดข้อมูล (ต้องเป็นตัวเลขจำกัดค่า ไม่ใช่ `NaN`/`inf` หรือข้อความ) และขอบเขตทางกายภาพ หากไม่ผ่านต้องแสดง Error Message ที่ชัดเจนและหยุดการคำนวณโดยไม่แสดงผลลัพธ์เท็จ
* **FR-03 (Transfer Model Calculation & Plot):**
  * เมื่อได้รับ $I_{DSS} > 0\text{ mA}$ และ $V_P < 0\text{ V}$ โปรแกรมต้องคำนวณ $I_D(V_{GS})$ ในช่วง $V_P \le V_{GS} \le 0$ ด้วยสมการ Shockley:
    $$I_D = I_{DSS}\left(1 - \frac{V_{GS}}{V_P}\right)^2$$
  * กรณี $V_{GS} \le V_P$ ให้คืนค่า $I_D = 0\text{ mA}$ (Cutoff) และกรณี $V_{GS} > 0$ ให้ปฏิเสธและแจ้งว่าอยู่นอกขอบเขตแบบจำลอง
  * สร้างชุดข้อมูลและบันทึกกราฟ $I_D\text{ (mA)}$ เทียบกับ $V_{GS}\text{ (V)}$ เป็นไฟล์ `.png` พร้อมระบุชื่อแกน หน่วย และกริดชัดเจน
* **FR-04 (Self-Bias Q-Point Solver & Region Check):**
  * เมื่อได้รับ $V_{DD} > 0\text{ V}$, $R_D \ge 0\text{ k}\Omega$, $R_S > 0\text{ k}\Omega$, $I_{DSS} > 0\text{ mA}$, $V_P < 0\text{ V}$ โปรแกรมต้องแก้สมการร่วมระหว่างสมการ Shockley กับสมการ Self-Bias ($V_{GS} = -I_D R_S$) เพื่อหา $I_{DQ}, V_{GSQ}, V_{DSQ}$ โดยคัดกรองเฉพาะรากที่อยู่ในช่วงฟิสิกส์ $V_P \le V_{GSQ} \le 0$
  * ตรวจสอบเงื่อนไข Saturation ($V_{DSQ} \ge V_{GSQ} - V_P$):
    * หากผ่าน: แสดงสถานะ `Saturation (Valid)` และพล็อตจุด $Q$ บนกราฟคู่กับเส้น Bias Line
    * หากไม่ผ่าน: แสดง `WARNING: Model not applicable` (ย่าน Ohmic / แรงดัน $V_{DD}$ ต่ำเกินไป) พร้อมค่าตรวจสอบ และพล็อตจุดตัดพร้อมป้ายเตือนสีแดงบนกราฟแทนจุด $Q$ ปกติ

---

## 3. Non-Functional Requirements (NFR)

* **NFR-01 (Unit Consistency):** ทุกการรับค่า แสดงผล และการระบุป้ายบนกราฟต้องใช้ระบบหน่วยเดียวกันตลอดทั้งโปรแกรม (`mA`, `kΩ`, `V`) โดยอาศัยความสัมพันธ์ $\text{mA} \times \text{k}\Omega = \text{V}$ และแสดงหน่วยกำกับทุกตัวเลขผลลัพธ์
* **NFR-02 (Fail-Safe Reporting):** โปรแกรมต้องไม่แสดงผลลัพธ์ที่คำนวณจากสมการที่หมดความน่าเชื่อถือว่าเป็นคำตอบที่ถูกต้อง (เช่น ไม่นำค่า $V_{GS} > 0$ หรือ $V_{GS} < V_P$ เข้าสมการกำลังสอง และไม่รายงานจุดทำงานนอก Saturation ว่าเป็น Valid Q-point)
* **NFR-03 (Lightweight & Reproducible):** ใช้เฉพาะ Python Standard Library และ `matplotlib` เท่านั้น สามารถรันซ้ำได้ในเครื่องผู้เรียนโดยไม่ต้องพึ่งเว็บเซิร์ฟเวอร์ ฐานข้อมูล หรือ SPICE

---

## 4. Input / Output Contract

ใช้ระบบหน่วย: **กระแส = `mA`**, **ความต้านทาน = `kΩ`**, **แรงดัน = `V`**

### Inputs

| พารามิเตอร์ | โหมดที่ใช้ | หน่วย | ขอบเขตที่ยอมรับ | กรณีไม่ผ่านเงื่อนไข |
| :--- | :---: | :---: | :--- | :--- |
| `IDSS` | 1, 2 | `mA` | $I_{DSS} > 0$ | แสดง `Error: IDSS must be > 0 mA` |
| `VP` | 1, 2 | `V` | $V_P < 0$ | แสดง `Error: VP must be < 0 V for N-channel JFET` |
| `VGS` (ทางเลือกเฉพาะจุด) | 1 | `V` | $V_{GS} \le 0$ (ถ้า $\le V_P$ เป็น Cutoff) | ถ้า $V_{GS} > 0$ แสดง `Error: VGS > 0 V is outside Lab 5 scope` |
| `VDD` | 2 | `V` | $V_{DD} > 0$ | แสดง `Error: VDD must be > 0 V` |
| `RD` | 2 | `kΩ` | $R_D \ge 0$ | แสดง `Error: RD must be >= 0 kΩ` |
| `RS` | 2 | `kΩ` | $R_S > 0$ | แสดง `Error: RS must be > 0 kΩ for self-bias` |

### Outputs

* **โหมด 1 (Transfer Characteristic):**
  * ตารางค่าจุดตัวอย่าง $V_{GS}\text{ (V)}$ และ $I_D\text{ (mA)}$ พร้อมค่า $I_D$ ณ จุด $V_{GS}$ ที่ระบุ (ถ้าป้อน) และสถานะ (`Active / Shockley` หรือ `Cutoff`)
  * ไฟล์ภาพกราฟ `outputs/transfer_curve.png`
* **โหมด 2 (Self-Bias Q-Point):**
  * ค่า $I_{DQ}\text{ (mA)}$, $V_{GSQ}\text{ (V)}$, $V_{DSQ}\text{ (V)}$, ค่าเกณฑ์ $V_{GSQ} - V_P\text{ (V)}$ และสถานะการทำงาน (`Saturation (Valid)` หรือ `WARNING: Model not applicable`)
  * ไฟล์ภาพกราฟ `outputs/self_bias_qpoint.png` (มีเส้น Transfer Curve, เส้น Self-Bias Load Line และจุด $Q$ หรือป้ายเตือนสีแดง)

---

## 5. Acceptance Criteria (AC)

| ID | กรณีทดสอบ | Input | Expected Behavior |
| :--- | :--- | :--- | :--- |
| **AC-01** | จุดอิ่มตัว ($V_{GS} = 0\text{ V}$) | $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=0\text{ V}$ | คำนวณได้ $I_D = 8.00\text{ mA}$, สถานะ `Active / Shockley` และกราฟแสดง $I_D = 8\text{ mA}$ ที่ $V_{GS}=0\text{ V}$ |
| **AC-02** | จุด Cutoff ($V_{GS} \le V_P$) | $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=-4\text{ V}$ (และทดลอง $-5\text{ V}$) | คืนค่า $I_D = 0.00\text{ mA}$, สถานะ `Cutoff` (ไม่เกิดค่ากระแสบวกกลับขึ้นจากพาราโบลา) |
| **AC-03** | จุดกลางย่าน Shockley | $I_{DSS}=8\text{ mA}, V_P=-4\text{ V}, V_{GS}=-2\text{ V}$ | คำนวณได้ $I_D = 8(1 - (-2)/(-4))^2 = 2.00\text{ mA}$ |
| **AC-04** | Self-Bias ปกติ (Saturation) | $V_{DD}=15\text{ V}, R_D=2\text{ k}\Omega, R_S=1\text{ k}\Omega, I_{DSS}=8\text{ mA}, V_P=-4\text{ V}$ | คัดกรองรากในช่วง $[-4, 0]\text{ V}$ ได้ $I_{DQ} \approx 2.00\text{ mA}, V_{GSQ} \approx -2.00\text{ V}, V_{DSQ} \approx 9.00\text{ V}$, ผ่านเงื่อนไข $V_{DSQ} \ge V_{GSQ} - V_P$ (`9.00 >= 2.00`), แสดง `Saturation (Valid)` และพล็อตจุด $Q$ บนกราฟ |
| **AC-05** | $V_{DD}$ ต่ำ (หลุด Saturation) | เปลี่ยนเฉพาะ $V_{DD}=6\text{ V}$ จาก AC-04 | พบ $V_{DSQ} = 0.00\text{ V} < V_{GSQ} - V_P\text{ (2.00 V)}$, แสดง `WARNING: Model not applicable` และติดป้ายเตือนสีแดงบนกราฟแทนจุด $Q$ ปกติ |
| **AC-06** | Input ผิดเงื่อนไข / นอกขอบเขต | $V_P \ge 0$ หรือ $I_{DSS} \le 0$ หรือ $V_{GS} > 0$ | ปฏิเสธการคำนวณ แสดง Error Message ที่ระบุสาเหตุชัดเจน และไม่สร้างผลลัพธ์เท็จ |

---

## 6. Out-of-Scope
* ไม่รองรับ P-channel JFET และ MOSFET
* ไม่รองรับวงจรไบอัสแบบอื่น (Fixed-Bias, Voltage-Divider Bias)
* ไม่คำนวณสัญญาณขนาดเล็ก (AC Small-Signal Analysis)
* ไม่มี Web UI, GUI และไม่เรียกใช้โปรแกรมจำลอง SPICE ภายนอก

---

## 7. Architecture & Data Flow (Step 4 Draft)

```mermaid
flowchart LR
    A["CLI Input\n(cli.py)\nInteractive Menu"] --> B["Validator\n(validation.py)\nType, Units & Ranges"]
    B -->|โหมด 1| C["Transfer Model\n(jfet_model.py)\nShockley + Cutoff"]
    B -->|โหมด 2| D["Self-Bias Solver\n(self_bias.py)\nPhysical Root + Region Check"]
    C --> E["Output & Plotter\n(plotter.py)\nTable + .png + Warning"]
    D --> E
```

### หน้าที่ของแต่ละโมดูล
1. `src/validation.py` — รับค่าที่ผู้ใช้กรอก ตรวจว่าเป็นตัวเลขจำกัดค่า และตรวจสอบขอบเขต ($I_{DSS}>0, V_P<0, V_{DD}>0, R_D \ge 0, R_S>0, V_{GS} \le 0$) ก่อนส่งต่อ
2. `src/jfet_model.py` — คำนวณ $I_D(V_{GS})$ ด้วยสมการ Shockley พร้อมเงื่อนไข Cutoff ($V_{GS} \le V_P \Rightarrow I_D=0$) และสร้างชุดข้อมูล $(V_{GS}, I_D)$ สำหรับพล็อตกราฟ
3. `src/self_bias.py` — แก้สมการ Self-Bias หาจุดทำงาน $Q$ คัดเลือกรากในช่วง $V_P \le V_{GSQ} \le 0$ คำนวณ $V_{DSQ}$ และตรวจสอบเงื่อนไข Saturation ($V_{DSQ} \ge V_{GSQ} - V_P$)
4. `src/plotter.py` — วาดกราฟ `.png` พร้อมหน่วย `mA` / `V`, เส้น Load Line (ในโหมด 2) และจุด $Q$ หรือป้ายเตือนสีแดงเมื่อเกิด Warning
5. `src/cli.py` (หรือ `main.py`) — เมนูโต้ตอบรับ Input แสดงตาราง/ผลลัพธ์ และเรียกใช้โมดูลคำนวณกับ Plotter

---

## 8. Approval
* **สถานะ:** `Design reviewed and approved by me`
* **เหตุผลที่เลือกโครงสร้างนี้:** การแยกความรับผิดชอบออกเป็นโมดูลย่อย (`validation.py`, `jfet_model.py`, `self_bias.py`, `plotter.py`, `cli.py`) ทำให้ตรวจสอบเงื่อนไขหน่วยและขอบเขตทางฟิสิกส์ได้ชัดเจน พัฒนาและทดสอบทีละส่วนได้ง่าย (เริ่มจาก Transfer Model ใน Step 5 แล้วค่อยต่อด้วย Self-Bias Solver ใน Step 6) และสอดคล้องกับ Input/Output Contract ที่กำหนดไว้
