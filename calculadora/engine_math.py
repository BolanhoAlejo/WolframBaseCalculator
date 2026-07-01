from wolframclient.evaluation import WolframLanguageSession
from wolframclient.language import wlexpr
import atexit
import numpy as np

RUTA_WOLFRAM = '/mnt/Datos/Wolfram/Executables/wolfram'

_sesion_wolfram = None

def obtener_sesion():
    global _sesion_wolfram
    if _sesion_wolfram is None:
        _sesion_wolfram = WolframLanguageSession(RUTA_WOLFRAM)
    return _sesion_wolfram

def cerrar_sesion():
    global _sesion_wolfram
    if _sesion_wolfram is not None:
        _sesion_wolfram.terminate()
        _sesion_wolfram = None

atexit.register(cerrar_sesion)

def ejecutar_en_wolfram(comando_exacto):
    try:
        sesion = obtener_sesion()
        comando_limpio = f"ToString[{comando_exacto}, InputForm]"
        resultado = sesion.evaluate(wlexpr(comando_limpio))
        return str(resultado).strip("'").strip('"')
    except Exception as e:
        return f"Error: {str(e)}"

def analizar_lista_wolfram(comando):
    res = ejecutar_en_wolfram(comando)
    res = res.replace("{", "").replace("}", "")
    if not res.strip() or "Error" in res or "x" in res: 
        return []
    valores = []
    for v in res.split(","):
        try: 
            val = v.strip()
            if val: valores.append(float(val))
        except: pass
    return valores

def obtener_intersecciones(expresion1, expresion2, x_min, x_max):
    comando = f"Quiet[x /. NSolve[{{({expresion1}) == ({expresion2}), {x_min} <= x <= {x_max}}}, x, Reals]]"
    return analizar_lista_wolfram(comando)

def generar_puntos_grafica(expresion, x_min, x_max, puntos=300):
    try:
        paso = (x_max - x_min) / puntos
        comando = f"N[Table[{{x, {expresion}}}, {{x, {x_min}, {x_max}, {paso}}}]]"
        sesion = obtener_sesion()
        puntos_raw = sesion.evaluate(wlexpr(comando))
        x_vals = [float(p[0]) for p in puntos_raw]
        y_vals = [float(p[1]) for p in puntos_raw]
        return x_vals, y_vals
    except:
        return None, None

def generar_superficie_3d(expresion, x_min=-5, x_max=5, y_min=-5, y_max=5, resolucion=40):
    try:
        paso_x = (x_max - x_min) / resolucion
        paso_y = (y_max - y_min) / resolucion
        comando = f"N[Table[{expresion}, {{x, {x_min}, {x_max}, {paso_x}}}, {{y, {y_min}, {y_max}, {paso_y}}}]]"
        sesion = obtener_sesion()
        raw = sesion.evaluate(wlexpr(comando))
        
        try:
            z_vals = np.array(raw, dtype=float)
        except:
            z_vals = np.zeros((resolucion + 1, resolucion + 1))
            for i, row in enumerate(raw):
                for j, val in enumerate(row):
                    try: z_vals[i, j] = float(val)
                    except: z_vals[i, j] = np.nan
        
        x_vals = np.linspace(x_min, x_max, resolucion + 1)
        y_vals = np.linspace(y_min, y_max, resolucion + 1)
        return x_vals, y_vals, z_vals
    except:
        return None, None, None

def obtener_raices(expresion, x_min, x_max):
    comando = f"Quiet[x /. NSolve[{{{expresion} == 0, {x_min} <= x <= {x_max}}}, x, Reals]]"
    return analizar_lista_wolfram(comando)

def obtener_extremos(expresion, x_min, x_max):
    comando = f"Quiet[x /. NSolve[{{D[{expresion}, x] == 0, {x_min} <= x <= {x_max}}}, x, Reals]]"
    return analizar_lista_wolfram(comando)

def obtener_extremos_3d(expresion, x_min, x_max, y_min, y_max):
    comando = f"Quiet[Cases[NSolve[{{D[{expresion}, x] == 0, D[{expresion}, y] == 0, {x_min} <= x <= {x_max}, {y_min} <= y <= {y_max}}}, {{x, y}}, Reals], {{x -> vx_, y -> vy_}} :> {{vx, vy}}]]"
    res = ejecutar_en_wolfram(comando)
    res = res.replace("{", "").replace("}", "")
    if not res or "Error" in res or "x" in res: return [], []
    parts = res.split(",")
    xs, ys = [], []
    try:
        for i in range(0, len(parts), 2):
            xs.append(float(parts[i].strip()))
            ys.append(float(parts[i+1].strip()))
    except: pass
    return xs, ys

def evaluar_en_puntos(expresion, puntos_x):
    if not puntos_x: return []
    lista_pts = "{" + ",".join(str(x) for x in puntos_x) + "}"
    comando = f"N[Table[{expresion} /. x -> val, {{val, {lista_pts}}}]]"
    return analizar_lista_wolfram(comando)

def evaluar_en_puntos_3d(expresion, puntos_x, puntos_y):
    if not puntos_x: return []
    lista_pts = "{" + ",".join(f"{{{x},{y}}}" for x,y in zip(puntos_x, puntos_y)) + "}"
    comando = f"N[Table[{expresion} /. {{x -> pt[[1]], y -> pt[[2]]}}, {{pt, {lista_pts}}}]]"
    return analizar_lista_wolfram(comando)

def calcular_area_definida(expresion, x_min, x_max):
    comando = f"Quiet[N[Integrate[{expresion}, {{x, {x_min}, {x_max}}}]]]"
    return ejecutar_en_wolfram(comando)

def calcular_area_entre_curvas(expresion1, expresion2, x_min, x_max):
    comando = f"Quiet[N[Integrate[Abs[({expresion1}) - ({expresion2})], {{x, {x_min}, {x_max}}}]]]"
    return ejecutar_en_wolfram(comando)

def calcular_volumen(expr_f, expr_g, x_min, x_max, y_min, y_max):
    if expr_g:
        comando = f"Quiet[N[Integrate[Abs[({expr_f}) - ({expr_g})], {{x, {x_min}, {x_max}}}, {{y, {y_min}, {y_max}}}]]]"
    else:
        comando = f"Quiet[N[Integrate[{expr_f}, {{x, {x_min}, {x_max}}}, {{y, {y_min}, {y_max}}}]]]"
    return ejecutar_en_wolfram(comando)

def derivar(expresion, variable="x"):
    comando = f"D[{expresion}, {variable}]"
    return ejecutar_en_wolfram(comando)

def integrar(expresion, variable="x"):
    comando = f"Integrate[{expresion}, {variable}]"
    return ejecutar_en_wolfram(comando)

def buscar_raices(ecuacion, variable="x"):
    comando = f"Solve[{ecuacion} == 0, {variable}]"
    return ejecutar_en_wolfram(comando)
