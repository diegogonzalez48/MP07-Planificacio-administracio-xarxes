#!/usr/bin/env python3
"""Prova el laboratori de Linux amb les solucions de docs/laboratori-linux.md. Ús: sudo python3 proves/prova.py --sí"""
import contextlib, io, os, pathlib, sys, time
ARREL = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(ARREL), str(ARREL.parent / 'lab')]
import xarxa as x
from blocs import bloc

if '--sí' not in sys.argv or os.geteuid():
    sys.exit(__doc__)
mal = []
ARREGLA = ['@sw2\nbridge vlan add dev eth0 vid 20\n', '@r2 frr\ninterface eth1\nno ip ospf hello-interval\n', '@r1\nsysctl -qw net.ipv4.ip_forward=1\n',
           '@pc4\nip route replace default via 192.168.20.1\n', '@r1\nnft add rule ip nat sortida oifname eth0 ip saddr 192.168.0.0/16 masquerade\n',
           '@r3\nnft delete table inet avaria\n', '@r1 frr\ninterface eth3.10\nno ipv6 nd ra-lifetime\n']


def diu(ok, text, detall=''):
    print(('BÉ    ' if ok else 'FALLA ') + text + ('' if ok else '\n' + detall), flush=True)
    if not ok:
        mal.append(text)


def corregeix(quines):
    s = io.StringIO()
    try:
        with contextlib.redirect_stdout(s):
            ok = x.comprova(quines)
    except SystemExit as e:
        return False, s.getvalue() + str(e)
    return ok, s.getvalue()


def estat():
    o = ''
    for r in x.ROUTERS:
        for c in ('show ip ospf neighbor', 'show ipv6 ospf6 neighbor', 'show ip route', 'show ipv6 route', 'show running-config'):
            o += f'--- {r} {c}\n' + x.vtysh(r, c)[1]
        o += x.dins(r, 'ip -br a')[1] + x.sh(f'tail -n 5 {x.FRR}/{r}/*.sortida')[1]
    return o + x.dins('pc1', 'ip a; ip -6 route')[1]


print(x.sh('. /etc/os-release; echo $PRETTY_NAME; dpkg-query -W frr nftables; uname -r')[1])
x.munta()
for n in x.PRACTIQUES:
    ok, s = corregeix([n])
    diu(not ok, f'pràctica {n}: abans de la solució, el corrector no la dona per bona', s)
    try:
        x.executa(bloc('laboratori-linux.md', f'title="p{n}.txt"'))
    except SystemExit as e:
        diu(False, f'pràctica {n}: la solució s\'aplica', str(e))
    ok, s = corregeix([n])
    print(s)
    if n == 3 and not ok:
        x.dins('r1', 'ip link set eth2 down'); time.sleep(5)
        for r in x.ROUTERS: print(r, x.dins(r, 'ip route; ip neigh; sysctl net.ipv4.conf.all.rp_filter net.ipv4.conf.eth1.rp_filter')[1], x.vtysh(r, 'show ip route')[1][500:])
        print(x.dins('pc1', 'ping -n -c 2 -w 4 192.168.30.10; ip route get 192.168.30.10')[1])
        for r, i in (('r2', '172.16.23.2'), ('r3', '192.168.10.11'), ('r3', '172.16.12.1'), ('r1', '192.168.30.10')): print(r, i, x.dins(r, 'ping -n -c 2 -w 3 ' + i)[1])
    diu(ok, f'pràctica {n}: amb la solució, tot bé', estat())
ok, s = corregeix(list(x.PRACTIQUES))
diu(ok, 'totes juntes, al final', s)
if not mal:
    for i, (que, _) in enumerate(x.AVARIES):
        with contextlib.redirect_stdout(io.StringIO()):
            x.avaria([str(i + 1)])
        time.sleep(50)
        ok, s = corregeix(list(x.PRACTIQUES))
        diu(not ok, f'avaria {i + 1}: el corrector la detecta. {que}', s)
        print('\n'.join('        ' + l for l in s.splitlines() if 'FALTA' in l))
        x.executa(ARREGLA[i])
        x.ESTAT.unlink()
        time.sleep(15)
        ok, s = corregeix(list(x.PRACTIQUES))
        diu(ok, f'avaria {i + 1}: arreglada, tot torna a anar bé', s)
x.desmunta()
diu(not x.muntats() and not x.sh('pgrep -af "[m]p07-"')[1], 'desmunta no deixa res', x.sh('pgrep -af "[m]p07-"')[1])
print(f'\n{len(mal)} malament')
sys.exit(bool(mal))
