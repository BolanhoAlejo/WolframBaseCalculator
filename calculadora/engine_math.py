from wolframclient.evaluation import WolframLanguageSession
from wolframclient.language import wlexpr
import atexit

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
    except Exception:
        return "Error"

def analizar_lista_wolfram(comando):
    res = ejecutar_en_wolfram(comando).replace("{", "").replace("}", "")
    if not res.strip() or res == "Error": 
        return []
    valores = []
    for v in res.split(","):
        try: valores.append(float(v.strip()))
        except: pass
    return valores

def generar_puntos_grafica(expresion, x_min=-10, x_max=10, puntos=300):
    try:
        paso = (x_max - x_min) / puntos
        comando = f"N[Table[{{x, {expresion}}}, {{x, {x_min}, {x_max}, {paso}}}]]"
        sesion = obtener_sesion()
        puntos_raw = sesion.evaluate(wlexpr(comando))
        x_vals = [float(p[0]) for p in puntos_raw]
        y_vals = [float(p[1]) for p in puntos_raw]
        return x_vals, y_vals
    except Exception:
        return None, None

def obtener_raices(expresion, x_min, x_max):
    comando = f"Quiet[Cases[N[Solve[{expresion} == 0 && {x_min} <= x <= {x_max}, x, Reals]], (x -> v_) -> v]]"
    return analizar_lista_wolfram(comando)

def obtener_extremos(expresion, x_min, x_max):
    comando = f"Quiet[Cases[N[Solve[D[{expresion}, x] == 0 && {x_min} <= x <= {x_max}, x, Reals]], (x -> v_) -> v]]"
    return analizar_lista_wolfram(comando)

def obtener_intersecciones(expresion1, expresion2, x_min, x_max):
    comando = f"Quiet[Cases[N[Solve[{expresion1} == {expresion2} && {x_min} <= x <= {x_max}, x, Reals]], (x -> v_) -> v]]"
    return analizar_lista_wolfram(comando)

def evaluar_en_puntos(expresion, puntos_x):
    if not puntos_x: return []
    arr = "{" + ",".join(str(x) for x in puntos_x) + "}"
    comando = f"N[Table[{expresion}, {{x, {arr}}}]]"
    return analizar_lista_wolfram(comando)

def calcular_area_definida(expresion, x_min, x_max):
    comando = f"Quiet[N[Integrate[{expresion}, {{x, {x_min}, {x_max}}}]]]"
    return ejecutar_en_wolfram(comando)

def calcular_area_entre_curvas(expresion1, expresion2, x_min, x_max):
    comando = f"Quiet[N[Integrate[Abs[({expresion1}) - ({expresion2})], {{x, {x_min}, {x_max}}}]]]"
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
