#!/usr/bin/env python3
"""physics.py — bhautik vigyan ke 132 sutra: kinematics, energy, momentum, waves, optics, thermo, E&M, quantum, relativity, fluids, acoustics. Har sutra chalne wala function hai (prose nahi).

Use:
  python3 physics.py list                       # saare sutra
  python3 physics.py run speed_from_distance_time distance_m=100 time_s=9.58
  python3 physics.py selftest                   # 20 known values se check

Har function ka result (value, unit) return hota hai. Units hamesha saath.
Jo formula yahan nahi hai, woh yaad se mat banao — search karo (science-reference).
"""
import math

# ---------------- constants (CODATA 2018) ----------------
c = 299792458.0
h = 6.62607015e-34
hbar = 1.054571817e-34
e = 1.602176634e-19
k_B = 1.380649e-23
N_A = 6.02214076e23
R = 8.314462618
G = 6.67430e-11
m_e = 9.1093837015e-31
m_p = 1.67262192369e-27
eps0 = 8.8541878128e-12
mu0 = 1.25663706212e-6
sigma_SB = 5.670374419e-8
a0 = 5.29177210903e-11
Ry_eV = 13.605693
u_kg = 1.66053906660e-27

F = {}          # registry: naam -> (function, unit, description, params)


def reg(unit, desc, params):
    def deco(fn):
        F[fn.__name__] = (fn, unit, desc, params)
        return fn
    return deco


# ---------------- measurement / geometry ----------------
@reg("m/s", "speed = distance / time", ["distance_m", "time_s"])
def speed_from_distance_time(distance_m, time_s): return distance_m / time_s

@reg("s", "time = distance / speed", ["distance_m", "speed_m_s"])
def time_from_distance_speed(distance_m, speed_m_s): return distance_m / speed_m_s

@reg("m", "distance = speed x time", ["speed_m_s", "time_s"])
def distance_from_speed_time(speed_m_s, time_s): return speed_m_s * time_s

@reg("m/s", "km/h -> m/s", ["kmh"])
def kmh_to_ms(kmh): return kmh / 3.6

@reg("km/h", "m/s -> km/h", ["ms"])
def ms_to_kmh(ms): return ms * 3.6

@reg("m2", "rectangle area", ["length_m", "width_m"])
def area_rect(length_m, width_m): return length_m * width_m

@reg("m3", "box volume", ["length_m", "width_m", "height_m"])
def volume_box(length_m, width_m, height_m): return length_m * width_m * height_m

@reg("kg/m3", "density", ["mass_kg", "volume_m3"])
def density(mass_kg, volume_m3): return mass_kg / volume_m3

@reg("%", "percent error", ["measured", "true_value"])
def percent_error(measured, true_value): return abs(measured - true_value) / abs(true_value) * 100

@reg("km", "haversine distance between two lat/lon", ["lat1", "lon1", "lat2", "lon2"])
def haversine_km(lat1, lon1, lat2, lon2):
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(a))

# ---------------- mechanics ----------------
@reg("m/s", "v = u + at", ["u_m_s", "a_m_s2", "t_s"])
def velocity_final(u_m_s, a_m_s2, t_s): return u_m_s + a_m_s2 * t_s

@reg("m", "s = ut + at^2/2", ["u_m_s", "a_m_s2", "t_s"])
def displacement(u_m_s, a_m_s2, t_s): return u_m_s * t_s + 0.5 * a_m_s2 * t_s ** 2

@reg("m/s", "v^2 = u^2 + 2as", ["u_m_s", "a_m_s2", "s_m"])
def velocity_squared(u_m_s, a_m_s2, s_m): return math.sqrt(max(0.0, u_m_s ** 2 + 2 * a_m_s2 * s_m))

@reg("N", "F = ma", ["m_kg", "a_m_s2"])
def force(m_kg, a_m_s2): return m_kg * a_m_s2

# ── naye (24 Dec 2026) — natural language test me kami mili ──
# "10 N force, 2 m — work?" aur "5 kg, 2 m/s2 — acceleration?"
# ke liye formula hi nahi tha. RULE 19: jo naapa na ho use add karo.

@reg("J", "W = F x d  (kaam = bal x doori)", ["force_N", "distance_m"])
def work(force_N, distance_m): return force_N * distance_m

@reg("m/s2", "a = F / m  (acceleration = bal / vajan)", ["force_N", "m_kg"])
def acceleration_from_force(force_N, m_kg): return force_N / m_kg

@reg("m/s2", "a = (v - u) / t  (velocity badli, kitni tezi se)", ["v_m_s", "u_m_s", "time_s"])
def acceleration_from_velocity(v_m_s, u_m_s, time_s): return (v_m_s - u_m_s) / time_s

@reg("V", "V = I x R  (voltage = current x resistance)", ["I_amp", "R_ohm"])
def voltage_ohm(I_amp, R_ohm): return I_amp * R_ohm

@reg("kg*m/s", "p = mv", ["m_kg", "v_m_s"])
def momentum(m_kg, v_m_s): return m_kg * v_m_s

@reg("J", "K = mv^2/2", ["m_kg", "v_m_s"])
def kinetic_energy(m_kg, v_m_s): return 0.5 * m_kg * v_m_s ** 2

@reg("J", "potential energy mgh", ["m_kg", "h_m", "g"])
def potential_energy(m_kg, h_m, g=9.81): return m_kg * g * h_m

@reg("W", "power = work / time", ["work_J", "time_s"])
def power(work_J, time_s): return work_J / time_s

@reg("N", "gravitational force", ["m1_kg", "m2_kg", "r_m"])
def grav_force(m1_kg, m2_kg, r_m): return G * m1_kg * m2_kg / r_m ** 2

@reg("m/s2", "surface gravity g = GM/R^2", ["mass_kg", "radius_m"])
def surface_gravity(mass_kg, radius_m): return G * mass_kg / radius_m ** 2

@reg("m/s", "escape velocity sqrt(2GM/R)", ["mass_kg", "radius_m"])
def escape_velocity(mass_kg, radius_m): return math.sqrt(2 * G * mass_kg / radius_m)

@reg("m/s", "orbital velocity sqrt(GM/r)", ["mass_kg", "r_m"])
def orbital_velocity(mass_kg, r_m): return math.sqrt(G * mass_kg / r_m)

@reg("s", "orbital period 2pi sqrt(r^3/GM)", ["mass_kg", "r_m"])
def orbital_period(mass_kg, r_m): return 2 * math.pi * math.sqrt(r_m ** 3 / (G * mass_kg))

@reg("s", "pendulum period 2pi sqrt(L/g)", ["length_m", "g"])
def pendulum_period(length_m, g=9.81): return 2 * math.pi * math.sqrt(length_m / g)

@reg("s", "spring period 2pi sqrt(m/k)", ["m_kg", "k_N_m"])
def spring_period(m_kg, k_N_m): return 2 * math.pi * math.sqrt(m_kg / k_N_m)

@reg("m/s2", "centripetal a = v^2/r", ["v_m_s", "r_m"])
def centripetal(v_m_s, r_m): return v_m_s ** 2 / r_m

@reg("N", "friction max mu*N", ["mu", "normal_N"])
def friction_max(mu, normal_N): return mu * normal_N

@reg("N*m", "torque = F r sin(theta)", ["force_N", "r_m", "theta_deg"])
def torque(force_N, r_m, theta_deg=90): return force_N * r_m * math.sin(math.radians(theta_deg))

@reg("m", "projectile range v^2 sin(2theta)/g", ["v_m_s", "theta_deg", "g"])
def projectile_range(v_m_s, theta_deg, g=9.81):
    return v_m_s ** 2 * math.sin(2 * math.radians(theta_deg)) / g

@reg("s", "projectile flight time 2 v sin(theta)/g", ["v_m_s", "theta_deg", "g"])
def projectile_time(v_m_s, theta_deg, g=9.81):
    return 2 * v_m_s * math.sin(math.radians(theta_deg)) / g

# ---------------- fluids ----------------
@reg("Pa", "pressure at depth P0 + rho g h", ["rho_kg_m3", "h_m", "g", "P0_Pa"])
def pressure_depth(rho_kg_m3, h_m, g=9.81, P0_Pa=101325.0): return P0_Pa + rho_kg_m3 * g * h_m

@reg("N", "buoyancy rho V g", ["rho_kg_m3", "volume_m3", "g"])
def buoyancy(rho_kg_m3, volume_m3, g=9.81): return rho_kg_m3 * volume_m3 * g

@reg("m/s", "continuity v2 = A1 v1 / A2", ["A1_m2", "v1_m_s", "A2_m2"])
def continuity_velocity(A1_m2, v1_m_s, A2_m2): return A1_m2 * v1_m_s / A2_m2

@reg("1 (dimensionless)", "Reynolds number rho v D / mu", ["rho_kg_m3", "v_m_s", "D_m", "mu_Pa_s"])
def reynolds(rho_kg_m3, v_m_s, D_m, mu_Pa_s): return rho_kg_m3 * v_m_s * D_m / mu_Pa_s

# ---------------- thermo ----------------
@reg("K", "C -> K", ["celsius"])
def celsius_to_kelvin(celsius): return celsius + 273.15

@reg("C", "K -> C", ["kelvin"])
def kelvin_to_celsius(kelvin): return kelvin - 273.15

@reg("Pa", "ideal gas P = nRT/V", ["n_mol", "T_K", "V_m3"])
def ideal_gas_pressure(n_mol, T_K, V_m3): return n_mol * R * T_K / V_m3

@reg("J", "Q = mc dT", ["m_kg", "c_J_kgK", "dT_K"])
def heat_energy(m_kg, c_J_kgK, dT_K): return m_kg * c_J_kgK * dT_K

@reg("J", "latent heat Q = mL", ["m_kg", "L_J_kg"])
def latent_heat(m_kg, L_J_kg): return m_kg * L_J_kg

@reg("1 (dimensionless)", "Carnot efficiency 1 - Tc/Th", ["T_cold_K", "T_hot_K"])
def carnot_efficiency(T_cold_K, T_hot_K): return 1 - T_cold_K / T_hot_K

@reg("1 (dimensionless)", "fridge COP Tc/(Th-Tc)", ["T_cold_K", "T_hot_K"])
def cop_fridge(T_cold_K, T_hot_K): return T_cold_K / (T_hot_K - T_cold_K)

@reg("W", "conduction kA dT/L", ["k_W_mK", "A_m2", "dT_K", "L_m"])
def conduction(k_W_mK, A_m2, dT_K, L_m): return k_W_mK * A_m2 * dT_K / L_m

@reg("J/K", "entropy change ideal gas", ["n_mol", "Cv_J_molK", "T1_K", "T2_K", "V1_m3", "V2_m3"])
def entropy_ideal_gas(n_mol, Cv_J_molK, T1_K, T2_K, V1_m3, V2_m3):
    return n_mol * Cv_J_molK * math.log(T2_K / T1_K) + n_mol * R * math.log(V2_m3 / V1_m3)

@reg("m/s", "rms speed sqrt(3kT/m)", ["T_K", "m_kg"])
def rms_speed(T_K, m_kg): return math.sqrt(3 * k_B * T_K / m_kg)

# ---------------- waves / optics ----------------
@reg("m/s", "v = f lambda", ["f_Hz", "wavelength_m"])
def wave_speed(f_Hz, wavelength_m): return f_Hz * wavelength_m

@reg("m", "lambda = v / f", ["v_m_s", "f_Hz"])
def wavelength_from_freq(v_m_s, f_Hz): return v_m_s / f_Hz

@reg("m/s", "string wave speed sqrt(T/mu)", ["tension_N", "mu_kg_m"])
def string_speed(tension_N, mu_kg_m): return math.sqrt(tension_N / mu_kg_m)

@reg("m/s", "sound speed in air ~331.3 + 0.606 T(C)", ["temp_C"])
def sound_speed_air(temp_C): return 331.3 + 0.606 * temp_C

@reg("Hz", "Doppler f' = f (v+vo)/(v-vs)", ["f_Hz", "v_m_s", "v_observer_m_s", "v_source_m_s"])
def doppler(f_Hz, v_m_s, v_observer_m_s=0.0, v_source_m_s=0.0):
    return f_Hz * (v_m_s + v_observer_m_s) / (v_m_s - v_source_m_s)

@reg("W/m2", "intensity of point source P/(4 pi r^2)", ["power_W", "r_m"])
def intensity_spherical(power_W, r_m): return power_W / (4 * math.pi * r_m ** 2)

@reg("dB", "SPL from pressure p/p0 (p0=20uPa)", ["p_Pa"])
def spl_db(p_Pa): return 20 * math.log10(max(p_Pa, 1e-12) / 20e-6)

@reg("dB", "distance loss (inverse square) 20log10(r2/r1)", ["r1_m", "r2_m"])
def distance_loss_db(r1_m, r2_m): return 20 * math.log10(r2_m / r1_m)

@reg("deg", "Snell refraction angle", ["n1", "theta1_deg", "n2"])
def snell_angle(n1, theta1_deg, n2):
    s = n1 * math.sin(math.radians(theta1_deg)) / n2
    return None if abs(s) > 1 else math.degrees(math.asin(s))

@reg("deg", "critical angle asin(n2/n1)", ["n1", "n2"])
def critical_angle(n1, n2): return math.degrees(math.asin(n2 / n1)) if n1 > n2 else None

@reg("m", "lens: 1/f = 1/v - 1/u  -> v", ["f_m", "u_m"])
def lens_image_distance(f_m, u_m): return 1 / (1 / f_m + 1 / u_m)

@reg("m", "mirror: 1/f = 1/v + 1/u -> v", ["f_m", "u_m"])
def mirror_image_distance(f_m, u_m): return 1 / (1 / f_m - 1 / u_m)

@reg("1 (dimensionless)", "magnification m = -v/u", ["v_m", "u_m"])
def magnification(v_m, u_m): return -v_m / u_m

@reg("m", "double slit fringe spacing lambda D / d", ["wavelength_m", "D_m", "d_m"])
def fringe_spacing(wavelength_m, D_m, d_m): return wavelength_m * D_m / d_m

@reg("deg", "grating angle asin(n lambda / d)", ["n", "wavelength_m", "d_m"])
def grating_angle(n, wavelength_m, d_m):
    s = n * wavelength_m / d_m
    return None if abs(s) > 1 else math.degrees(math.asin(s))

# ---------------- electricity / magnetism ----------------
@reg("N", "Coulomb force", ["q1_C", "q2_C", "r_m"])
def coulomb_force(q1_C, q2_C, r_m): return q1_C * q2_C / (4 * math.pi * eps0 * r_m ** 2)

@reg("V/m", "field of point charge", ["q_C", "r_m"])
def e_field_point(q_C, r_m): return q_C / (4 * math.pi * eps0 * r_m ** 2)

@reg("V", "potential of point charge", ["q_C", "r_m"])
def potential_point(q_C, r_m): return q_C / (4 * math.pi * eps0 * r_m)

@reg("F", "parallel plate C = eps0 A / d", ["A_m2", "d_m", "eps_r"])
def capacitance_plate(A_m2, d_m, eps_r=1.0): return eps_r * eps0 * A_m2 / d_m

@reg("J", "capacitor energy CV^2/2", ["C_F", "V_volt"])
def capacitor_energy(C_F, V_volt): return 0.5 * C_F * V_volt ** 2

@reg("A", "Ohm I = V/R", ["V_volt", "R_ohm"])
def current_ohm(V_volt, R_ohm): return V_volt / R_ohm

@reg("ohm", "series resistance", ["r_list"])
def resistance_series(r_list): return sum(r_list)

@reg("ohm", "parallel resistance", ["r_list"])
def resistance_parallel(r_list): return 1 / sum(1 / r for r in r_list)

@reg("W", "electrical power VI", ["V_volt", "I_amp"])
def power_electrical(V_volt, I_amp): return V_volt * I_amp

@reg("T", "field of long wire mu0 I / (2 pi r)", ["I_amp", "r_m"])
def b_field_wire(I_amp, r_m): return mu0 * I_amp / (2 * math.pi * r_m)

@reg("T", "solenoid mu0 n I", ["n_per_m", "I_amp"])
def b_solenoid(n_per_m, I_amp): return mu0 * n_per_m * I_amp

@reg("N", "force on wire B I L sin(theta)", ["B_T", "I_amp", "L_m", "theta_deg"])
def force_on_wire(B_T, I_amp, L_m, theta_deg=90):
    return B_T * I_amp * L_m * math.sin(math.radians(theta_deg))

@reg("V", "induced emf -N dPhi/dt", ["N", "dPhi_Wb", "dt_s"])
def faraday_emf(N, dPhi_Wb, dt_s): return -N * dPhi_Wb / dt_s

@reg("J", "inductor energy LI^2/2", ["L_H", "I_amp"])
def inductor_energy(L_H, I_amp): return 0.5 * L_H * I_amp ** 2

@reg("ohm", "AC impedance sqrt(R^2 + (XL-XC)^2)", ["R_ohm", "XL_ohm", "XC_ohm"])
def ac_impedance(R_ohm, XL_ohm, XC_ohm): return math.sqrt(R_ohm ** 2 + (XL_ohm - XC_ohm) ** 2)

@reg("Hz", "LC resonance 1/(2pi sqrt(LC))", ["L_H", "C_F"])
def lc_resonance(L_H, C_F): return 1 / (2 * math.pi * math.sqrt(L_H * C_F))

# ---------------- relativity ----------------
@reg("1 (dimensionless)", "Lorentz gamma", ["v_m_s"])
def gamma(v_m_s): return 1 / math.sqrt(1 - (v_m_s / c) ** 2)

@reg("s", "time dilation gamma dt0", ["dt0_s", "v_m_s"])
def time_dilation(dt0_s, v_m_s): return gamma(v_m_s) * dt0_s

@reg("m", "length contraction L0/gamma", ["L0_m", "v_m_s"])
def length_contraction(L0_m, v_m_s): return L0_m / gamma(v_m_s)

@reg("J", "rest energy mc^2", ["m_kg"])
def rest_energy(m_kg): return m_kg * c ** 2

@reg("J", "total energy sqrt((pc)^2+(mc^2)^2)", ["p_kg_m_s", "m_kg"])
def total_energy(p_kg_m_s, m_kg): return math.sqrt((p_kg_m_s * c) ** 2 + (m_kg * c ** 2) ** 2)

# ---------------- quantum ----------------
@reg("J", "photon energy hf", ["f_Hz"])
def photon_energy(f_Hz): return h * f_Hz

@reg("J", "photon energy from wavelength", ["wavelength_m"])
def photon_energy_wavelength(wavelength_m): return h * c / wavelength_m

@reg("eV", "photon energy in eV from wavelength (nm)", ["wavelength_nm"])
def photon_energy_ev(wavelength_nm): return h * c / (wavelength_nm * 1e-9) / e

@reg("J", "photoelectric Kmax = hf - phi", ["f_Hz", "work_function_J"])
def photoelectric_kmax(f_Hz, work_function_J): return max(0.0, h * f_Hz - work_function_J)

@reg("m", "de Broglie lambda = h/p", ["p_kg_m_s"])
def de_broglie(p_kg_m_s): return h / p_kg_m_s

@reg("1 (dimensionless)", "uncertainty product (should be >= hbar/2)", ["dx_m", "dp_kg_m_s"])
def uncertainty_product(dx_m, dp_kg_m_s): return dx_m * dp_kg_m_s

@reg("J", "particle in box E_n = n^2 h^2/(8mL^2)", ["n", "m_kg", "L_m"])
def particle_box_energy(n, m_kg, L_m): return n ** 2 * h ** 2 / (8 * m_kg * L_m ** 2)

@reg("J", "harmonic oscillator E_n = (n+1/2) hbar omega", ["n", "omega_rad_s"])
def ho_energy(n, omega_rad_s): return (n + 0.5) * hbar * omega_rad_s

@reg("eV", "hydrogen level E_n = -13.6/n^2", ["n"])
def hydrogen_energy(n): return -Ry_eV / n ** 2

@reg("m", "Bohr radius r_n = n^2 a0", ["n"])
def bohr_radius(n): return n ** 2 * a0

@reg("m", "Rydberg wavelength 1/lambda = R(1/n1^2 - 1/n2^2)", ["n1", "n2"])
def rydberg_wavelength(n1, n2):
    Ryd = 1.09677583e7
    return 1 / (Ryd * (1 / n1 ** 2 - 1 / n2 ** 2))

@reg("m", "Wien peak lambda = b/T", ["T_K"])
def wien_peak(T_K): return 2.897771955e-3 / T_K

@reg("W", "Stefan-Boltzmann P = sigma A T^4", ["A_m2", "T_K", "emissivity"])
def stefan_boltzmann(A_m2, T_K, emissivity=1.0): return emissivity * sigma_SB * A_m2 * T_K ** 4

# ---------------- statistics / information ----------------
@reg("sigma (dimensionless)", "CHSH violation significance (S-2)/sigma, local bound S=2", ["S", "sigma_S"])
def chsh_sigma(S, sigma_S): return (S - 2.0) / sigma_S

@reg("J", "Landauer minimum kT ln2 per bit erased", ["T_K"])
def landauer_energy(T_K): return k_B * T_K * math.log(2)

@reg("J/K", "Shannon entropy of a binary source -k_B sum p log p (p = prob of 1)", ["p"])
def binary_entropy(p):
    if not 0.0 < p < 1.0:
        return 0.0
    return -k_B * (p * math.log(p) + (1 - p) * math.log(1 - p))

# ---------------- nuclear ----------------
@reg("1 (dimensionless)", "remaining fraction e^(-lambda t)", ["half_life_s", "t_s"])
def decay_fraction(half_life_s, t_s): return math.exp(-math.log(2) / half_life_s * t_s)

@reg("1/s", "lambda from half-life", ["half_life_s"])
def lambda_from_halflife(half_life_s): return math.log(2) / half_life_s

@reg("Bq", "activity lambda N", ["half_life_s", "N_atoms"])
def activity(half_life_s, N_atoms): return lambda_from_halflife(half_life_s) * N_atoms

@reg("MeV", "binding energy from mass defect (u)", ["mass_defect_u"])
def binding_energy_mev(mass_defect_u): return mass_defect_u * u_kg * c ** 2 / e / 1e6



# ── 24 Dec 2026: missing physics formulas (deep research se) ──
# Bernoulli, Poiseuille, Stokes, Compton, Schwarzschild, relativity,
# transformer, hall, drift, Rayleigh, Brewster, lens, expansion, beat,
# standing wave, rotation, impulse, collision, COM, half-life, surface tension,
# capillary, Pascal.

@reg("Pa", "Bernoulli: P2 = P1 + rho*g*(h1-h2) + 0.5*rho*(v1^2-v2^2)",
     ["P1_Pa", "rho_kg_m3", "v1_m_s", "v2_m_s", "h1_m", "h2_m", "g"])
def bernoulli_pressure(P1_Pa, rho_kg_m3, v1_m_s, v2_m_s, h1_m, h2_m, g=9.81):
    return P1_Pa + rho_kg_m3 * g * (h1_m - h2_m) + 0.5 * rho_kg_m3 * (v1_m_s ** 2 - v2_m_s ** 2)

@reg("m3/s", "Poiseuille Q = pi r^4 dP / (8 eta L)", ["radius_m", "dP_Pa", "viscosity_Pa_s", "length_m"])
def poiseuille_flow(radius_m, dP_Pa, viscosity_Pa_s, length_m):
    return math.pi * radius_m ** 4 * dP_Pa / (8 * viscosity_Pa_s * length_m)

@reg("N", "Stokes drag F = 6 pi eta r v", ["radius_m", "viscosity_Pa_s", "v_m_s"])
def stokes_drag(radius_m, viscosity_Pa_s, v_m_s):
    return 6 * math.pi * viscosity_Pa_s * radius_m * v_m_s

@reg("m", "Compton shift dlambda = (h/m_e c)(1 - cos theta)", ["angle_deg"])
def compton_shift(angle_deg):
    return h / (m_e * c) * (1 - math.cos(math.radians(angle_deg)))

@reg("m", "Schwarzschild radius r_s = 2 G M / c^2", ["mass_kg"])
def schwarzschild_radius(mass_kg):
    return 2 * G * mass_kg / c ** 2

@reg("kg*m/s", "relativistic momentum p = gamma m v", ["mass_kg", "v_m_s"])
def relativistic_momentum(mass_kg, v_m_s):
    return mass_kg * v_m_s / math.sqrt(1 - (v_m_s / c) ** 2)

@reg("m/s", "relativistic velocity add (u+v)/(1+uv/c^2)", ["u_m_s", "v_m_s"])
def relativistic_velocity_add(u_m_s, v_m_s):
    return (u_m_s + v_m_s) / (1 + u_m_s * v_m_s / c ** 2)

@reg("1", "gravitational time dilation factor 1/sqrt(1 - r_s/r)", ["mass_kg", "radius_m"])
def grav_time_dilation(mass_kg, radius_m):
    return 1 / math.sqrt(1 - 2 * G * mass_kg / (c ** 2 * radius_m))

@reg("V", "transformer V2 = V1 * N2 / N1", ["V1_volt", "N1", "N2"])
def transformer_secondary(V1_volt, N1, N2):
    return V1_volt * N2 / N1

@reg("V", "motional EMF = B L v", ["B_T", "L_m", "v_m_s"])
def motional_emf(B_T, L_m, v_m_s):
    return B_T * L_m * v_m_s

@reg("Wb", "magnetic flux = B A cos theta", ["B_T", "A_m2", "theta_deg"])
def magnetic_flux(B_T, A_m2, theta_deg=0.0):
    return B_T * A_m2 * math.cos(math.radians(theta_deg))

@reg("V", "Hall voltage V = I B / (n q d)", ["I_amp", "B_T", "n_per_m3", "q_C", "thickness_m"])
def hall_voltage(I_amp, B_T, n_per_m3, q_C, thickness_m):
    return I_amp * B_T / (n_per_m3 * q_C * thickness_m)

@reg("m/s", "drift velocity v = I / (n A q)", ["I_amp", "n_per_m3", "A_m2", "q_C"])
def drift_velocity(I_amp, n_per_m3, A_m2, q_C=e):
    return I_amp / (n_per_m3 * A_m2 * q_C)

@reg("rad", "Rayleigh angle = 1.22 lambda / D", ["wavelength_m", "diameter_m"])
def rayleigh_angle_rad(wavelength_m, diameter_m):
    return 1.22 * wavelength_m / diameter_m

@reg("deg", "Brewster angle = atan(n2/n1)", ["n1", "n2"])
def brewster_angle(n1=1.0, n2=1.5):
    return math.degrees(math.atan(n2 / n1))

@reg("1/m", "lens power P = 1/f (dioptre)", ["f_m"])
def lens_power(f_m):
    return 1 / f_m

@reg("m", "thermal expansion dL = alpha L dT", ["alpha_per_K", "L_m", "dT_K"])
def thermal_expansion(alpha_per_K, L_m, dT_K):
    return alpha_per_K * L_m * dT_K

@reg("Hz", "beat frequency |f1 - f2|", ["f1_Hz", "f2_Hz"])
def beat_frequency(f1_Hz, f2_Hz):
    return abs(f1_Hz - f2_Hz)

@reg("Hz", "standing wave f = n v / (2L)", ["n", "length_m", "wave_speed_m_s"])
def standing_wave_freq(n, length_m, wave_speed_m_s):
    return n * wave_speed_m_s / (2 * length_m)

@reg("kg*m2/s", "angular momentum L = I omega", ["I_kg_m2", "omega_rad_s"])
def angular_momentum(I_kg_m2, omega_rad_s):
    return I_kg_m2 * omega_rad_s

@reg("J", "rotational KE = 0.5 I omega^2", ["I_kg_m2", "omega_rad_s"])
def rot_kinetic_energy(I_kg_m2, omega_rad_s):
    return 0.5 * I_kg_m2 * omega_rad_s ** 2

@reg("N*s", "impulse J = F dt", ["force_N", "time_s"])
def impulse(force_N, time_s):
    return force_N * time_s

@reg("m/s", "elastic collision v1' = ((m1-m2)v1 + 2 m2 v2)/(m1+m2)",
     ["m1_kg", "m2_kg", "v1_m_s", "v2_m_s"])
def elastic_collision_v1(m1_kg, m2_kg, v1_m_s, v2_m_s):
    return ((m1_kg - m2_kg) * v1_m_s + 2 * m2_kg * v2_m_s) / (m1_kg + m2_kg)

@reg("m", "center of mass x = (m1 x1 + m2 x2)/(m1 + m2)",
     ["m1_kg", "x1_m", "m2_kg", "x2_m"])
def center_of_mass_2(m1_kg, x1_m, m2_kg, x2_m):
    return (m1_kg * x1_m + m2_kg * x2_m) / (m1_kg + m2_kg)

@reg("s", "half-life T = ln2 / lambda", ["lambda_per_s"])
def half_life_from_lambda(lambda_per_s):
    return math.log(2) / lambda_per_s

@reg("Pa", "surface tension pressure dP = 2 gamma / r", ["gamma_N_m", "radius_m"])
def surface_tension_pressure(gamma_N_m, radius_m):
    return 2 * gamma_N_m / radius_m

@reg("m", "capillary rise h = 2 gamma cos theta / (rho g r)",
     ["gamma_N_m", "theta_deg", "rho_kg_m3", "radius_m", "g"])
def capillary_rise(gamma_N_m, theta_deg, rho_kg_m3, radius_m, g=9.81):
    return 2 * gamma_N_m * math.cos(math.radians(theta_deg)) / (rho_kg_m3 * g * radius_m)

@reg("N", "Pascal F2 = F1 A2 / A1", ["F1_N", "A1_m2", "A2_m2"])
def pascal_force(F1_N, A1_m2, A2_m2):
    return F1_N * A2_m2 / A1_m2


# ---------------- cli ----------------
def main():
    import sys, json
    if len(sys.argv) < 2 or sys.argv[1] == "list":
        print(f"{len(F)} sutra:\n")
        for name in sorted(F):
            _, unit, desc, params = F[name]
            print(f"{name:28s} [{unit or '-'}]  {desc}   ({', '.join(params)})")
        return 0
    if sys.argv[1] == "run":
        name = sys.argv[2]
        if name not in F:
            print(f"ERROR: '{name}' nahi hai. `list` chalao.")
            return 2
        fn, unit, desc, params = F[name]
        kw = {}
        for a in sys.argv[3:]:
            k, v = a.split("=", 1)
            kw[k] = json.loads(v) if v.lower() in ("true", "false") else float(v)
        defaults = fn.__defaults__ or ()
        missing = [p for p in params if p not in kw and p not in defaults and p != "r_list"]
        if missing:
            print(f"ERROR: yeh chahiye: {missing}")
            return 2
        val = fn(**kw)
        print(f"{desc}\n= {val} {unit}")
        return 0
    if sys.argv[1] == "selftest":
        checks = [
            ("escape_velocity", dict(mass_kg=5.972e24, radius_m=6.371e6), 1.1186e4, 0.02),
            ("surface_gravity", dict(mass_kg=5.972e24, radius_m=6.371e6), 9.82, 0.02),
            ("rydberg_wavelength", dict(n1=1, n2=2), 1.2157e-7, 0.001),
            ("hydrogen_energy", dict(n=1), -13.6057, 0.001),
            ("wien_peak", dict(T_K=300), 9.659e-6, 0.01),
            ("stefan_boltzmann", dict(A_m2=1, T_K=300), 459.3, 0.02),
            ("gamma", dict(v_m_s=0.9 * c), 2.294, 0.01),
            ("time_dilation", dict(dt0_s=1, v_m_s=0.9 * c), 2.294, 0.01),
            ("sound_speed_air", dict(temp_C=20), 343.4, 0.01),
            ("distance_loss_db", dict(r1_m=1, r2_m=2), 6.0206, 0.001),
            ("pendulum_period", dict(length_m=1, g=9.81), 2.006, 0.01),
            ("orbital_period", dict(mass_kg=5.972e24, r_m=6.771e6), 5553, 0.02),
            ("photon_energy_ev", dict(wavelength_nm=500), 2.4797, 0.001),
            ("de_broglie", dict(p_kg_m_s=1e-24), 6.626e-10, 0.01),
            ("binding_energy_mev", dict(mass_defect_u=0.030377), 28.3, 0.02),
            ("haversine_km", dict(lat1=28.6139, lon1=77.2090, lat2=19.0760, lon2=72.8777), 1150, 0.03),
            ("critical_angle", dict(n1=1.5, n2=1.0), 41.81, 0.01),
            ("b_field_wire", dict(I_amp=10, r_m=0.05), 4e-5, 0.01),
            ("rms_speed", dict(T_K=300, m_kg=28 * 1.6605e-27), 517, 0.02),
            ("particle_box_energy", dict(n=1, m_kg=m_e, L_m=1e-9), 6.02e-20, 0.02),
            # ── 24 Dec 2026: baaki 85 formula (RULE 19 — sab tested) ──
            ("ac_impedance", dict(R_ohm=3, XL_ohm=4, XC_ohm=0), 5.0, 0.01),
            ("acceleration_from_force", dict(force_N=10, m_kg=5), 2.0, 0.01),
            ("acceleration_from_velocity", dict(v_m_s=10, u_m_s=0, time_s=2), 5.0, 0.01),
            ("activity", dict(half_life_s=1, N_atoms=1e10), 6.93147e9, 0.01),
            ("area_rect", dict(length_m=3, width_m=4), 12.0, 0.01),
            ("b_solenoid", dict(n_per_m=1000, I_amp=2), 2.513274e-3, 0.01),
            ("binary_entropy", dict(p=0.5), 9.56993e-24, 0.01),
            ("bohr_radius", dict(n=1), 5.29177e-11, 0.01),
            ("buoyancy", dict(rho_kg_m3=1000, volume_m3=0.001, g=9.81), 9.81, 0.01),
            ("capacitance_plate", dict(A_m2=1, d_m=0.001, eps_r=1), 8.85419e-9, 0.01),
            ("capacitor_energy", dict(C_F=2, V_volt=10), 100.0, 0.01),
            ("carnot_efficiency", dict(T_cold_K=300, T_hot_K=600), 0.5, 0.01),
            ("celsius_to_kelvin", dict(celsius=0), 273.15, 0.001),
            ("centripetal", dict(v_m_s=10, r_m=5), 20.0, 0.01),
            ("chsh_sigma", dict(S=2.8, sigma_S=0.1), 8.0, 0.01),
            ("conduction", dict(k_W_mK=0.5, A_m2=1, dT_K=10, L_m=0.1), 50.0, 0.01),
            ("continuity_velocity", dict(A1_m2=1, v1_m_s=2, A2_m2=0.5), 4.0, 0.01),
            ("cop_fridge", dict(T_cold_K=250, T_hot_K=300), 5.0, 0.01),
            ("coulomb_force", dict(q1_C=1e-6, q2_C=1e-6, r_m=1), 8.98755e-3, 0.01),
            ("current_ohm", dict(V_volt=12, R_ohm=4), 3.0, 0.01),
            ("decay_fraction", dict(half_life_s=10, t_s=10), 0.5, 0.01),
            ("displacement", dict(u_m_s=0, a_m_s2=2, t_s=3), 9.0, 0.01),
            ("distance_from_speed_time", dict(speed_m_s=10, time_s=3), 30.0, 0.01),
            ("doppler", dict(f_Hz=1000, v_m_s=343, v_observer_m_s=0, v_source_m_s=0), 1000.0, 0.01),
            ("e_field_point", dict(q_C=1e-9, r_m=1), 8.98755, 0.01),
            ("entropy_ideal_gas", dict(n_mol=1, Cv_J_molK=20, T1_K=300, T2_K=600, V1_m3=1, V2_m3=1), 13.86294, 0.01),
            ("faraday_emf", dict(N=10, dPhi_Wb=0.1, dt_s=0.1), -10.0, 0.01),
            ("force", dict(m_kg=5, a_m_s2=2), 10.0, 0.01),
            ("force_on_wire", dict(B_T=1, I_amp=2, L_m=1, theta_deg=90), 2.0, 0.01),
            ("friction_max", dict(mu=0.5, normal_N=100), 50.0, 0.01),
            ("fringe_spacing", dict(wavelength_m=5e-7, D_m=1, d_m=1e-3), 5e-4, 0.01),
            ("grating_angle", dict(n=1, wavelength_m=5e-7, d_m=1e-6), 30.0, 0.01),
            ("grav_force", dict(m1_kg=1, m2_kg=1, r_m=1), 6.6743e-11, 0.01),
            ("heat_energy", dict(m_kg=2, c_J_kgK=4200, dT_K=10), 84000.0, 0.01),
            ("ho_energy", dict(n=0, omega_rad_s=1e15), 5.27286e-20, 0.01),
            ("ideal_gas_pressure", dict(n_mol=1, T_K=300, V_m3=1), 2494.34, 0.01),
            ("inductor_energy", dict(L_H=1, I_amp=2), 2.0, 0.01),
            ("intensity_spherical", dict(power_W=100, r_m=10), 0.0795775, 0.01),
            ("kelvin_to_celsius", dict(kelvin=300), 26.85, 0.01),
            ("kinetic_energy", dict(m_kg=2, v_m_s=3), 9.0, 0.01),
            ("kmh_to_ms", dict(kmh=36), 10.0, 0.01),
            ("lambda_from_halflife", dict(half_life_s=10), 0.0693147, 0.01),
            ("landauer_energy", dict(T_K=300), 2.87009e-21, 0.01),
            ("latent_heat", dict(m_kg=2, L_J_kg=334000), 668000.0, 0.01),
            ("lc_resonance", dict(L_H=1e-3, C_F=1e-6), 5032.92, 0.01),
            ("length_contraction", dict(L0_m=1, v_m_s=0), 1.0, 0.01),
            ("lens_image_distance", dict(f_m=10, u_m=20), 6.66667, 0.01),
            ("magnification", dict(v_m=6, u_m=2), -3.0, 0.01),
            ("mirror_image_distance", dict(f_m=10, u_m=20), 20.0, 0.01),
            ("momentum", dict(m_kg=2, v_m_s=3), 6.0, 0.01),
            ("ms_to_kmh", dict(ms=10), 36.0, 0.01),
            ("orbital_velocity", dict(mass_kg=5.972e24, r_m=6.771e6), 7672.6, 0.01),
            ("percent_error", dict(measured=10, true_value=9), 11.1111, 0.01),
            ("photoelectric_kmax", dict(f_Hz=1e15, work_function_J=2e-19), 4.62607e-19, 0.01),
            ("photon_energy", dict(f_Hz=1e15), 6.62607e-19, 0.01),
            ("photon_energy_wavelength", dict(wavelength_m=500e-9), 3.97289e-19, 0.01),
            ("potential_energy", dict(m_kg=10, h_m=5, g=9.81), 490.5, 0.01),
            ("potential_point", dict(q_C=1e-9, r_m=1), 8.98755, 0.01),
            ("power", dict(work_J=100, time_s=2), 50.0, 0.01),
            ("power_electrical", dict(V_volt=12, I_amp=2), 24.0, 0.01),
            ("pressure_depth", dict(rho_kg_m3=1000, h_m=10, g=9.81, P0_Pa=101325), 199425.0, 0.001),
            ("projectile_range", dict(v_m_s=10, theta_deg=45, g=9.81), 10.1937, 0.01),
            ("projectile_time", dict(v_m_s=10, theta_deg=45, g=9.81), 1.4416, 0.01),
            ("resistance_parallel", dict(r_list=[2, 2]), 1.0, 0.01),
            ("resistance_series", dict(r_list=[2, 3]), 5.0, 0.01),
            ("rest_energy", dict(m_kg=1), 8.98755e16, 0.01),
            ("reynolds", dict(rho_kg_m3=1000, v_m_s=1, D_m=0.1, mu_Pa_s=0.001), 100000.0, 0.01),
            ("snell_angle", dict(n1=1, theta1_deg=30, n2=1.5), 19.4712, 0.01),
            ("speed_from_distance_time", dict(distance_m=100, time_s=10), 10.0, 0.01),
            ("spl_db", dict(p_Pa=0.02), 60.0, 0.01),
            ("spring_period", dict(m_kg=1, k_N_m=10), 1.98692, 0.01),
            ("string_speed", dict(tension_N=100, mu_kg_m=0.01), 100.0, 0.01),
            ("time_from_distance_speed", dict(distance_m=100, speed_m_s=10), 10.0, 0.01),
            ("torque", dict(force_N=10, r_m=2, theta_deg=90), 20.0, 0.01),
            ("total_energy", dict(p_kg_m_s=0, m_kg=1), 8.98755e16, 0.01),
            ("uncertainty_product", dict(dx_m=1e-10, dp_kg_m_s=1e-24), 1e-34, 0.01),
            ("velocity_final", dict(u_m_s=0, a_m_s2=2, t_s=3), 6.0, 0.01),
            ("velocity_squared", dict(u_m_s=0, a_m_s2=2, s_m=9), 6.0, 0.01),
            ("voltage_ohm", dict(I_amp=2, R_ohm=5), 10.0, 0.01),
            ("volume_box", dict(length_m=2, width_m=3, height_m=4), 24.0, 0.01),
            ("wave_speed", dict(f_Hz=100, wavelength_m=2), 200.0, 0.01),
            ("wavelength_from_freq", dict(v_m_s=343, f_Hz=343), 1.0, 0.01),
            ("work", dict(force_N=10, distance_m=2), 20.0, 0.01),
            # ── 24 Dec 2026: 28 naye formula (missing physics) ──
            ("density", dict(mass_kg=10, volume_m3=2), 5.0, 1e-9),
            ("bernoulli_pressure", dict(P1_Pa=100000, rho_kg_m3=1000, v1_m_s=1, v2_m_s=2, h1_m=0, h2_m=0), 98500.0, 1e-6),
            ("poiseuille_flow", dict(radius_m=0.001, dP_Pa=100, viscosity_Pa_s=0.001, length_m=1), 3.92699e-8, 1e-3),
            ("stokes_drag", dict(radius_m=1e-5, viscosity_Pa_s=1e-3, v_m_s=1e-4), 1.88496e-11, 1e-3),
            ("compton_shift", dict(angle_deg=90), 2.42631e-12, 1e-3),
            ("schwarzschild_radius", dict(mass_kg=1.9885e30), 2953.25, 1e-3),
            ("relativistic_momentum", dict(mass_kg=1, v_m_s=0.6 * c), 2.24844e8, 1e-3),
            ("relativistic_velocity_add", dict(u_m_s=0.5 * c, v_m_s=0.5 * c), 2.39834e8, 1e-3),
            ("grav_time_dilation", dict(mass_kg=2.8e30, radius_m=1.2e4), 1.2370, 1e-3),
            ("transformer_secondary", dict(V1_volt=240, N1=1000, N2=100), 24.0, 1e-9),
            ("motional_emf", dict(B_T=1, L_m=1, v_m_s=1), 1.0, 1e-9),
            ("magnetic_flux", dict(B_T=1, A_m2=1, theta_deg=60), 0.5, 1e-9),
            ("hall_voltage", dict(I_amp=1, B_T=1, n_per_m3=1e20, q_C=e, thickness_m=1e-3), 62.415, 1e-3),
            ("drift_velocity", dict(I_amp=1, n_per_m3=1e20, A_m2=1e-6), 62415.1, 1e-3),
            ("rayleigh_angle_rad", dict(wavelength_m=550e-9, diameter_m=1e-3), 6.71e-4, 1e-3),
            ("brewster_angle", dict(n1=1.0, n2=1.5), 56.3099, 1e-3),
            ("lens_power", dict(f_m=0.5), 2.0, 1e-9),
            ("thermal_expansion", dict(alpha_per_K=1.2e-5, L_m=1, dT_K=100), 1.2e-3, 1e-9),
            ("beat_frequency", dict(f1_Hz=440, f2_Hz=442), 2.0, 1e-9),
            ("standing_wave_freq", dict(n=1, length_m=1, wave_speed_m_s=100), 50.0, 1e-9),
            ("angular_momentum", dict(I_kg_m2=2, omega_rad_s=3), 6.0, 1e-9),
            ("rot_kinetic_energy", dict(I_kg_m2=2, omega_rad_s=3), 9.0, 1e-9),
            ("impulse", dict(force_N=10, time_s=0.5), 5.0, 1e-9),
            ("elastic_collision_v1", dict(m1_kg=1, m2_kg=1, v1_m_s=1, v2_m_s=0), 0.0, 1e-9),
            ("center_of_mass_2", dict(m1_kg=1, x1_m=0, m2_kg=1, x2_m=10), 5.0, 1e-9),
            ("half_life_from_lambda", dict(lambda_per_s=math.log(2)), 1.0, 1e-9),
            ("surface_tension_pressure", dict(gamma_N_m=0.072, radius_m=1e-3), 144.0, 1e-3),
            ("capillary_rise", dict(gamma_N_m=0.072, theta_deg=0, rho_kg_m3=1000, radius_m=1e-3), 0.014678, 1e-3),
            ("pascal_force", dict(F1_N=100, A1_m2=1, A2_m2=10), 1000.0, 1e-9),
        ]
        bad = 0
        for name, kw, expect, tol in checks:
            got = F[name][0](**kw)
            ok = abs(got - expect) <= abs(expect) * tol
            bad += 0 if ok else 1
            print(f"{'PASS' if ok else 'FAIL'} {name:26s} got={got:.6g} expect={expect:.6g}")
        print(f"\n{len(checks) - bad}/{len(checks)} pass")
        return 0 if bad == 0 else 1
    print("commands: list | run <name> k=v ... | selftest")
    return 1


def _help() -> None:
    print("use: python3 physics.py selftest | list | run <formula> k=v ...")


if __name__ == "__main__":
    import sys as _sys
    if len(_sys.argv) > 1 and _sys.argv[1] in ("-h", "--help"):
        _help()
        raise SystemExit(0)
    raise SystemExit(main())
