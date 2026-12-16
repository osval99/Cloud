import json,subprocess,sys,csv
def cli(*a):
    p=subprocess.run(["/opt/bin/fierro-cli",*a,"--output","json"],capture_output=True,text=True,cwd="/tmp")
    d=json.loads(p.stdout or "{}")
    if "error" in d: sys.exit(str(d["error"]))
    return d
def ventas(d0,d1):
    rng=lambda:f'{{"fromDate":"{d0}","toDate":"{d1}","sucursal":"SUC3"}}'
    cols=f'id,isbn,title,character,stock_all,firme,consigned_context={{"provider":"PLA"}},sales_between_dates={rng()},creation_date'
    out,off=[],0
    while True:
        d=cli("book","search","--filter",f'sale_date_range={{"dateRange":["{d0}","{d1}"],"sucursal":"SUC3"}}',"--columns",cols,"--limit","200","--offset",str(off))
        out+=d["items"]
        if not d.get("next_offset"):return out
        off=d["next_offset"]
if __name__=="__main__":
    d0,d1,extra0,extra1=sys.argv[1:5]  # periodo y día(s) posteriores para corregir stock
    P=ventas(d0,d1)
    E={x["id"]:x["sales_between_dates"] for x in ventas(extra0,extra1)} if extra0!="-" else {}
    res=[]
    for x in P:
        if x["character"]=="USADO":continue
        C=x["consigned_context"] or 0
        if C<=0:continue
        S=(x["stock_all"] or 0)+E.get(x["id"],0)
        V=x["sales_between_dates"] or 0
        b=min(S+V,C)-min(S,C)
        if b>0:res.append((x["id"],x["isbn"],x["title"],x["creation_date"],b))
    json.dump(res,open(sys.argv[5],"w"),ensure_ascii=False)
    print(len(P),"vendidos;",len(res),"libros,",sum(r[4] for r in res),"ej.")
