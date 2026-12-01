"""Pipeline AR(1), Taylor y cuadratura normal para un periodo observado."""
from math import log, exp, sqrt, fsum, isfinite
from .numerics import regression,taylor_exp,trapezoid,simpson,phi,survival
from .data import parse_csv


def analyze(content, amount=20000., budget=74800., order=2, n=128, stress=1., scenario=0.):
    for val in (amount,budget,stress,scenario):
        if not isfinite(val): raise ValueError('Parámetros no finitos.')
    if not 0<amount<=1e9 or not 0<budget<=1e12: raise ValueError('Monto y presupuesto deben ser positivos y razonables.')
    if not isinstance(order,int) or not 1<=order<=8: raise ValueError('Taylor: orden entre 1 y 8.')
    if not isinstance(n,int) or not 4<=n<=4096 or n%2: raise ValueError('Subintervalos: número par entre 4 y 4096.')
    if not .25<=stress<=5 or not -.2<=scenario<=.2: raise ValueError('Escenario fuera de rango.')
    rows,skipped=parse_csv(content); dates,prices=zip(*rows)
    returns=[log(b/a) for a,b in zip(prices,prices[1:])]
    x=returns[:-1]; y=returns[1:]; split=int(len(x)*.8)
    a0,b0,s0,r20=regression(x[:split],y[:split]); actual=y[split:]; pred=[a0+b0*v for v in x[split:]]
    rmse=sqrt(fsum((u-v)**2 for u,v in zip(actual,pred))/len(actual)); baseline=sqrt(fsum(v*v for v in actual)/len(actual))
    a,b,s,r2=regression(x,y); mu=a+b*returns[-1]; sigma=s*stress
    if sigma<1e-10: raise ValueError('Volatilidad residual casi nula; use otra serie.')
    if abs(mu)+10*sigma>5: raise ValueError('Serie demasiado extrema para este modelo local.')
    base=amount*prices[-1]; threshold=log(budget/base); z=(threshold-mu)/sigma
    lower=max(-10.,min(10.,z)); upper=10.
    def cost(z): return base*taylor_exp(mu+sigma*z,order)
    # El evento de excedencia usa el umbral exacto. El sobrecosto aproximado se trunca en cero.
    def excess(z): return max(0.,cost(z)-budget)*phi(z)
    def exact_excess(z): return max(0.,base*exp(mu+sigma*z)-budget)*phi(z)
    def measure(method,k):
        return method(phi,lower,upper,k),method(excess,lower,upper,k)
    p,el=measure(simpson,n); pt,elt=measure(trapezoid,n)
    # E[(C-B)+] exacta bajo lognormal; no se usa para calcular el resultado numérico.
    refp=survival(z); refel=max(0.,base*exp(mu+sigma*sigma/2)*survival(z-sigma)-budget*refp)
    ref_taylor=simpson(excess,lower,upper,8192)
    conv=[]
    for k in (8,16,32,64,128,256,512,1024):
        pv,ev=measure(simpson,k); tv,te=measure(trapezoid,k)
        conv.append(dict(n=k,simpson=pv,trapecio=tv,error_simpson=abs(pv-refp),error_trapecio=abs(tv-refp),perdida_simpson=ev,perdida_trapecio=te,error_perdida_simpson=abs(ev-ref_taylor),error_perdida_trapecio=abs(te-ref_taylor)))
    taylor=[]
    for k in range(1,9):
        approx=base*taylor_exp(scenario,k); exact=base*exp(scenario)
        taylor.append(dict(orden=k,aprox=approx,exacto=exact,error=abs(approx-exact),relativo=abs(approx-exact)/exact))
    density=[dict(z=i/10,r=mu+sigma*i/10,f=phi(i/10)) for i in range(-60,61)]
    start=split+2
    return dict(count=len(rows),skipped=skipped,first=dates[0],last=dates[-1],spot=prices[-1],base=base,budget=budget,amount=amount,mu=mu,sigma=sigma,raw_sigma=s,a=a,b=b,r2=r2,train_r2=r20,train_count=split,test_count=len(actual),rmse=rmse,baseline=baseline,threshold=threshold,z=z,prob=p,prob_trap=pt,prob_ref=refp,loss=el,loss_trap=elt,loss_ref=refel,loss_taylor_ref=ref_taylor,loss_exact_quad=simpson(exact_excess,lower,upper,8192),order=order,n=n,stress=stress,scenario=scenario,scenario_exact=base*exp(scenario),scenario_approx=base*taylor_exp(scenario,order),conv=conv,taylor=taylor,density=density,history=[dict(date=d,value=v) for d,v in rows],test=[dict(date=dates[start+i],actual=v,pred=pred[i]) for i,v in enumerate(actual)])
