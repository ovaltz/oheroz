import pickle, sys, numpy as np
k = sys.argv[3]
A = pickle.load(open(sys.argv[1], 'rb'))[k]; B = pickle.load(open(sys.argv[2], 'rb'))[k]
def rgb(p, f):
    P = np.vstack([[0, 0, 0], np.array(p, float)])
    return P[f], f > 0
for n in A[1]:
    if n not in B[1] or n.startswith('_'): continue
    ra, ma = rgb(A[0], A[1][n]); rb, mb = rgb(B[0], B[1][n])
    d = np.sqrt(((ra - rb) ** 2).sum(-1))
    print('%-8s opacos %4d->%4d  sumiram %3d  novos %3d  cor mudou>40: %3d' % (n, ma.sum(), mb.sum(), (ma & ~mb).sum(), (mb & ~ma).sum(), (ma & mb & (d > 40)).sum()))
