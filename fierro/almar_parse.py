import re,subprocess,sys,csv
def num(s): return float(s.replace('$','').replace('.','').replace(',','.').strip())
for f in sys.argv[1:]:
    t=subprocess.run(['pdftotext','-layout',f,'-'],capture_output=True,text=True).stdout
    orig=t.split('DUPLICADO')[0]
    g=lambda p: (re.search(p,orig) or [None,''])[1]
    rows=[]
    for l in orig.splitlines():
        m=re.match(r'\s*(\d+)\s+(\d{10,13}|\S+)\s+(.*?)\s+\$ ([\d.,]+)\s+([\d.]+)\s+\$ ([\d.,]+)\s+\$ ([\d.,]+)\s*$',l)
        if m: rows.append((m[2],int(m[1]),num(m[4]),float(m[5]),num(m[7]),m[3]))
    tot=num(g(r'Total: \$ ([\d.,]+)'))
    print(f, g(r'Tipo: (.*)').strip(), g(r'(FC B [\d-]+)'), g(r'Fecha: ([\d-]+)'), 'Venc:',g(r'Vencimiento:\s*(\S*)'), 'Remitos:',g(r'Remitos: (\S+)'), 'Cliente:',g(r'Razón social: (.*?)\s{2}'))
    print('  lineas',len(rows),'(pdf',g(r'Lineas: (\d+)'),') cant',sum(r[1] for r in rows),'(pdf',g(r'Cant.: (\d+)'),') total',round(sum(r[4] for r in rows),2),'pdf',tot)
    with open(f.replace('.pdf','.csv'),'w',newline='') as o:
        w=csv.writer(o); w.writerow(['ISBN','Cantidad','Precio','Descuento','Total','Titulo']); w.writerows(rows)
