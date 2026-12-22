"""v29 parametric gear geometry and visualization data utilities."""
import math
def involute_xy(base_radius_mm, angle_rad):
    if base_radius_mm<=0 or angle_rad<0: raise ValueError("base radius positive and angle nonnegative")
    return (base_radius_mm*(math.cos(angle_rad)+angle_rad*math.sin(angle_rad)),
            base_radius_mm*(math.sin(angle_rad)-angle_rad*math.cos(angle_rad)))
def involute_parameter_at_radius(base_radius_mm,target_radius_mm):
    if base_radius_mm<=0 or target_radius_mm<base_radius_mm: raise ValueError("target radius must be >= positive base radius")
    return math.sqrt((target_radius_mm/base_radius_mm)**2-1)
def gear_pair_geometry(module_mm,teeth_1,teeth_2,pressure_angle_deg=20,centre_distance_mm=None):
    if module_mm<=0 or teeth_1<1 or teeth_2<1 or not 0<pressure_angle_deg<45: raise ValueError("invalid module, teeth or pressure angle")
    r1=module_mm*teeth_1/2; r2=module_mm*teeth_2/2; a=math.radians(pressure_angle_deg)
    rb1=r1*math.cos(a); rb2=r2*math.cos(a); standard=r1+r2
    actual=standard if centre_distance_mm is None else centre_distance_mm
    if actual<=0 or actual<rb1+rb2: raise ValueError("centre distance must be >= sum of base radii")
    alpha=math.acos((rb1+rb2)/actual)
    return {"pitch_radius_1_mm":r1,"pitch_radius_2_mm":r2,"base_radius_1_mm":rb1,"base_radius_2_mm":rb2,
            "standard_centre_distance_mm":standard,"actual_centre_distance_mm":actual,
            "working_pressure_angle_deg":math.degrees(alpha),"ratio":teeth_2/teeth_1,"external_pair":True}
def contact_ratio_approx(module_mm,teeth_1,teeth_2,pressure_angle_deg=20,addendum_factor=1.0):
    if min(module_mm,teeth_1,teeth_2,addendum_factor)<=0 or not 0<pressure_angle_deg<45: raise ValueError("invalid inputs")
    a=math.radians(pressure_angle_deg); r1=module_mm*teeth_1/2; r2=module_mm*teeth_2/2
    rb1=r1*math.cos(a); rb2=r2*math.cos(a); ra1=r1+module_mm*addendum_factor; ra2=r2+module_mm*addendum_factor
    path=math.sqrt(ra1**2-rb1**2)+math.sqrt(ra2**2-rb2**2)-(r1+r2)*math.sin(a)
    return path/(math.pi*module_mm*math.cos(a))
def gear_mesh_sample_data(module_mm,teeth,pressure_angle_deg=20,points=120):
    if module_mm<=0 or teeth<1 or points<2: raise ValueError("invalid inputs")
    rp=module_mm*teeth/2; rb=rp*math.cos(math.radians(pressure_angle_deg)); ra=rp+module_mm
    tmax=math.sqrt(max(0,(ra/rb)**2-1)); flank=[involute_xy(rb,tmax*i/(points-1)) for i in range(points)]
    circle=lambda r:[(r*math.cos(2*math.pi*i/points),r*math.sin(2*math.pi*i/points)) for i in range(points)]
    return {"pitch_radius_mm":rp,"base_radius_mm":rb,"addendum_radius_mm":ra,"involute_flank_xy_mm":flank,
            "circle_plot_data":{"pitch":circle(rp),"base":circle(rb),"addendum":circle(ra)}}
