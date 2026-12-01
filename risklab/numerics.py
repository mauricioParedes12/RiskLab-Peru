"""Algoritmos numéricos propios, sin dependencias externas."""
from math import fsum, exp, isfinite, sqrt, pi, erf, erfc


def regression(x, y):
    """Mínimos cuadrados centrados para y = a + b*x; O(n)."""
    if len(x) != len(y) or len(x) < 3: raise ValueError('Regresión: se requieren al menos 3 pares.')
    n = len(x); mx = fsum(x)/n; my = fsum(y)/n
    sxx = fsum((v-mx)**2 for v in x)
    if sxx <= 0: raise ValueError('Regresión indefinida: predictor constante.')
    b = fsum((u-mx)*(v-my) for u,v in zip(x,y))/sxx
    a = my-b*mx
    errors = [v-a-b*u for u,v in zip(x,y)]
    sse = fsum(e*e for e in errors); sst = fsum((v-my)**2 for v in y)
    return a,b,sqrt(sse/(n-2)),1-sse/sst if sst else None


def taylor_exp(x, order):
    """Aproxima exp(x) alrededor de cero por recurrencia; O(order)."""
    if not isinstance(order,int) or not 0 <= order <= 20: raise ValueError('Orden de Taylor inválido.')
    term=1.; total=1.
    for k in range(1,order+1):
        term *= x/k; total += term
    return total


def trapezoid(f,a,b,n):
    """Trapecio compuesto de n subintervalos; O(n)."""
    if not isinstance(n,int) or n<1: raise ValueError('n debe ser entero positivo.')
    h=(b-a)/n
    return h*((f(a)+f(b))/2+fsum(f(a+i*h) for i in range(1,n)))


def simpson(f,a,b,n):
    """Simpson 1/3 compuesto; n par; O(n)."""
    if not isinstance(n,int) or n<2 or n%2: raise ValueError('Simpson requiere n par y positivo.')
    h=(b-a)/n
    return h/3*(f(a)+f(b)+fsum((4 if i%2 else 2)*f(a+i*h) for i in range(1,n)))


def phi(z):
    return exp(-z*z/2)/sqrt(2*pi)


def survival(z):
    """Referencia analítica de la cola normal (solo validación)."""
    return erfc(z/sqrt(2))/2
