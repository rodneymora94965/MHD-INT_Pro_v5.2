# VERSION PUBLICA (AGPL-3.0): base reducida a 47 planetas (8 del Sistema Solar + 39
# exoplanetas con datos de publicaciones). En dic-2026 se quitaron 2 duplicados
# y se agregaron Gliese 12 b y LHS 1140 b con datos del NASA Exoplanet Archive. La base completa esta en las versiones STANDARD y PRO
# (solariscore.com.co).
import numpy as np

# ============================================================================
# CORRECCIÓN v4.1 (auditoría 2026-07-22):
# (1) 23 de 47 planetas tenían w_estrella con el exponente del signo
#     invertido (ej. 2.9e6 en vez de 2.9e-6), lo cual invierte el signo del
#     torque magnético en calcular_torque_magnetico_numba(). Afectaba a los
#     8 planetas del Sistema Solar + 15 exoplanetas.
# (2) 36 de 47 planetas tenían B_p_inicial con el mismo bug de exponente
#     invertido (ej. 3.1e5 T en vez de 3.1e-5 T para la Tierra). Confirmado
#     por validar_todos(): tras corregir, B_inicial de Tierra y Júpiter
#     coinciden exactamente con los valores reales en validacion.py
#     (0.31 G y 4.2 G respectivamente).
# ============================================================================

ESTRELLAS = {
    "Sol": {"tipo_espectral": "G2V", "masa": 1.0 * 1.98847e30},
    "Próxima_Centauri": {"tipo_espectral": "M5.5V", "masa": 0.12 * 1.98847e30},
    "GJ_1132": {"tipo_espectral": "M3.5V", "masa": 0.18 * 1.98847e30},
    "WASP_12": {"tipo_espectral": "F8V", "masa": 1.35 * 1.98847e30},
    "TRAPPIST_1": {"tipo_espectral": "M8V", "masa": 0.089 * 1.98847e30},
    "Kepler_442": {"tipo_espectral": "K5V", "masa": 0.61 * 1.98847e30},
    "Kepler_452": {"tipo_espectral": "G2V", "masa": 1.04 * 1.98847e30},
    "GJ_581": {"tipo_espectral": "M3V", "masa": 0.31 * 1.98847e30},
    "HD_209458": {"tipo_espectral": "F8V", "masa": 1.20 * 1.98847e30},
    "HD_189733": {"tipo_espectral": "K1V", "masa": 0.80 * 1.98847e30},
    "Barnard": {"tipo_espectral": "M4V", "masa": 0.16 * 1.98847e30},
    "GJ_273": {"tipo_espectral": "M3.5V", "masa": 0.29 * 1.98847e30},
    "Teegarden": {"tipo_espectral": "M7V", "masa": 0.089 * 1.98847e30},
    "Wolf_1061": {"tipo_espectral": "M3V", "masa": 0.25 * 1.98847e30},
    "Gliese_667": {"tipo_espectral": "M2V", "masa": 0.33 * 1.98847e30},
    "Gliese_832": {"tipo_espectral": "M1.5V", "masa": 0.45 * 1.98847e30},
    "Kepler_186": {"tipo_espectral": "M1V", "masa": 0.48 * 1.98847e30},
    "Kepler_62": {"tipo_espectral": "K2V", "masa": 0.69 * 1.98847e30},
    "Kepler_69": {"tipo_espectral": "G4V", "masa": 0.81 * 1.98847e30},
    "Kepler_22": {"tipo_espectral": "G5V", "masa": 0.97 * 1.98847e30},
    "Kepler_1649": {"tipo_espectral": "M5V", "masa": 0.20 * 1.98847e30},
    "TOI_700": {"tipo_espectral": "M2V", "masa": 0.41 * 1.98847e30},
    "Tau_Ceti": {"tipo_espectral": "G8V", "masa": 0.78 * 1.98847e30},
    "GJ_180": {"tipo_espectral": "M2V", "masa": 0.39 * 1.98847e30},
    "GJ_422": {"tipo_espectral": "M2V", "masa": 0.40 * 1.98847e30},
    "K2_18": {"tipo_espectral": "M2.5V", "masa": 0.36 * 1.98847e30},
    "HD_40307": {"tipo_espectral": "K2.5V", "masa": 0.75 * 1.98847e30},
    "HD_85512": {"tipo_espectral": "K5V", "masa": 0.69 * 1.98847e30},
    "GJ_1214": {"tipo_espectral": "M4.5V", "masa": 0.15 * 1.98847e30},
    "55_Cancri": {"tipo_espectral": "G8V", "masa": 0.90 * 1.98847e30},
    "WASP_17": {"tipo_espectral": "F6V", "masa": 1.20 * 1.98847e30},
    "WASP_39": {"tipo_espectral": "G8V", "masa": 0.93 * 1.98847e30},
    "CoRoT_7": {"tipo_espectral": "G9V", "masa": 0.91 * 1.98847e30},
    "K2_3": {"tipo_espectral": "M0V", "masa": 0.55 * 1.98847e30},
    "HD_219134": {"tipo_espectral": "K3V", "masa": 0.78 * 1.98847e30},
    "GJ_3293": {"tipo_espectral": "M2.5V", "masa": 0.40 * 1.98847e30},
    "Gliese_12": {"tipo_espectral": "M4V", "masa": 0.255 * 1.98847e30},
    "LHS_1140": {"tipo_espectral": "M4.5V", "masa": 0.1844 * 1.98847e30},
    "HD_40307": {"tipo_espectral": "K2.5V", "masa": 0.77 * 1.98847e30},
    "GJ_581": {"tipo_espectral": "M3V", "masa": 0.31 * 1.98847e30},
}

E_INICIAL_SISTEMA_SOLAR = {
    "Mercurio": 0.2056, "Venus": 0.0068, "Tierra": 0.0167, "Marte": 0.0934,
    "Jupiter": 0.0489, "Saturno": 0.0565, "Urano": 0.0457, "Neptuno": 0.0113,
}

# F_XUV_inicial=0.005 W/m2 (orden de magnitud del flujo XUV solar en calma
# segun Ribas et al. 2005). Con este valor la Tierra retiene ~72% de su
# atmosfera en 4.5 Gyr y Venus la retiene casi entera. Marte SI pierde la
# suya por completo (eficiencia de escape mayor, 0.5, y gravedad menor) --
# cualitativamente consistente con la perdida atmosferica real de Marte,
# aunque el modelo la predice en escalas de tiempo mas rapidas de lo
# geologicamente real. Gap documentado (igual que el caso de Jupiter en el
# modelo termico): requeriria calibrar eficiencia_escape especificamente
# contra un dato real de perdida atmosferica marciana.
PLANETAS = {
    "Mercurio": {"M": 3.285e23, "R_p": 2.439e6, "inercia": 0.35, "densidad_nucleo": 8000.0, "difusividad": 1.0, "a_inicial": 0.387 * 1.495978707e11, "w_p_inicial": 1.240e-6, "B_p_inicial": 1.95e-7, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Terrestre", "descripcion": "Planeta más cercano al Sol - Campo magnético débil (B dipolar 195 nT, Anderson et al. 2011; corregido oct-2026, antes 40 veces menor)", "estrella": "Sol"},
    "Venus": {"M": 4.867e24, "R_p": 6.052e6, "inercia": 0.33, "densidad_nucleo": 9500.0, "difusividad": 1.3, "a_inicial": 0.723 * 1.495978707e11, "w_p_inicial": -2.99e-7, "B_p_inicial": 1.0e-8, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Terrestre", "descripcion": "Rotación lenta - Sin campo magnético global", "estrella": "Sol",
              "R_core": 3.20e6, "T_cmb_inicial_K": 4200.0, "T_manto_inicial_K": 2100.0, "Q_cmb_hoy_W": 1.0e12,
              "k_manto": 3.5, "regimen_tectonico": 0, "albedo": 0.75,
              "M_atm_inicial": 4.8e20, "F_XUV_inicial": 0.005, "eficiencia_escape": 0.05,
              "eps_inicial_deg": 2.64, "eps_conocido": True},
    "Tierra": {"M": 5.972e24, "R_p": 6.371e6, "inercia": 0.33, "densidad_nucleo": 10000.0, "difusividad": 1.2, "a_inicial": 1.0 * 1.495978707e11, "w_p_inicial": 7.292e-5, "B_p_inicial": 3.1e-5, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Terrestre", "descripcion": "Planeta de validación - Caso Tierra", "estrella": "Sol",
              "R_core": 3.485e6, "T_cmb_inicial_K": 4000.0, "T_manto_inicial_K": 2000.0, "Q_cmb_hoy_W": 4.5e12,
              "k_manto": 3.0, "regimen_tectonico": 1, "albedo": 0.3,
              "M_atm_inicial": 5.15e18, "F_XUV_inicial": 0.005, "eficiencia_escape": 0.15,
              "eps_inicial_deg": 23.44, "eps_conocido": True},
    "Marte": {"M": 6.417e23, "R_p": 3.389e6, "inercia": 0.36, "densidad_nucleo": 7000.0, "difusividad": 1.4, "a_inicial": 1.524 * 1.495978707e11, "w_p_inicial": 7.088e-5, "B_p_inicial": 1.0e-8, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Terrestre", "descripcion": "Campo magnético remanente - Atmósfera delgada", "estrella": "Sol",
              "R_core": 1.83e6, "T_cmb_inicial_K": 1950.0, "T_manto_inicial_K": 1200.0, "Q_cmb_hoy_W": 1.0e12,
              "k_manto": 2.5, "regimen_tectonico": 0, "albedo": 0.25,
              "M_atm_inicial": 2.5e16, "F_XUV_inicial": 0.005, "eficiencia_escape": 0.5,
              "eps_inicial_deg": 25.19, "eps_conocido": True},
    "Jupiter": {"M": 1.898e27, "R_p": 6.991e7, "inercia": 0.25, "densidad_nucleo": 12000.0, "difusividad": 2.5, "a_inicial": 5.203 * 1.495978707e11, "w_p_inicial": 1.758e-4, "B_p_inicial": 4.2e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Gigante gaseoso", "descripcion": "Campo magnético más fuerte del Sistema Solar", "estrella": "Sol",
              # GAP DOCUMENTADO: la ley de Christensen & Aubert (2006) fue derivada para
              # nucleos de hierro liquido; el hidrogeno metalico de Jupiter tiene propiedades
              # distintas. Estos valores permiten correr el modelo termico sin crashear, pero
              # el resultado NO esta validado cuantitativamente para gigantes gaseosos -- usar
              # solo como control cualitativo, igual que en v4.1.
              "R_core": 1.0e7, "T_cmb_inicial_K": 15000.0, "T_manto_inicial_K": 10000.0, "Q_cmb_hoy_W": 1.0e14,
              "k_manto": 3.0, "regimen_tectonico": 1, "albedo": 0.5,
              "eps_inicial_deg": 3.13, "eps_conocido": True},
    "Saturno": {"M": 5.683e26, "R_p": 5.823e7, "inercia": 0.26, "densidad_nucleo": 11000.0, "difusividad": 2.2, "a_inicial": 9.537 * 1.495978707e11, "w_p_inicial": 1.621e-4, "B_p_inicial": 2.1e-5, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Gigante gaseoso", "descripcion": "Campo magnético moderado - Anillos", "estrella": "Sol"},
    "Urano": {"M": 8.681e25, "R_p": 2.536e7, "inercia": 0.27, "densidad_nucleo": 10000.0, "difusividad": 2.0, "a_inicial": 19.191 * 1.495978707e11, "w_p_inicial": -1.01238e-4, "B_p_inicial": 2.3e-5, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Gigante de hielo", "descripcion": "Campo magnético inclinado - Rotación inversa", "estrella": "Sol",
              "eps_inicial_deg": 97.77, "eps_conocido": True},
    "Neptuno": {"M": 1.024e26, "R_p": 2.462e7, "inercia": 0.27, "densidad_nucleo": 10500.0, "difusividad": 2.1, "a_inicial": 30.07 * 1.495978707e11, "w_p_inicial": 1.083e-4, "B_p_inicial": 1.5e-5, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "Gigante de hielo", "descripcion": "Vientos más rápidos del Sistema Solar", "estrella": "Sol"},
    "Proxima_b": {"M": 7.0e24, "R_p": 6.56e6, "inercia": 0.33, "densidad_nucleo": 7500.0, "difusividad": 1.5, "a_inicial": 0.0485 * 1.495978707e11, "w_p_inicial": 6.48e-6, "B_p_inicial": 1.5e-4, "rho_sw": 1.0e-18, "v_sw": 3.5e5, "w_estrella": 5.0e-6, "tipo_planeta": "Terrestre", "descripcion": "Candidato habitable - Enana M", "estrella": "Próxima_Centauri", "e_inicial": 0.020},
    "GJ_1132b": {"M": 9.914e24, "R_p": 7.199e6, "inercia": 0.32, "densidad_nucleo": 7200.0, "difusividad": 1.6, "a_inicial": 0.01570 * 1.495978707e11, "w_p_inicial": 4.4645e-5, "B_p_inicial": 1.0e-4, "rho_sw": 2.0e-18, "v_sw": 4.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "Terrestre", "descripcion": "SuperTierra cercana [M, R, a y P reales; corregido auditoria oct-2026]", "estrella": "GJ_1132", "e_inicial": 0.0118},
    "WASP_12b": {"M": 2.68e27, "R_p": 1.27e8, "inercia": 0.25, "densidad_nucleo": 11000.0, "difusividad": 2.0, "a_inicial": 0.023 * 1.495978707e11, "w_p_inicial": 6.66e-5, "B_p_inicial": 5.0e-3, "rho_sw": 5.0e-19, "v_sw": 5.0e5, "w_estrella": 3.0e-6, "tipo_planeta": "Hot Jupiter", "descripcion": "Hot Jupiter extremo", "estrella": "WASP_12", "e_inicial": 0.003},
    "TRAPPIST_1e": {"M": 0.77 * 5.972e24, "R_p": 0.92 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7200.0, "difusividad": 1.4, "a_inicial": 0.02925 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.3e-4, "rho_sw": 3.0e-18, "v_sw": 3.0e5, "w_estrella": 5.0e-6, "tipo_planeta": "Terrestre", "descripcion": "TRAPPIST-1 - Zona habitable (a = 0,02925 UA, Agol et al. 2021; corregido oct-2026, antes 0,0282)", "estrella": "TRAPPIST_1", "e_inicial": 0.005},
    "Kepler_442b": {"M": 2.34 * 5.972e24, "R_p": 1.34 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8200.0, "difusividad": 1.7, "a_inicial": 0.41 * 1.495978707e11, "w_p_inicial": 6.5e-6, "B_p_inicial": 1.3e-4, "rho_sw": 1.0e-19, "v_sw": 3.5e5, "w_estrella": 2.5e-6, "tipo_planeta": "Terrestre", "descripcion": "Super-Tierra - Candidato habitable", "estrella": "Kepler_442"},
    "Kepler_452b": {"M": 5.0 * 5.972e24, "R_p": 1.63 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8500.0, "difusividad": 1.8, "a_inicial": 1.05 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.5e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Primer planeta del tamaño de la Tierra en zona habitable", "estrella": "Kepler_452"},
    "GJ_581c": {"M": 5.6 * 5.972e24, "R_p": 1.7 * 6.371e6, "inercia": 0.31, "densidad_nucleo": 8600.0, "difusividad": 1.8, "a_inicial": 0.07 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.4e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "GJ 581 - Super-Tierra en zona habitable", "estrella": "GJ_581"},
    "HD_209458b": {"M": 0.69 * 1.898e27, "R_p": 1.38 * 6.9911e7, "inercia": 0.25, "densidad_nucleo": 11000.0, "difusividad": 2.2, "a_inicial": 0.047 * 1.495978707e11, "w_p_inicial": 8.0e-5, "B_p_inicial": 4.0e-3, "rho_sw": 5.0e-19, "v_sw": 5.0e5, "w_estrella": 3.0e-6, "tipo_planeta": "Hot Jupiter", "descripcion": "Hot Jupiter - Atmósfera en evaporación", "estrella": "HD_209458", "e_inicial": 0.015},
    "HD_189733b": {"M": 1.13 * 1.898e27, "R_p": 1.14 * 6.9911e7, "inercia": 0.25, "densidad_nucleo": 11500.0, "difusividad": 2.3, "a_inicial": 0.031 * 1.495978707e11, "w_p_inicial": 9.0e-5, "B_p_inicial": 4.5e-3, "rho_sw": 5.0e-19, "v_sw": 5.0e5, "w_estrella": 3.0e-6, "tipo_planeta": "Hot Jupiter", "descripcion": "Hot Jupiter - Color azul profundo", "estrella": "HD_189733", "e_inicial": 0.0041},
    "Barnard_b": {"M": 3.2 * 5.972e24, "R_p": 1.4 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8200.0, "difusividad": 1.7, "a_inicial": 0.4 * 1.495978707e11, "w_p_inicial": 5.0e-6, "B_p_inicial": 1.0e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "Estrella de Barnard - Planeta super-Tierra", "estrella": "Barnard"},
    "GJ_273b": {"M": 2.9 * 5.972e24, "R_p": 1.35 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8000.0, "difusividad": 1.6, "a_inicial": 0.09 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.1e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "GJ 273 - Planeta en zona habitable", "estrella": "GJ_273"},
    "Teegarden_b": {"M": 1.05 * 5.972e24, "R_p": 1.02 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7600.0, "difusividad": 1.5, "a_inicial": 0.025 * 1.495978707e11, "w_p_inicial": 1.0e-5, "B_p_inicial": 1.1e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "Terrestre", "descripcion": "Teegarden - Candidato habitable", "estrella": "Teegarden", "e_inicial": 0.030},
    "Teegarden_c": {"M": 1.11 * 5.972e24, "R_p": 1.04 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7700.0, "difusividad": 1.5, "a_inicial": 0.044 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.0e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "Terrestre", "descripcion": "Teegarden - Segundo planeta", "estrella": "Teegarden", "e_inicial": 0.040},
    "Wolf_1061c": {"M": 4.3 * 5.972e24, "R_p": 1.5 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8400.0, "difusividad": 1.7, "a_inicial": 0.09 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "Wolf 1061 - Candidato habitable", "estrella": "Wolf_1061"},
    "Gliese_667Cc": {"M": 4.5 * 5.972e24, "R_p": 1.55 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8400.0, "difusividad": 1.7, "a_inicial": 0.12 * 1.495978707e11, "w_p_inicial": 6.5e-6, "B_p_inicial": 1.2e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "Uno de los mejores candidatos habitables", "estrella": "Gliese_667"},
    "Gliese_832c": {"M": 5.4 * 5.972e24, "R_p": 1.65 * 6.371e6, "inercia": 0.31, "densidad_nucleo": 8500.0, "difusividad": 1.8, "a_inicial": 0.16 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.3e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "Gliese 832 - Super-Tierra en zona habitable", "estrella": "Gliese_832"},
    "Kepler_186f": {"M": 1.44 * 5.972e24, "R_p": 1.17 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7900.0, "difusividad": 1.6, "a_inicial": 0.39 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 1.0e-19, "v_sw": 3.5e5, "w_estrella": 2.5e-6, "tipo_planeta": "Terrestre", "descripcion": "Primer exoplaneta en zona habitable", "estrella": "Kepler_186"},
    "Kepler_62f": {"M": 2.8 * 5.972e24, "R_p": 1.41 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8000.0, "difusividad": 1.6, "a_inicial": 0.72 * 1.495978707e11, "w_p_inicial": 5.5e-6, "B_p_inicial": 1.1e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Candidato habitable - Sistema Kepler-62", "estrella": "Kepler_62"},
    "Kepler_69c": {"M": 2.5 * 5.972e24, "R_p": 1.35 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8100.0, "difusividad": 1.6, "a_inicial": 0.64 * 1.495978707e11, "w_p_inicial": 5.8e-6, "B_p_inicial": 1.0e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Candidato habitable - Super-Tierra", "estrella": "Kepler_69"},
    "Kepler_22b": {"M": 2.4 * 5.972e24, "R_p": 1.32 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8000.0, "difusividad": 1.6, "a_inicial": 0.85 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Primer exoplaneta en zona habitable confirmado", "estrella": "Kepler_22"},
    "Kepler_1649c": {"M": 1.06 * 5.972e24, "R_p": 1.02 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7600.0, "difusividad": 1.5, "a_inicial": 0.06 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.1e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "Terrestre", "descripcion": "Similar a Tierra en tamaño y flujo", "estrella": "Kepler_1649"},
    "TOI_700d": {"M": 1.72 * 5.972e24, "R_p": 1.19 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 7900.0, "difusividad": 1.6, "a_inicial": 0.16 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "Terrestre", "descripcion": "TOI-700 - Candidato habitable", "estrella": "TOI_700"},
    "Tau_Ceti_e": {"M": 4.3 * 5.972e24, "R_p": 1.5 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8400.0, "difusividad": 1.7, "a_inicial": 0.55 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 5.0e-21, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Tau Ceti - Sistema cercano con múltiples planetas", "estrella": "Tau_Ceti"},
    "GJ_180_b": {"M": 3.0 * 5.972e24, "R_p": 1.38 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8100.0, "difusividad": 1.6, "a_inicial": 0.12 * 1.495978707e11, "w_p_inicial": 6.5e-6, "B_p_inicial": 1.1e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "GJ 180 - Zona habitable", "estrella": "GJ_180"},
    "GJ_422_b": {"M": 3.5 * 5.972e24, "R_p": 1.42 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8200.0, "difusividad": 1.6, "a_inicial": 0.15 * 1.495978707e11, "w_p_inicial": 6.0e-6, "B_p_inicial": 1.1e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "GJ 422 - Cercano, zona habitable", "estrella": "GJ_422"},
    "K2_18b": {"M": 8.6 * 5.972e24, "R_p": 2.6 * 6.371e6, "inercia": 0.30, "densidad_nucleo": 7500.0, "difusividad": 1.6, "a_inicial": 0.14 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.2e-4, "rho_sw": 1.0e-19, "v_sw": 3.5e5, "w_estrella": 2.5e-6, "tipo_planeta": "SubNeptuno", "descripcion": "K2-18 - Sub-Neptuno con agua", "estrella": "K2_18"},
    "K2_18c": {"M": 5.0 * 5.972e24, "R_p": 1.8 * 6.371e6, "inercia": 0.31, "densidad_nucleo": 8200.0, "difusividad": 1.7, "a_inicial": 0.15 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.0e-4, "rho_sw": 1.0e-19, "v_sw": 3.5e5, "w_estrella": 2.5e-6, "tipo_planeta": "SuperTierra", "descripcion": "K2-18 - Planeta compañero", "estrella": "K2_18"},
    "HD_40307g": {"M": 7.1 * 5.972e24, "R_p": 1.8 * 6.371e6, "inercia": 0.31, "densidad_nucleo": 8700.0, "difusividad": 1.8, "a_inicial": 0.22 * 1.495978707e11, "w_p_inicial": 8.0e-6, "B_p_inicial": 1.6e-4, "rho_sw": 5.0e-19, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Super-Tierra - Zona habitable", "estrella": "HD_40307"},
    "HD_85512b": {"M": 3.6 * 5.972e24, "R_p": 1.45 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8200.0, "difusividad": 1.6, "a_inicial": 0.26 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.3e-4, "rho_sw": 5.0e-19, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Candidato habitable - Super-Tierra", "estrella": "HD_85512"},
    "GJ_1214b": {"M": 6.6 * 5.972e24, "R_p": 2.7 * 6.371e6, "inercia": 0.30, "densidad_nucleo": 7500.0, "difusividad": 1.6, "a_inicial": 0.014 * 1.495978707e11, "w_p_inicial": 1.3e-5, "B_p_inicial": 1.0e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SubNeptuno", "descripcion": "Mundo acuático - Sub-Neptuno", "estrella": "GJ_1214"},
    "55_Cancri_e": {"M": 8.6 * 5.972e24, "R_p": 2.0 * 6.371e6, "inercia": 0.30, "densidad_nucleo": 8800.0, "difusividad": 1.8, "a_inicial": 0.015 * 1.495978707e11, "w_p_inicial": 1.4e-5, "B_p_inicial": 1.5e-4, "rho_sw": 5.0e-19, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Super-Tierra - Diamante posible", "estrella": "55_Cancri"},
    "WASP_17b": {"M": 0.48 * 1.898e27, "R_p": 1.99 * 6.9911e7, "inercia": 0.24, "densidad_nucleo": 10000.0, "difusividad": 2.0, "a_inicial": 0.05 * 1.495978707e11, "w_p_inicial": 7.5e-5, "B_p_inicial": 3.5e-3, "rho_sw": 5.0e-19, "v_sw": 5.0e5, "w_estrella": 3.0e-6, "tipo_planeta": "Hot Jupiter", "descripcion": "Hot Jupiter - Órbita retrógrada", "estrella": "WASP_17", "e_inicial": 0.020},
    "WASP_39b": {"M": 0.28 * 1.898e27, "R_p": 1.27 * 6.9911e7, "inercia": 0.25, "densidad_nucleo": 10000.0, "difusividad": 2.0, "a_inicial": 0.05 * 1.495978707e11, "w_p_inicial": 7.0e-5, "B_p_inicial": 3.0e-3, "rho_sw": 5.0e-19, "v_sw": 5.0e5, "w_estrella": 3.0e-6, "tipo_planeta": "Hot Jupiter", "descripcion": "Hot Jupiter - Atmósfera con agua", "estrella": "WASP_39", "e_inicial": 0.010},
    "CoRoT_7b": {"M": 4.8 * 5.972e24, "R_p": 1.6 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8500.0, "difusividad": 1.7, "a_inicial": 0.017 * 1.495978707e11, "w_p_inicial": 1.2e-5, "B_p_inicial": 1.5e-4, "rho_sw": 5.0e-19, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Super-Tierra - Lava en superficie", "estrella": "CoRoT_7"},
    "K2_3d": {"M": 2.0 * 5.972e24, "R_p": 1.2 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 7800.0, "difusividad": 1.6, "a_inicial": 0.12 * 1.495978707e11, "w_p_inicial": 6.5e-6, "B_p_inicial": 1.1e-4, "rho_sw": 1.0e-19, "v_sw": 3.5e5, "w_estrella": 2.5e-6, "tipo_planeta": "SuperTierra", "descripcion": "K2-3 - Zona habitable", "estrella": "K2_3", "e_inicial": 0.020},
    "HD_219134b": {"M": 4.74 * 5.972e24, "R_p": 1.6 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8500.0, "difusividad": 1.7, "a_inicial": 0.038 * 1.495978707e11, "w_p_inicial": 1.0e-5, "B_p_inicial": 1.5e-4, "rho_sw": 5.0e-19, "v_sw": 4.0e5, "w_estrella": 2.9e-6, "tipo_planeta": "SuperTierra", "descripcion": "Super-Tierra - Tránsito múltiple", "estrella": "HD_219134"},
    "GJ_3293b": {"M": 23.54 * 5.972e24, "R_p": 4.6 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8100.0, "difusividad": 1.6, "a_inicial": 0.14339 * 1.495978707e11, "w_p_inicial": 6.5e-6, "B_p_inicial": 1.2e-4, "rho_sw": 2.0e-18, "v_sw": 3.0e5, "w_estrella": 4.0e-6, "tipo_planeta": "SubNeptuno", "descripcion": "GJ 3293 - Neptuno en zona habitable [M min y a reales, R estimado; corregido auditoria oct-2026]", "estrella": "GJ_3293"},
    # Agregados el 18-dic-2026 (de 45 a 47): datos del NASA Exoplanet Archive (pscomppars).
    "Gliese_12b": {"M": 0.95 * 5.972e24, "R_p": 0.93 * 6.371e6, "inercia": 0.33, "densidad_nucleo": 10000.0, "difusividad": 1.2, "a_inicial": 0.067 * 1.495978707e11, "w_p_inicial": 5.6986e-06, "B_p_inicial": 1.0e-4, "rho_sw": 1.0e-18, "v_sw": 3.5e5, "w_estrella": 3.0e-6, "tipo_planeta": "Terrestre", "descripcion": "Gliese 12 b - Terrestre templado a 40 años luz, estudiado por JWST [NASA Exoplanet Archive dic-2026; e poco restringida]", "estrella": "Gliese_12", "e_inicial": 0.24, "fuente_orbital": "real"},
    "LHS_1140b": {"M": 5.60 * 5.972e24, "R_p": 1.73 * 6.371e6, "inercia": 0.32, "densidad_nucleo": 8200.0, "difusividad": 1.7, "a_inicial": 0.0946 * 1.495978707e11, "w_p_inicial": 7.0e-6, "B_p_inicial": 1.1e-4, "rho_sw": 1.0e-18, "v_sw": 3.5e5, "w_estrella": 3.0e-6, "tipo_planeta": "SuperTierra", "descripcion": "LHS 1140 b - Supertierra templada, posible océano, estudiada por JWST [NASA Exoplanet Archive dic-2026]", "estrella": "LHS_1140", "e_inicial": 0.043, "fuente_orbital": "real"},
}

# ============================================================================
# NUEVO v5.2: parámetros térmicos estimados para exoplanetas sin dato real
# ----------------------------------------------------------------------------
# Solo Venus, Tierra, Marte y Júpiter (arriba) tienen R_core/T_cmb_inicial_K/
# T_manto_inicial_K/Q_cmb_hoy_W/k_manto/regimen_tectonico/albedo puestos a
# mano, calibrados o tomados de datos reales. Los 43 planetas restantes no
# tenían estos campos: si alguien activaba el modelo térmico sobre ellos,
# el motor corría con los defaults genéricos de termica.py/engine.py
# (iguales para cualquier planeta), no con nada derivado de sus propios
# M/R_p/tipo_planeta.
#
# Lo de abajo NO es un ajuste físico nuevo -- es una tabla de valores por
# categoría de planeta, con una advertencia honesta sobre qué tan sólido es
# cada campo:
#
#   - ratio_core (R_core/R_p): SÓLIDO para terrestres. Venus/Tierra/Marte
#     dan 0.529/0.547/0.540 -- consistente, se promedia a 0.54. Para
#     gigantes se reutiliza el ratio de Júpiter (0.143), que en el propio
#     bloque de Júpiter arriba ya está documentado como valor de
#     calibración, no un núcleo físico real -- para SubNeptuno/Gigante de
#     hielo es una extrapolación todavía más floja, marcada igual.
#
#   - k_manto y albedo: DERIVABLE por categoría. Rango angosto en los 4
#     casos reales (k_manto 2.5-3.5); el albedo de Venus/Tierra/Marte/
#     Júpiter arriba coincide con el albedo de Bond real de cada uno, así
#     que para los gigantes se usan valores de la literatura (Urano/Neptuno
#     ~0.3, hot Jupiters muy irradiados ~0.1 por atmósferas absorbentes)
#     en vez de inventar un número.
#
#   - regimen_tectonico: NO ES DERIVABLE. Ni con datos reales de la Tierra
#     sabemos el régimen tectónico de un exoplaneta sin observación directa
#     (no existe tal observación para ninguno de estos 43). Es un supuesto
#     de diseño, no un dato reconstruido -- ver flag
#     'regimen_tectonico_conocido' más abajo, mismo patron que
#     'eps_conocido' para oblicuidad.
#
#   - T_cmb_inicial_K / T_manto_inicial_K: el MENOS limpio de todos. En los
#     4 casos reales, Venus (menos masivo que la Tierra) tiene T_cmb MAYOR
#     que la Tierra -- no hay una relación monótona con la masa en los
#     propios datos de calibración. En vez de fingir una ley física con una
#     curva ajustada a 4 puntos, se usa un valor de referencia por
#     categoría (parecido al cuerpo real más representativo) con una
#     variación suave y declaradamente heurística según la masa relativa
#     dentro de la categoría -- exponente 0.15, elegido solo para introducir
#     variación entre planetas de la misma categoría, no una ley ajustada.
#
#   - Q_cmb_hoy_W: no se usa en ningún cálculo del motor (ni en termica.py
#     ni en engine.py) -- queda solo por consistencia de esquema con los 4
#     bloques reales, no afecta ningún resultado.
# ============================================================================

_M_TIERRA = 5.972e24
_M_JUPITER = 1.898e27

CATEGORIAS_TERMICAS = {
    "Terrestre":        dict(ratio_core=0.54,  k_manto=3.0, albedo=0.30, regimen_tectonico=1,
                              T_cmb_ref=4000.0, T_manto_ref=2000.0, Q_cmb_ref=4.5e12, M_ref=_M_TIERRA),
    "SuperTierra":       dict(ratio_core=0.54,  k_manto=3.0, albedo=0.30, regimen_tectonico=1,
                              T_cmb_ref=4200.0, T_manto_ref=2100.0, Q_cmb_ref=6.0e12, M_ref=_M_TIERRA),
    "SubNeptuno":        dict(ratio_core=0.30,  k_manto=2.5, albedo=0.35, regimen_tectonico=0,
                              T_cmb_ref=6000.0, T_manto_ref=3200.0, Q_cmb_ref=1.5e13, M_ref=6.0 * _M_TIERRA),
    "Gigante gaseoso":   dict(ratio_core=0.143, k_manto=3.0, albedo=0.50, regimen_tectonico=1,
                              T_cmb_ref=15000.0, T_manto_ref=10000.0, Q_cmb_ref=1.0e14, M_ref=_M_JUPITER),
    "Gigante de hielo":  dict(ratio_core=0.20,  k_manto=2.5, albedo=0.30, regimen_tectonico=0,
                              T_cmb_ref=7000.0, T_manto_ref=4000.0, Q_cmb_ref=2.0e13, M_ref=0.05 * _M_JUPITER),
    "Hot Jupiter":       dict(ratio_core=0.143, k_manto=3.0, albedo=0.10, regimen_tectonico=1,
                              T_cmb_ref=15000.0, T_manto_ref=10000.0, Q_cmb_ref=1.0e14, M_ref=_M_JUPITER),
}


def _estimar_parametros_termicos(tipo_planeta: str, M: float, R_p: float) -> dict:
    """Estima R_core/T_cmb/T_manto/Q_cmb/k_manto/regimen_tectonico/albedo
    para un planeta sin datos térmicos reales, a partir de su categoría y
    masa. Ver nota extensa arriba: k_manto/albedo/ratio_core son derivados
    con distintos grados de confianza; regimen_tectonico es un supuesto de
    diseño, no un dato; T_cmb/T_manto son heurísticos, no una ley física
    ajustada. Devuelve también 'termico_estimado': True y
    'regimen_tectonico_conocido': False para que la UI/documentación puedan
    distinguir estos valores de los 4 casos calibrados con datos reales.
    """
    cat = CATEGORIAS_TERMICAS.get(tipo_planeta, CATEGORIAS_TERMICAS["Terrestre"])
    factor_masa = float(np.clip((M / cat["M_ref"]) ** 0.15, 0.5, 2.0))
    return {
        "R_core": cat["ratio_core"] * R_p,
        "T_cmb_inicial_K": cat["T_cmb_ref"] * factor_masa,
        "T_manto_inicial_K": cat["T_manto_ref"] * factor_masa,
        "Q_cmb_hoy_W": cat["Q_cmb_ref"] * factor_masa,
        "k_manto": cat["k_manto"],
        "regimen_tectonico": cat["regimen_tectonico"],
        "albedo": cat["albedo"],
        "termico_estimado": True,
        "regimen_tectonico_conocido": False,
    }


for nombre, datos in PLANETAS.items():
    if "e_inicial" not in datos:
        datos["e_inicial"] = E_INICIAL_SISTEMA_SOLAR.get(nombre, 0.0)
    # NUEVO v5.1 (oblicuidad, fix A.5 del informe de revision): distinguimos
    # "no tenemos el dato" de "sabemos que es bajo". Solo 5 cuerpos (Tierra,
    # Marte, Jupiter, Urano, Venus) tienen eps_inicial_deg real puesto arriba,
    # con eps_conocido=True. Para el resto (incluidos los ~39 exoplanetas),
    # dejamos eps_inicial_deg=0.0 (retrocompatibilidad numerica: el motor no
    # crashea) pero eps_conocido=False, para que habitabilidad.py NO aplique
    # la penalizacion por oblicuidad extrema cuando el dato es desconocido en
    # vez de realmente bajo.
    if "eps_inicial_deg" not in datos:
        datos["eps_inicial_deg"] = 0.0
        datos["eps_conocido"] = False
    # NUEVO v5.2: parametros termicos. Los 4 cuerpos con datos reales
    # (Venus/Tierra/Marte/Jupiter) ya traen "R_core" puesto arriba -- se
    # marcan explicitamente como no-estimados/conocidos para que la UI y la
    # documentacion puedan distinguirlos sin ambiguedad. El resto recibe la
    # estimacion por categoria de _estimar_parametros_termicos().
    if "R_core" not in datos:
        datos.update(_estimar_parametros_termicos(
            datos.get("tipo_planeta", "Terrestre"), datos["M"], datos["R_p"]
        ))
    else:
        datos.setdefault("termico_estimado", False)
        datos.setdefault("regimen_tectonico_conocido", True)

# ============================================================================
# NUEVO v5.4: esquema de tiers de confianza para escalar la base a 1000
# exoplanetas sin perder trazabilidad de qué dato es real y cuál estimado.
# ----------------------------------------------------------------------------
# fuente_orbital: "real" | "estimado" -- indica si M/R_p/a_inicial vienen de
# una fuente publicada (paper de descubrimiento, NASA Exoplanet Archive) o
# fueron estimados por plausibilidad. Hasta v5.3 este dato no se rastreaba
# en ningun lado.
#
# _FUENTE_ORBITAL_REAL_CONOCIDA es una lista explícita (no derivada de
# PLANETAS.keys() en tiempo de carga) de los 47 planetas que YA estaban en
# la base antes de v5.4, todos con M/R_p tomados de sus papers de
# descubrimiento o catálogos oficiales. Cualquier planeta agregado DESPUÉS
# de v5.4 sin declarar fuente_orbital explícitamente cae en default
# "revisar_pendiente" (ver setdefault abajo) -- fuerza declarar el origen
# del dato en vez de asumir "real" por omisión.
# ============================================================================
_FUENTE_ORBITAL_REAL_CONOCIDA = {
    "Mercurio", "Venus", "Tierra", "Marte", "Jupiter", "Saturno", "Urano", "Neptuno",
    "Proxima_b", "GJ_1132b", "WASP_12b", "TRAPPIST_1e", "Kepler_442b", "Kepler_452b",
    "GJ_581c", "HD_209458b", "HD_189733b", "Barnard_b", "GJ_273b", "Teegarden_b",
    "Teegarden_c", "Wolf_1061c", "Gliese_667Cc", "Gliese_832c",
    "Kepler_186f", "Kepler_62f", "Kepler_69c", "Kepler_22b", "Kepler_1649c",
    "TOI_700d", "Tau_Ceti_e", "GJ_180_b", "GJ_422_b", "K2_18b", "K2_18c",
    "HD_40307g", "HD_85512b", "GJ_1214b", "55_Cancri_e", "WASP_17b", "WASP_39b",
    "CoRoT_7b", "K2_3d", "HD_219134b", "GJ_3293b", "Gliese_12b", "LHS_1140b",
}

for nombre, datos in PLANETAS.items():
    if nombre in _FUENTE_ORBITAL_REAL_CONOCIDA:
        datos.setdefault("fuente_orbital", "real")
    else:
        datos.setdefault("fuente_orbital", "revisar_pendiente")

# ============================================================================
# AUDITORIA DE DATOS dic-2026: planetas que NO figuran en el NASA Exoplanet
# Archive (tabla pscomppars, consulta del 10-dic-2026) o que fueron refutados.
# No se borran (la base y las simulaciones publicadas los incluyen): se marcan
# como "no_confirmado", con lo que calcular_tier() los deja en Tier C, y la app
# avisa al simularlos. Detalle en docs/CAMBIOS.md.
# ============================================================================
PLANETAS_NO_CONFIRMADOS = {
    "Barnard_b": "Candidato de 2018 (unos 233 días) refutado por estudios posteriores; el Barnard b confirmado en 2024 es otro planeta, a 0,023 UA.",
    "Gliese_832c": "No figura en el NASA Exoplanet Archive (10-dic-2026); la señal se atribuyó a la actividad de la estrella.",
    "Tau_Ceti_e": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "HD_85512b": "Ni el planeta ni su estrella figuran en el NASA Exoplanet Archive (10-dic-2026).",
    "GJ_523b": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "Leo_Min_20b": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "Proxima_c": "No figura en el NASA Exoplanet Archive (10-dic-2026); candidato en disputa.",
    "GJ_176b": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "HD_40307e": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "GJ_581d": "No figura en el NASA Exoplanet Archive (10-dic-2026); la señal se atribuyó a la actividad de la estrella.",
    "G82_Eridani_c": "No figura en el NASA Exoplanet Archive (10-dic-2026).",
    "GJ_229Ab": "La NASA lo marca como controvertido (GJ 229 b: unas 15 masas terrestres a 1,09 UA); la base tenía datos de otro objeto (2511 masas terrestres a 0,34 UA).",
}
for nombre, motivo in PLANETAS_NO_CONFIRMADOS.items():
    if nombre in PLANETAS:
        PLANETAS[nombre]["fuente_orbital"] = "no_confirmado"
        PLANETAS[nombre]["motivo_no_confirmado"] = motivo

# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 2: semiejes que diferían más de 25 % del
# NASA Exoplanet Archive (tabla pscomppars, 10-dic-2026), más Kepler-186 f y
# Kepler-1649 c. planeta: (semieje viejo en UA, semieje NASA en UA). Se deja la
# tabla a la vista para que el cambio sea trazable y reversible; el MHI de
# antes y después está en docs/CAMBIOS.md.
# ============================================================================
SEMIEJES_CORREGIDOS_NASA = {
    "HD_40307g": (0.22, 0.600),
    "K2_3d": (0.12, 0.2014),
    "GJ_180_b": (0.12, 0.092),
    "GJ_422_b": (0.15, 0.111),
    "K2_18c": (0.15, 0.060),
    "Kepler_186f": (0.39, 0.432),
    "Kepler_1649c": (0.06, 0.0649),
    "Kepler_186c": (0.0574, 0.0451),
    "G82_Eridani_d": (1.354, 0.3625),
    "Kepler_80f": (0.0994, 0.0175),
    "Kepler_419c": (2.85, 1.68),
    "Wolf_1061d": (0.2015, 0.47),
    "GJ_3323c": (0.067, 0.1264),
    "Kepler_440b": (0.35, 0.242),
}
_UA_M = 1.495978707e11
for nombre, (a_vieja, a_nasa) in SEMIEJES_CORREGIDOS_NASA.items():
    if nombre in PLANETAS:
        a_actual = PLANETAS[nombre]["a_inicial"] / _UA_M
        if abs(a_actual / a_vieja - 1.0) > 0.01:
            raise ValueError(f"{nombre}: semieje {a_actual} UA no es el esperado ({a_vieja} UA)")
        PLANETAS[nombre]["a_inicial"] = a_nasa * _UA_M
        PLANETAS[nombre]["fuente_a"] = "NASA Exoplanet Archive (pscomppars, 10-dic-2026)"

# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 4: radios de planetas que TRANSITAN (radio
# medido), distintos del NASA Exoplanet Archive (pscomppars, 18-dic-2026).
# planeta: (radio viejo, radio NASA) en radios terrestres. Los planetas que no
# transitan tienen radio estimado en la base y en la NASA: no se tocan. MHI
# antes y después en auditoria_datos_planetas/tanda4_antes_despues.csv: no cambia
# (la magnetopausa se mide en radios del planeta y no depende de su tamaño).
# Sí cambian las mareas, que dependen del radio. Los parámetros térmicos por
# categoría se calcularon con el radio viejo (el modelo térmico está apagado
# por defecto). Tipos que quedan por revisar con el radio nuevo: K2_141c,
# Kepler_80b y Kepler_22b.
# ============================================================================
RADIOS_CORREGIDOS_NASA = {
    "HD_110067g": (2.02, 2.607), "K2_141c": (1.735, 7.0), "K2_72c": (0.86, 1.16),
    "Kepler_138c": (1.2, 1.51), "Kepler_1410b": (1.39, 1.78), "Kepler_22b": (1.32, 2.1),
    "Kepler_448b": (19.64, 13.78707), "Kepler_56b": (8.07, 6.51), "Kepler_69c": (1.35, 1.71),
    "Kepler_80b": (2.03, 2.67), "Kepler_80e": (1.13, 1.6), "TOI_1266c": (1.56, 1.98),
}
_R_TIERRA = 6.371e6
for nombre, (r_viejo, r_nasa) in RADIOS_CORREGIDOS_NASA.items():
    if nombre in PLANETAS:
        r_actual = PLANETAS[nombre]["R_p"] / _R_TIERRA
        if abs(r_actual / r_viejo - 1.0) > 0.01:
            raise ValueError(f"{nombre}: radio {r_actual} R_T no es el esperado ({r_viejo} R_T)")
        PLANETAS[nombre]["R_p"] = r_nasa * _R_TIERRA
        PLANETAS[nombre]["fuente_R"] = "NASA Exoplanet Archive (pscomppars, 18-dic-2026)"

# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 5 (18-dic-2026). (1) Tipo según el radio
# medido: por encima de 1,75 R_T (valle de radios, Fulton et al. 2017) pasan a
# SubNeptuno. (2) Her14_c está confirmado: el NASA Exoplanet Archive lo lista
# como "HD 145675 c"; semieje al valor de pscomppars (poco restringido). MHI
# antes y después en auditoria_datos_planetas/tipos_her14c_antes_despues.csv:
# no cambia.
# ============================================================================
TIPOS_CORREGIDOS_RADIO = {
    "K2_141c": ("SuperTierra", "SubNeptuno"), "Kepler_80b": ("SuperTierra", "SubNeptuno"),
    "Kepler_22b": ("SuperTierra", "SubNeptuno"),
}
for nombre, (t_viejo, t_nuevo) in TIPOS_CORREGIDOS_RADIO.items():
    if nombre in PLANETAS:
        if PLANETAS[nombre]["tipo_planeta"] != t_viejo:
            raise ValueError(f"{nombre}: tipo {PLANETAS[nombre]['tipo_planeta']} no es el esperado ({t_viejo})")
        PLANETAS[nombre]["tipo_planeta"] = t_nuevo
if "Her14_c" in PLANETAS:
    _a = PLANETAS["Her14_c"]["a_inicial"] / _UA_M
    if abs(_a / 9.0 - 1.0) > 0.01:
        raise ValueError(f"Her14_c: semieje {_a} UA no es el esperado (9.0 UA)")
    PLANETAS["Her14_c"]["a_inicial"] = 20.0 * _UA_M
    PLANETAS["Her14_c"]["fuente_a"] = "NASA Exoplanet Archive, HD 145675 c (pscomppars, 18-dic-2026)"
    if PLANETAS["Her14_c"].get("fuente_orbital") == "no_confirmado":
        PLANETAS["Her14_c"]["fuente_orbital"] = "estimado"
        PLANETAS["Her14_c"].pop("motivo_no_confirmado", None)


def calcular_tier(datos: dict) -> str:
    """Calcula el tier de confianza de un planeta a partir de flags YA
    existentes en su dict -- no requiere etiquetar cada planeta a mano.

    Tier A: fuente_orbital real Y parametros termicos NO estimados
            (los 4 cuerpos calibrados: Venus/Tierra/Marte/Jupiter -- mas
            Urano/Neptuno, que tienen fuente_orbital real pero SI reciben
            termico estimado por categoria, por lo que caen en Tier B).
    Tier B: fuente_orbital real pero parametros termicos estimados por
            categoria (la mayoria de los exoplanetas actuales).
    Tier C: fuente_orbital estimado, sin declarar (planetas nuevos sin
            fuente confirmada) o "no_confirmado" (planeta que no figura en el
            NASA Exoplanet Archive o fue refutado; auditoría dic-2026).
    """
    fuente = datos.get("fuente_orbital", "revisar_pendiente")
    if fuente != "real":
        return "C"
    if not datos.get("termico_estimado", True):
        return "A"
    return "B"


# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 6 (21-dic-2026), a partir del Atlas de 30 astros.
# (1) Tres valores MEDIDOS del NASA Exoplanet Archive (pscomppars, 21-dic-2026)
#     que la auditoría del 10-dic aceptaba por tolerancia (masa 30 %, radio 20 %),
#     pero el Atlas avisa desde 10 %. Simulados antes y después: el MHI cambia
#     menos de 0,1 puntos (atlas_fichas/tanda6). Proxima b y TRAPPIST-1 e: masa
#     (Proxima b es masa mínima, Suárez Mascareño et al. 2025; TRAPPIST-1 e,
#     Agol et al. 2021). K2-18 b: radio de tránsito.
# (2) DÍNAMO OBSERVADO HOY: Mercurio, Tierra, Júpiter, Saturno, Urano y Neptuno
#     tienen un campo global medido por naves, o sea un dínamo activo hoy. El
#     interruptor fenomenológico del motor (Elsasser con el campo de SUPERFICIE,
#     calibrado con la Tierra) los daba por apagados salvo Tierra y Júpiter, y
#     hacía caer su campo a ~1 % en 5 Gyr sin razón física. Con
#     "dinamo_observado" el motor los trata como dínamo activo (supuesto
#     documentado: no predice cuándo se apagaría). Exoplanetas: sin cambio.
# ============================================================================
_M_T6, _R_T6 = 5.972e24, 6.371e6
CORRECCIONES_TANDA6 = {  # nombre: (campo, valor viejo, valor NASA)  [M en M_T, R_p en R_T]
    "Proxima_b": ("M", 1.172, 1.055),
    "TRAPPIST_1e": ("M", 0.77, 0.692),
    "K2_18b": ("R_p", 2.6, 2.37),
}
for nombre, (campo, viejo, nuevo) in CORRECCIONES_TANDA6.items():
    if nombre in PLANETAS:
        unidad = _M_T6 if campo == "M" else _R_T6
        actual = PLANETAS[nombre][campo] / unidad
        if abs(actual / viejo - 1.0) > 0.01:
            raise ValueError(f"{nombre}: {campo} = {actual} no es el esperado ({viejo})")
        PLANETAS[nombre][campo] = nuevo * unidad
        PLANETAS[nombre]["fuente_" + ("M" if campo == "M" else "R")] = "NASA Exoplanet Archive (pscomppars, 21-dic-2026)"

DINAMO_OBSERVADO_HOY = ("Mercurio", "Tierra", "Jupiter", "Saturno", "Urano", "Neptuno")
for nombre in DINAMO_OBSERVADO_HOY:
    if nombre in PLANETAS:
        PLANETAS[nombre]["dinamo_observado"] = True


# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 7: RADIO MEDIDO DE LAS ESTRELLAS (NASA Exoplanet Archive,
# pscomppars, columna st_rad, 21-dic-2026). Antes el motor estimaba el radio con la masa (relación
# de secuencia principal) y eso falla en estrellas F o algo evolucionadas: WASP-12 daba 1,19 radios
# solares contra 1,69 medido, y la marea sobre la estrella (que va con el radio a la quinta) quedaba
# 5,8 veces corta. Hallado en la prueba prerregistrada de decaimiento orbital (decaimiento_orbital/).
# Sin radio en la NASA (quedan estimados): Gliese_667, HD_85512, GJ_523, GJ_1137, Kepler_90, GJ_49,
# GJ_176, Kepler_448, GJ_686, GJ_229A. Excluidas a propósito: Kepler_16 (binaria: el motor usa la
# masa del par y la NASA da el radio de la principal) y Leo_Min_20 (nombre sin equivalente seguro).
# estrella: (nombre en la NASA, radio en radios solares)
# ============================================================================
RADIOS_ESTRELLAS_NASA = {
    "Próxima_Centauri": ("Proxima Cen", 0.141), "GJ_1132": ("GJ 1132", 0.226), "WASP_12": ("WASP-12", 1.69),
    "TRAPPIST_1": ("TRAPPIST-1", 0.1192), "Kepler_442": ("Kepler-442", 0.598), "Kepler_452": ("Kepler-452", 1.11),
    "GJ_581": ("GJ 581", 0.302), "HD_209458": ("HD 209458", 1.19), "HD_189733": ("HD 189733", 0.75),
    "Barnard": ("Barnard's star", 0.185), "GJ_273": ("GJ 273", 0.293), "Teegarden": ("Teegarden's Star", 0.12),
    "Wolf_1061": ("Wolf 1061", 0.307), "Gliese_832": ("GJ 832", 0.441557), "Kepler_186": ("Kepler-186", 0.523),
    "Kepler_62": ("Kepler-62", 0.64), "Kepler_69": ("Kepler-69", 0.93), "Kepler_22": ("Kepler-22", 0.869),
    "Kepler_1649": ("Kepler-1649", 0.2317), "TOI_700": ("TOI-700", 0.4104), "Tau_Ceti": ("tau Cet", 0.83),
    "GJ_180": ("GJ 180", 0.413049), "GJ_422": ("GJ 422", 0.370328), "K2_18": ("K2-18", 0.411),
    "HD_40307": ("HD 40307", 0.716684), "GJ_1214": ("GJ 1214", 0.2162), "55_Cancri": ("55 Cnc", 0.98),
    "WASP_17": ("WASP-17", 1.49), "WASP_39": ("WASP-39", 0.939), "CoRoT_7": ("CoRoT-7", 0.864273),
    "K2_3": ("K2-3", 0.546), "HD_219134": ("HD 219134", 0.77), "GJ_3293": ("GJ 3293", 0.404),
    "TOI_4616": ("TOI-4616", 0.1889), "TOI_2431": ("TOI-2431", 0.651), "TOI_1243_host": ("TOI-1243", 0.511),
    "TOI_3862": ("TOI-3862", 0.92), "TOI_3785": ("TOI-3785", 0.5), "TOI_3568": ("TOI-3568", 0.719),
    "TOI_4495": ("TOI-4495", 1.309), "TOI_654": ("TOI-654", 0.43), "GJ_887": ("GJ 887", 0.468),
    "GJ_3090": ("GJ 3090", 0.516), "GJ_4274": ("GJ 4274", 0.19), "Gliese_12": ("Gliese 12", 0.265),
    "Kepler_725": ("Kepler-725", 0.88), "Gliese_514": ("GJ 514", 0.5), "Gliese_1002": ("GJ 1002", 0.137),
    "Gliese_3929": ("GJ 3929", 0.32), "HD_3167": ("HD 3167", 0.871), "Gaia_1": ("Gaia-1", 0.952),
    "Gaia_2": ("Gaia-2", 1.064), "G82_Eridani": ("HD 20794", 0.93), "K2_72": ("K2-72", 0.330989),
    "Kepler_283": ("Kepler-283", 0.566), "Gaia_4": ("Gaia-4", 0.641), "HD_28185": ("HD 28185", 1.048),
    "Kepler_11": ("Kepler-11", 1.065), "Cnc55": ("55 Cnc", 0.98), "Kepler_20": ("Kepler-20", 0.9639),
    "HD_110067": ("HD 110067", 0.788), "LHS_1140": ("LHS 1140", 0.2159), "LP_791_18": ("LP 791-18", 0.182),
    "LTT_1445A": ("LTT 1445 A", 0.271), "LHS_475": ("LHS 475", 0.2789), "LHS_3154": ("LHS 3154", 0.1405),
    "GJ_367": ("GJ 367", 0.458), "TOI_270": ("TOI-270", 0.38), "GJ_3470": ("GJ 3470", 0.547),
    "GJ_486": ("GJ 486", 0.3243), "GJ_357": ("GJ 357", 0.337), "WASP_18": ("WASP-18", 1.319),
    "WASP_19": ("WASP-19", 1.006), "WASP_43": ("WASP-43", 0.6), "WASP_76": ("WASP-76", 1.756),
    "WASP_121": ("WASP-121", 1.461), "WASP_127": ("WASP-127", 1.333), "WASP_6": ("WASP-6", 0.79),
    "WASP_31": ("WASP-31", 1.252), "WASP_96": ("WASP-96", 1.05), "HD_149026": ("HD 149026", 1.41),
    "HD_80606": ("HD 80606", 1.05), "HD_17156": ("HD 17156", 1.517), "YZ_Ceti": ("YZ Cet", 0.157),
    "GJ_1061": ("GJ 1061", 0.156), "TOI_561": ("TOI-561", 0.843), "K2_141": ("K2-141", 0.681),
    "TOI_1231": ("TOI-1231", 0.476), "TOI_1266": ("TOI-1266", 0.4232), "Kepler_9": ("Kepler-9", 1.02),
    "Kepler_10": ("Kepler-10", 1.065), "Kepler_36": ("Kepler-36", 1.634), "Kepler_37": ("Kepler-37", 0.789),
    "Kepler_42": ("Kepler-42", 0.17), "Kepler_444": ("Kepler-444", 0.752), "Kepler_80": ("Kepler-80", 0.678),
    "Kepler_102": ("Kepler-102", 0.724), "Kepler_138": ("Kepler-138", 0.535), "GJ_15A": ("GJ 15 A", 0.38),
    "GJ_179": ("GJ 179", 0.38), "GJ_3512": ("GJ 3512", 0.139), "Ross_128": ("Ross 128", 0.1967),
    "Vir61": ("61 Vir", 0.963), "HR_858": ("HR 858", 1.258), "Kepler_1544": ("Kepler-1544", 0.74),
    "Kepler_1652": ("Kepler-1652", 0.382), "Kepler_1638": ("Kepler-1638", 0.95), "Kepler_1606": ("Kepler-1606", 0.86),
    "Kepler_1090": ("Kepler-1090", 1.013), "tauBoo": ("tau Boo", 1.42588), "UpsAnd": ("ups And", 1.56),
    "UMa47": ("47 UMa", 1.21334), "HD_69830": ("HD 69830", 0.886947), "Her14": ("14 Her", 0.93),
    "HD_216435": ("HD 216435", 1.800029), "HD_154345": ("HD 154345", 0.85), "HD_190360": ("HD 190360", 1.14),
    "HD_128311": ("HD 128311", 0.76), "HD_108874": ("HD 108874", 1.05), "HD_74156": ("HD 74156", 1.510576),
    "HD_183263": ("HD 183263", 1.23), "HD_187123": ("HD 187123", 1.15043), "HD_12661": ("HD 12661", 1.2),
    "HD_217107": ("HD 217107", 1.2245), "HD_168443": ("HD 168443", 1.711479), "Cyg16B": ("16 Cyg B", 1.13),
    "Kepler_56": ("Kepler-56", 4.23), "Kepler_419": ("Kepler-419", 1.74), "GJ_1148": ("GJ 1148", 0.358519),
    "GJ_3323": ("GJ 3323", 0.119), "GJ_96": ("GJ 96", 0.580612), "GJ_625": ("GJ 625", 0.31),
    "Sex24": ("24 Sex", 4.9), "HD_27894": ("HD 27894", 0.891767), "HD_37124": ("HD 37124", 0.949168),
    "Kepler_296": ("Kepler-296", 0.48), "Kepler_440": ("Kepler-440", 0.559), "Kepler_61": ("Kepler-61", 0.62),
    "Kepler_298": ("Kepler-298", 0.582), "Kepler_1410": ("Kepler-1410", 0.6), "Kepler_1229": ("Kepler-1229", 0.51),
}
_R_SOL_M = 6.957e8
for _est, (_nombre_nasa, _r) in RADIOS_ESTRELLAS_NASA.items():
    if _est in ESTRELLAS:
        ESTRELLAS[_est]["radio"] = _r * _R_SOL_M
        ESTRELLAS[_est]["fuente_radio"] = f"NASA Exoplanet Archive (pscomppars, st_rad de {_nombre_nasa}, 21-dic-2026)"


# ============================================================================
# AUDITORIA DE DATOS dic-2026, tanda 8: MASA (y radio) de 7 estrellas cuya masa en la base difería más
# de 15 % de la NASA (revisión del 21-dic-2026 después de la tanda 7). Regla: masa y radio de UNA misma
# solución publicada (consultada en la tabla ps del NASA Exoplanet Archive, 21-dic-2026). En los planetas
# de esas estrellas el semieje se recalcula con la 3.ª ley de Kepler a partir del PERÍODO MEDIDO, porque
# el motor saca el período del semieje y de la masa de la estrella: así el período del motor sigue siendo
# el medido. Casos:
# - WASP_17: la solución por defecto de la NASA (Stassun et al. 2017: 2,28 ± 0,99 masas solares) está
#   fuera de todas las demás (1,20-1,35); se usa Anderson et al. 2011 (1,306 y 1,572), que además coincide
#   con la masa del planeta de la base. Reemplaza el radio de la tanda 7 (1,49, de Stassun et al. 2017).
# - WASP_43: la masa de la base (0,717) y la del planeta son de Bonomo et al. 2017; se deja la masa y se
#   toma el radio de esa misma solución (0,667) en vez del de la tanda 7 (0,60, de otra solución). El
#   semieje ya era el de esa solución.
# - Kepler_440 (Torres et al. 2015), Kepler_1410 (Morton et al. 2016), TOI_654 (Ikuta et al. 2025),
#   TOI_3785 (Powers et al. 2023) y GJ_1214 (Mahajan et al. 2024): solución por defecto de la NASA.
#   Kepler-440 b: el semieje de Torres et al. (0,242 UA) no cumple la ley de Kepler con su propio período y
#   masa; con el período medido sale 0,353 UA (el catálogo DR25 de Kepler da 0,355).
# - GJ_1214 b: también la masa del planeta, de la misma solución (6,6 -> 8,41 masas terrestres).
# - Kepler_16 (binaria) sigue fuera.
# estrella: (masa vieja, masa nueva, radio nuevo, fuente), en masas y radios solares
# ============================================================================
CORRECCIONES_ESTRELLAS_TANDA8 = {
    "WASP_17": (1.20, 1.306, 1.572, "Anderson et al. 2011"),
    "WASP_43": (0.717, 0.717, 0.667, "Bonomo et al. 2017"),
    "Kepler_440": (0.75, 0.575, 0.559, "Torres et al. 2015"),
    "Kepler_1410": (0.96, 0.63, 0.60, "Morton et al. 2016"),
    "TOI_654": (0.30, 0.419, 0.43, "Ikuta et al. 2025"),
    "TOI_3785": (0.40, 0.52, 0.50, "Powers et al. 2023"),
    "GJ_1214": (0.15, 0.182, 0.2162, "Mahajan et al. 2024"),
}
# planeta: (período medido en días, (masa vieja, masa nueva) en masas terrestres o None)
PERIODOS_TANDA8 = {
    "WASP_17b": (3.735438, None), "Kepler_440b": (101.11141, None), "Kepler_1410b": (60.866168, None),
    "TOI_654b": (1.527561, None), "TOI_3785b": (4.6747373, None), "GJ_1214b": (1.580404531, (6.6, 8.41)),
}
import math as _math_t8
_G_T8 = 6.67430e-11
_M_SOL_T8, _M_T_T8 = 1.98847e30, 5.972e24
for _est, (_m_vieja, _m_nueva, _r_nuevo, _fuente) in CORRECCIONES_ESTRELLAS_TANDA8.items():
    if _est not in ESTRELLAS:
        continue
    _m_actual = ESTRELLAS[_est]["masa"] / _M_SOL_T8
    if abs(_m_actual / _m_vieja - 1.0) > 0.01:
        raise ValueError(f"{_est}: masa {_m_actual} M_sol no es la esperada ({_m_vieja})")
    ESTRELLAS[_est]["masa"] = _m_nueva * _M_SOL_T8
    ESTRELLAS[_est]["radio"] = _r_nuevo * _R_SOL_M
    ESTRELLAS[_est]["fuente_masa"] = ESTRELLAS[_est]["fuente_radio"] = f"{_fuente} (NASA Exoplanet Archive, tabla ps, 21-dic-2026)"
for _pl, (_p_dias, _masas) in PERIODOS_TANDA8.items():
    if _pl not in PLANETAS:
        continue
    _p = PLANETAS[_pl]
    if _masas is not None:
        if abs(_p["M"] / _M_T_T8 / _masas[0] - 1.0) > 0.01:
            raise ValueError(f"{_pl}: masa {_p['M'] / _M_T_T8} M_T no es la esperada ({_masas[0]})")
        _p["M"] = _masas[1] * _M_T_T8
        _p["fuente_M"] = "Mahajan et al. 2024 (NASA Exoplanet Archive, 21-dic-2026)"
    _m_est = ESTRELLAS[_p["estrella"]]["masa"]
    _p["a_inicial"] = (_G_T8 * _m_est * (_p_dias * 86400.0) ** 2 / (4 * _math_t8.pi ** 2)) ** (1 / 3)
    _p["fuente_a"] = "3.ª ley de Kepler con el período medido y la masa de la estrella (tanda 8, 21-dic-2026)"

LUNAS = {
    "Tierra": [
        {"nombre": "Luna", "masa": 7.342e22, "a_luna_inicial": 3.844e8, "k2": 0.3, "Q_p": 12},
    ],
    "Jupiter": [
        {"nombre": "Io", "masa": 8.93e22, "a_luna_inicial": 4.217e8, "k2": 0.015, "Q_p": 100},
        {"nombre": "Europa", "masa": 4.80e22, "a_luna_inicial": 6.711e8, "k2": 0.015, "Q_p": 100},
        {"nombre": "Ganimedes", "masa": 1.48e23, "a_luna_inicial": 1.070e9, "k2": 0.015, "Q_p": 100},
        {"nombre": "Calisto", "masa": 1.08e23, "a_luna_inicial": 1.883e9, "k2": 0.015, "Q_p": 100},
    ],
}
# NOTA (multi-luna, ago-2026): LUNAS[planeta] es una LISTA de lunas, no un
# dict único como en versiones anteriores. Cada entrada necesita "masa",
# "a_luna_inicial", "k2", "Q_p" y opcionalmente "nombre".
#
# k2/Q_p de las lunas galileanas: NO hay una medición directa publicada y
# consensuada por luna individual (a diferencia de la Luna terrestre, donde
# k2/Q_p=0.3/12 viene de LLR -- Lunar Laser Ranging). Se usa un valor
# fenomenológico (k2=0.015, Q_p=100, mismo orden que Júpiter mismo) como
# placeholder Tier C -- NO Tier A. Ver calcular_tier() más arriba: esto es
# consistente con el resto de la base de datos, que nunca presenta un
# estimado como si fuera medido. Ajustar cuando haya una referencia real
# (p.ej. Lainey et al. para el sistema joviano) antes de validar contra
# Horizons en la Fase 1 de multi-luna.
