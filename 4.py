import math

def calculate_furnace_compensation():
    print("=== 矿热炉低压无功补偿计算系统 ===")
    
    # 1. 输入基本参数 (参考协议3.0章节)
    try:
        p_active = float(input("请输入有功功率 P (kW) [默认52000]: ") or 52000)
        cos_phi1 = float(input("请输入自然功率因数 cosφ1 [默认0.55]: ") or 0.55)
        cos_phi2 = float(input("请输入目标功率因数 cosφ2 [默认0.90]: ") or 0.90)
        u_sys_common = float(input("请输入二次常用电压 (V) [默认300]: ") or 300)
        u_cap_rated = float(input("请输入电容器额定电压 (V) [默认380]: ") or 380)
        reactor_rate = float(input("请输入串联电抗率 (%) [默认1]: ") or 1) / 100
    except ValueError:
        print("输入错误，请确保输入的是数字。")
        return

    # 2. 计算有效补偿容量 Q_eff (参考协议4.2)
    # 公式: Q = P * (tan(acos(phi1)) - tan(acos(phi2)))
    tan_phi1 = math.tan(math.acos(cos_phi1))
    tan_phi2 = math.tan(math.acos(cos_phi2))
    q_effective_total = p_active * (tan_phi1 - tan_phi2)

    # 3. 计算电容器端电压与安装容量 Q_inst (参考协议4.3)
    # 考虑电抗器抬升电压: Uc = Usys / (1 - p)
    u_terminal = u_sys_common / (1 - reactor_rate)
    # 安装容量换算公式: Q_inst = Q_eff * (Un / Uc)^2
    q_install_total = q_effective_total * (u_cap_rated / u_terminal)**2
    
    # 4. 硬件分配逻辑 (参考协议5.0/8.2)
    # 每相分配
    q_install_phase = q_install_total / 3
    
    # 假设单路电容器配置 (参考协议8.1.4: 84kVar/81kVar)
    q_single_unit = 84.0 
    units_per_step = 6   # 每路真空接触器下挂6台电容
    q_step = q_single_unit * units_per_step # 单路容量
    
    # 计算所需总路数与柜数
    total_steps_phase = math.ceil(q_install_phase / q_step)
    steps_per_cabinet = 6 # 协议常用每柜6路
    num_cabinets_phase = math.ceil(total_steps_phase / steps_per_cabinet)
    
    # 5. 安全裕量校验 (参考协议8.2: 运行电流应为接触器额定电流的70%左右)
    # 单路运行电流计算: I = Q_step / (sqrt(3) * U_sys)
    # 注意：此处使用 Usys 计算实际流过接触器的电流
    i_step_run = q_step / (math.sqrt(3) * u_sys_common / 1000)
    contactor_rated = 1800.0 # 协议常用1800A真空接触器
    safety_ratio = (i_step_run / contactor_rated) * 100

    # 输出结果
    print("\n" + "="*30)
    print("计算结果报告：")
    print(f"1. 理论有效补偿容量: {q_effective_total:.2f} kVar")
    print(f"2. 建议安装总容量: {q_install_total:.2f} kVar (在{u_cap_rated}V下)")
    print(f"   [校核] 端电压由于电抗器抬升至: {u_terminal:.2f} V")
    
    print(f"\n物理配置建议 (每相):")
    print(f"   - 每相安装容量: {q_install_phase:.2f} kVar")
    print(f"   - 建议柜体数量: {num_cabinets_phase} 台/相")
    print(f"   - 单柜配置路数: {steps_per_cabinet} 路/柜")
    print(f"   - 单路容量: {q_step:.2f} kVar ({units_per_step}台 × {q_single_unit}kVar)")
    
    print(f"\n安全性校核:")
    print(f"   - 单路实际运行电流: {i_step_run:.2f} A")
    print(f"   - 真空接触器负载率: {safety_ratio:.1f}% (协议建议<70%)")
    print(f"   - 状态: {'【安全】' if safety_ratio < 75 else '【警告：负载率过高】'}")
    print("="*30)

if __name__ == "__main__":
    calculate_furnace_compensation()
