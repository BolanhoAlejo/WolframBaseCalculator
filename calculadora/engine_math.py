from wolframclient.evaluation import WolframLanguageSession
from wolframclient.language import wlexpr
import atexit

RUTA_WOLFRAM = '/mnt/Datos/Wolfram/Executables/wolfram'

# Variable global para mantener el motor encendido en segundo plano
_sesion_wolfram = None

def obtener_sesion():
    """Inicia el motor solo una vez y lo mantiene vivo."""
    global _sesion_wolfram
    if _sesion_wolfram is None:
        print("Arrancando turbinas de Wolfram Engine...")
        _sesion_wolfram = WolframLanguageSession(RUTA_WOLFRAM)
        print("¡Motor listo!")
    return _sesion_wolfram

def cerrar_sesion():
    """Apaga el motor cuando cerrás la calculadora."""
    global _sesion_wolfram
    if _sesion_wolfram is not None:
        _sesion_wolfram.terminate()
        _sesion_wolfram = None

# Nos aseguramos de que el motor se apague si cerrás la ventana de golpe
atexit.register(cerrar_sesion)

def ejecutar_en_wolfram(comando_exacto):
    """Ejecuta un comando matemático usando la sesión rápida."""
    try:
        sesion = obtener_sesion()
        comando_limpio = f"ToString[{comando_exacto}, InputForm]"
        resultado = sesion.evaluate(wlexpr(comando_limpio))
        return str(resultado).strip("'").strip('"')
    except Exception as e:
        return f"Error: {e}"

def generar_puntos_grafica(expresion, x_min=-10, x_max=10, puntos=200):
    """Le pide a Wolfram que evalúe la función en 200 puntos y devuelve listas X e Y."""
    try:
        sesion = obtener_sesion()
        paso = (x_max - x_min) / puntos
        
        # Le pedimos a Wolfram una tabla de valores. Usamos N[] para forzar decimales (floats)
        comando = f"N[Table[{{x, {expresion}}}, {{x, {x_min}, {x_max}, {paso}}}]]"
        puntos_raw = sesion.evaluate(wlexpr(comando))
        
        # puntos_raw llega como una lista de tuplas: ((-10.0, 100.0), (-9.9, 98.01), ...)
        x_vals = [float(p[0]) for p in puntos_raw]
        y_vals = [float(p[1]) for p in puntos_raw]
        return x_vals, y_vals
    except Exception as e:
        print(f"Error al graficar: {e}")
        return None, None

def derivar(expresion, variable="x"):
    comando = f"D[{expresion}, {variable}]"
    return ejecutar_en_wolfram(comando)

def integrar(expresion, variable="x"):
    comando = f"Integrate[{expresion}, {variable}]"
    return ejecutar_en_wolfram(comando)

def buscar_raices(ecuacion, variable="x"):
    comando = f"Solve[{ecuacion} == 0, {variable}]"
    return ejecutar_en_wolfram(comando)
