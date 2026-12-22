"""v31 gearbox system simulation and power-flow helpers."""
import math

def gear_stage_power_flow(input_power_kw, ratio, efficiency, input_rpm, direction=1):
    """Idealized single-stage power, speed, torque and loss estimate."""
    if input_power_kw<=0 or ratio<=0 or input_rpm<=0 or not 0<efficiency<=1:
        raise ValueError("power, ratio and rpm positive; efficiency in (0,1]")
    if direction not in (-1,1): raise ValueError("direction must be -1 or 1")
    output_power=input_power_kw*efficiency
    output_rpm=input_rpm/ratio
    input_torque=9550*input_power_kw/input_rpm
    output_torque=9550*output_power/output_rpm
    return {"input_power_kw":input_power_kw,"output_power_kw":output_power,
            "loss_kw":input_power_kw-output_power,"input_rpm":input_rpm,
            "output_rpm":output_rpm,"input_torque_nm":input_torque,
            "output_torque_nm":output_torque,"speed_ratio":ratio,"direction_sign":direction}

def gearbox_train_power_flow(input_power_kw, input_rpm, stage_ratios, stage_efficiencies):
    """Cascade stages; arrays must have matching lengths."""
    if len(stage_ratios)!=len(stage_efficiencies) or not stage_ratios:
        raise ValueError("nonempty ratio and efficiency lists must have equal length")
    power=input_power_kw; rpm=input_rpm; stages=[]
    total_ratio=1; total_eff=1
    for i,(ratio,eff) in enumerate(zip(stage_ratios,stage_efficiencies),1):
        r=gear_stage_power_flow(power,ratio,eff,rpm)
        r["stage"]=i; stages.append(r)
        power=r["output_power_kw"]; rpm=r["output_rpm"]
        total_ratio*=ratio; total_eff*=eff
    return {"stages":stages,"overall_ratio":total_ratio,"overall_efficiency":total_eff,
            "output_power_kw":power,"output_rpm":rpm,"output_torque_nm":9550*power/rpm,
            "total_loss_kw":input_power_kw-power}

def gear_pair_force_components(torque_nm, pitch_radius_mm, pressure_angle_deg=20,
                               helix_angle_deg=0):
    """Tangential/radial/axial force estimates for a spur/helical gear."""
    if torque_nm<0 or pitch_radius_mm<=0 or not 0<=pressure_angle_deg<45 or not 0<=helix_angle_deg<45:
        raise ValueError("invalid torque, radius or angles")
    ft=2*torque_nm/(pitch_radius_mm/1000)
    alpha=math.radians(pressure_angle_deg); beta=math.radians(helix_angle_deg)
    fr=ft*math.tan(alpha)/math.cos(beta)
    fa=ft*math.tan(beta)
    return {"tangential_force_n":ft,"radial_force_n":fr,"axial_force_n":fa,
            "normal_force_n":ft/(math.cos(alpha)*math.cos(beta))}

def gear_train_summary(stage_ratios, stage_efficiencies):
    """Summary of total reduction and estimated cumulative efficiency."""
    if not stage_ratios or len(stage_ratios)!=len(stage_efficiencies):
        raise ValueError("matching nonempty arrays required")
    if any(r<=0 for r in stage_ratios) or any(not 0<e<=1 for e in stage_efficiencies):
        raise ValueError("ratios positive and efficiencies in (0,1]")
    ratio=math.prod(stage_ratios); efficiency=math.prod(stage_efficiencies)
    return {"overall_ratio":ratio,"overall_efficiency":efficiency,
            "percent_power_loss":100*(1-efficiency),"stages":len(stage_ratios)}
