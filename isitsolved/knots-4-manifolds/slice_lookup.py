import database_knotinfo, os
def build():
    d=os.path.dirname(database_knotinfo.__file__)
    f=d+'/csv_data/knotinfo_data_complete.csv'
    with open(f) as fh:
        hdr=fh.readline().rstrip('\n').split('|')
        cols=hdr[::2]  # even indices = real field names
        idx={c:i for i,c in enumerate(cols)}
        iname=idx['name']; is4g=idx.get('smooth_four_genus'); irib=idx.get('ribbon')
        s4g={}; rib={}
        for line in fh:
            v=line.rstrip('\n').split('|')[::2]
            if len(v)<=max(iname,is4g or 0): continue
            nm=v[iname].strip()
            if is4g is not None and is4g<len(v): s4g[nm]=v[is4g].strip()
            if irib is not None and irib<len(v): rib[nm]=v[irib].strip()
    return s4g,rib
if __name__=='__main__':
    s4g,rib=build()
    for k in ['3_1','6_1','8_8','8_20','9_46','10_3','11n34','K11n34','12n_0888']:
        print(k,'s4g=',s4g.get(k),'ribbon=',rib.get(k))
    print('total knots:',len(s4g),'| smoothly slice (s4g==0):',sum(1 for v in s4g.values() if v=='0'))
