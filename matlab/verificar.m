% RiskLab: verificacion independiente de los metodos (MATLAB/Octave).
% Ejecutar desde la carpeta raiz: run('matlab/verificar.m')
root=fileparts(fileparts(mfilename('fullpath')));
fid=fopen(fullfile(root,'data','demo_sintetico.csv'),'r');
assert(fid>0); fgetl(fid); c=textscan(fid,'%s%f','Delimiter',','); fclose(fid);
S=c{2}; r=diff(log(S)); x=r(1:end-1); y=r(2:end); N=length(x);
b=sum((x-mean(x)).*(y-mean(y)))/sum((x-mean(x)).^2); a=mean(y)-b*mean(x);
sigma=sqrt(sum((y-a-b*x).^2)/(N-2)); mu=a+b*r(end);
D=20000; B=74800; C0=D*S(end); z=(log(B/C0)-mu)/sigma;
lo=max(-10,min(10,z)); n=128; grid=linspace(lo,10,n+1); h=(10-lo)/n;
f=exp(-grid.^2/2)/sqrt(2*pi); rr=mu+sigma*grid;
T=1+rr+rr.^2/2; g=max(0,C0*T-B).*f;
weights=ones(1,n+1); weights(2:2:n)=4; weights(3:2:n-1)=2;
prob=h/3*sum(weights.*f); loss=h/3*sum(weights.*g);
trap=h*(sum(f(2:end-1))+(f(1)+f(end))/2);
fprintf('a=%.10f b=%.10f sigma=%.10f\n',a,b,sigma);
fprintf('Simpson P=%.10f, Trapecio P=%.10f, Referencia P=%.10f\n',prob,trap,erfc(z/sqrt(2))/2);
fprintf('Sobrecosto esperado Taylor: %.8f PEN\n',loss);
