#!/usr/bin/env python3
"""Laboratori de xarxa de l'MP07 dins d'un sol Ubuntu 26.04: encaminadors (FRRouting), commutadors (pont de Linux) i PC.

  sudo python3 lab/xarxa.py munta                 crea la xarxa, amb els equips «de fàbrica»
  sudo python3 lab/xarxa.py consola r1            obre un terminal dins d'un equip (surt amb exit)
  sudo python3 lab/xarxa.py frr r1                obre la consola de FRRouting d'un encaminador
  sudo python3 lab/xarxa.py executa p3.txt        aplica un fitxer d'ordres teu
  sudo python3 lab/xarxa.py comprova 3            corregeix la pràctica 3 (sense número, totes)
  sudo python3 lab/xarxa.py avaria [--quina]      espatlla alguna cosa; amb --quina, diu què era
  sudo python3 lab/xarxa.py desmunta              ho esborra tot

Només crea equips amb nom «mp07-…», i només esborra aquests. Fes-lo servir en una màquina virtual."""
import json, os, pathlib, random, re, shutil, subprocess, sys, time

PRE, ROUTERS, PCS = 'mp07-', ('r1', 'r2', 'r3'), ('pc1', 'pc2', 'pc3', 'pc4')
SWITCHES, ALTRES = ('sw1', 'sw2'), ('isp', 'web')
EQUIPS = ROUTERS + SWITCHES + PCS + ALTRES
ESTAT, FRR = pathlib.Path('/run/mp07-avaria'), pathlib.Path('/run/mp07-frr')
CABLES = '''isp eth0 r1 eth0
r1 eth1 r2 eth0
r1 eth2 r3 eth0
r2 eth1 r3 eth1
r1 eth3 sw1 eth0
sw1 eth1 pc1 eth0
sw1 eth2 pc2 eth0
sw1 eth3 sw2 eth0
sw2 eth1 pc3 eth0
sw2 eth2 pc4 eth0
r3 eth2 web eth0'''
ADRECES = '''isp eth0 203.0.113.1/24 2001:db8:ffff::1/64
r1 eth0 203.0.113.2/24 2001:db8:ffff::2/64
r1 eth1 172.16.12.1/30 2001:db8:7:12::1/64
r1 eth2 172.16.13.1/30 2001:db8:7:13::1/64
r2 eth0 172.16.12.2/30 2001:db8:7:12::2/64
r2 eth1 172.16.23.1/30 2001:db8:7:23::1/64
r3 eth0 172.16.13.2/30 2001:db8:7:13::2/64
r3 eth1 172.16.23.2/30 2001:db8:7:23::2/64
r3 eth2 192.168.30.1/24 2001:db8:7:30::1/64
web eth0 192.168.30.10/24 2001:db8:7:30::10/64
pc1 eth0 192.168.10.11/24
pc2 eth0 192.168.20.12/24
pc3 eth0 192.168.10.13/24
pc4 eth0 192.168.20.14/24'''
WEB = '''import http.server,socket,sys,threading
nom=sys.argv[1].encode()
class M(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(nom+b" "+str(s.server.server_port).encode()+b"\\n")
    def log_message(s,*a): pass
class S(http.server.ThreadingHTTPServer): address_family=socket.AF_INET6
for p in sys.argv[2:]: threading.Thread(target=S(("::",int(p)),M).serve_forever).start()'''
ESCOLTA = '''import socket,sys
s=socket.socket(socket.AF_PACKET,socket.SOCK_RAW,socket.htons(3)); s.bind(("eth0",0)); s.settimeout(3); print("a punt",flush=True)
try:
    while True:
        if sys.argv[1].encode() in s.recv(2000): print("SENT"); break
except TimeoutError: pass'''
CRIDA = '''import socket,sys
s=socket.socket(socket.AF_PACKET,socket.SOCK_RAW); s.bind(("eth0",0x88b5))
for _ in range(3): s.send(b"\\xff"*6+s.getsockname()[4]+b"\\x88\\xb5"+sys.argv[1].encode().ljust(60))'''


def sh(ordre, entrada=None, t=60):
    r = subprocess.run(ordre, shell=isinstance(ordre, str), executable='/bin/bash' if isinstance(ordre, str) else None,
                       capture_output=True, text=True, input=entrada, timeout=t, errors='replace')
    return r.returncode, r.stdout + r.stderr


def dins(equip, ordre, **k):
    return sh(['ip', 'netns', 'exec', PRE + equip, 'bash', '-c', ordre], **k)


def cal(resultat):
    if resultat[0]:
        sys.exit('No ha funcionat:\n' + resultat[1].strip())
    return resultat[1]


def muntats():
    return [e for e in EQUIPS if pathlib.Path('/run/netns', PRE + e).exists()]


# ---------------------------------------------------------------- muntar i desmuntar
def munta():
    if muntats():
        sys.exit('Ja hi ha una xarxa muntada. Si la vols de nou: desmunta, i torna a muntar.')
    if not pathlib.Path('/usr/lib/frr/zebra').exists():
        sys.exit('Falta FRRouting: sudo apt install frr nftables curl')
    for e in EQUIPS:
        cal(sh(f'ip netns add {PRE}{e}'))
        fwd = int(e in ('r2', 'r3', 'isp'))         # r1 ve sense: activar-ho és part de la pràctica 2
        cal(dins(e, f'ip link set lo up; sysctl -qw net.ipv4.ip_forward={fwd} net.ipv6.conf.all.forwarding={fwd} '
                    'net.ipv6.conf.default.accept_dad=0 net.ipv6.conf.all.accept_dad=0'))
    for c in CABLES.splitlines():
        a, ia, b, ib = c.split()
        cal(sh(f'ip link add {ia} netns {PRE}{a} type veth peer name {ib} netns {PRE}{b} && '
               f'ip -n {PRE}{a} link set {ia} up && ip -n {PRE}{b} link set {ib} up'))
    for s in SWITCHES:
        cal(dins(s, 'ip link add br0 type bridge vlan_filtering 1 && ip link set br0 up; '
                    'for p in $(ls /sys/class/net | grep eth); do ip link set $p master br0 || exit 1; done'))
    for l in ADRECES.splitlines():
        e, i, *aa = l.split()
        for a in aa:
            cal(dins(e, f'ip addr add {a} dev {i}'))
    for e, passarela in (('pc1', '192.168.10.1'), ('pc3', '192.168.10.1'), ('pc2', '192.168.20.1'), ('pc4', '192.168.20.1'),
                         ('web', '192.168.30.1'), ('web', '2001:db8:7:30::1')):
        cal(dins(e, f'ip {"-6" if ":" in passarela else ""} route add default via {passarela}'))
    cal(dins('isp', 'ip -6 route add 2001:db8:7::/48 via 2001:db8:ffff::2'))
    for r in ROUTERS:
        engega_frr(r)
    for e, ports in (('isp', '80'), ('web', '80 81'), ('pc1', '80'), ('pc2', '80')):
        subprocess.Popen(['ip', 'netns', 'exec', PRE + e, sys.executable, '-I', '-c', WEB, e, *ports.split()],
                         stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print('Xarxa muntada:', ', '.join(EQUIPS) + '. Comença per la pràctica 1.')


def frr(r, *args):
    """Una ordre de FRRouting dins d'un encaminador. Cada un té el seu /run/frr i el seu /etc/frr, muntats només per a ell:
    així els perfils d'AppArmor d'Ubuntu valen tal com són, i no cal relaxar-ne cap."""
    return ['ip', 'netns', 'exec', PRE + r, 'unshare', '-m', 'sh', '-c',
            'mount --bind "$0/run" /run/frr && mount --bind "$0/etc" /etc/frr && exec "$@"', str(FRR / r), *args]


def engega_frr(r):
    b = FRR / r
    cal(sh(f'mkdir -p /run/frr {FRR} && chmod 755 {FRR} && install -d {b} && install -d -o frr -g frr -m 755 {b}/run && install -d -o frr -g frr -m 750 {b}/etc && '
           f'echo "service integrated-vtysh-config" > {b}/etc/vtysh.conf && : > {b}/etc/frr.conf && '
           f'chown frr:frr {b}/etc/*.conf && chmod 640 {b}/etc/*.conf'))
    for d in ('mgmtd', 'zebra', 'staticd', 'ospfd', 'ospf6d'):
        if pathlib.Path('/usr/lib/frr', d).exists():
            # -P 0: cap consola per TCP, només pel sòcol local
            sortida = b / f'{d}.sortida'
            with open(sortida, 'w') as o:
                subprocess.run(frr(r, f'/usr/lib/frr/{d}', '-d', '-P', '0'), stdin=subprocess.DEVNULL, stdout=o, stderr=o, timeout=30)
            if not espera(lambda: (b / 'run' / f'{d}.vty').exists(), 10):
                sys.exit(f'{r}: no ha engegat {d}.\n' + sortida.read_text() + sh('journalctl -k -g DENIED -n 5 --no-pager -o cat')[1])
    cal(vtysh(r, 'configure terminal\nhostname ' + r + '\nend'))


def desmunta():
    for e in muntats():
        pids = sh(f'ip netns pids {PRE}{e}')[1].split()          # només els processos que viuen dins dels nostres equips
        for p in pids:
            if p.isdigit() and int(p) != os.getpid():
                sh(['kill', p])
        time.sleep(.2)
        sh(f'ip netns del {PRE}{e}')
    if FRR.is_dir():
        shutil.rmtree(FRR)
    ESTAT.unlink(missing_ok=True)
    print('Xarxa desmuntada.')


# ---------------------------------------------------------------- executar ordres
def vtysh(r, text):
    linies = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith('!')]
    o = frr(r, 'vtysh')
    for l in linies:
        o += ['-c', l]
    codi, s = sh(o)
    dolentes = [l for l in s.splitlines() if l.startswith('%')]
    return (codi or int(bool(dolentes))), s


def executa(text):
    """Seccions «@equip» (ordres de Linux) i «@equip frr» (ordres de FRRouting)."""
    for i, tros in enumerate(re.split(r'^@', text, flags=re.M)):
        cap, _, cos = tros.partition('\n')
        if i == 0:
            if [l for l in tros.splitlines() if l.strip() and not l.startswith('#')]:
                sys.exit('La primera línia ha de dir a quin equip va, per exemple: @r1')
            continue
        equip, *mode = cap.split()
        if equip not in EQUIPS or mode not in ([], ['frr']) or (mode and equip not in ROUTERS):
            sys.exit(f'No entenc la secció «@{cap}».')
        codi, s = vtysh(equip, 'configure terminal\n' + cos + '\nend') if mode else dins(equip, 'set -e\n' + cos)
        if codi:
            sys.exit(f'Error a @{cap}:\n{s.strip()}')
        print(f'@{cap}: fet')


# ---------------------------------------------------------------- comprovar
def espera(f, s=12):
    fi = time.time() + s
    while True:
        r = f()
        if r or time.time() > fi:
            return r
        time.sleep(.5)


def ping(a, ip):
    return dins(a, f'ping -n -c 1 -w 5 {ip}')[0] == 0          # fins a 5 segons: el primer paquet pot esperar l'ARP


def web(a, desti, port=80, resposta=None):
    d = f'[{desti}]' if ':' in desti else desti
    codi, s = dins(a, f'curl -s -m 3 --noproxy "{desti}" http://{d}:{port}/')
    return codi == 0 and (resposta is None or s.split()[:1] == [resposta])


def js(equip, ordre, frr=False):
    codi, s = vtysh(equip, ordre + ' json') if frr else dins(equip, ordre)
    try:
        return json.loads(s)
    except ValueError:
        return {} if frr else []


def senten(emissor):
    """Quins PC reben una difusió enviada per aquest PC: és la prova de veritat d'una VLAN."""
    marca = f'mp07-{random.getrandbits(48):x}'
    pp = {e: subprocess.Popen(['ip', 'netns', 'exec', PRE + e, sys.executable, '-I', '-c', ESCOLTA, marca], stdout=subprocess.PIPE, text=True)
          for e in PCS if e != emissor}
    for p in pp.values():
        p.stdout.readline()
    dins(emissor, f"{sys.executable} -I - {marca} <<'FI'\n{CRIDA}\nFI")
    return {e for e, p in pp.items() if 'SENT' in p.communicate()[0]}


def vlans(sw):
    return {d['ifname']: {v['vlan']: v.get('flags', []) for v in d.get('vlans', [])} for d in js(sw, 'bridge -j vlan show')}


def ip6(pc):
    for d in js(pc, 'ip -j -6 addr show dev eth0 scope global'):
        for a in d.get('addr_info', []):
            if a['local'].startswith('2001:db8:7:'):
                return a['local']


def sense_enllac(equip, interficie, prova):
    """Fa la prova amb un cable desconnectat, i el torna a connectar passi el que passi."""
    v6 = [a for l in ADRECES.splitlines() if l.startswith(f'{equip} {interficie} ') for a in l.split()[2:] if ':' in a]
    dins(equip, f'ip link set {interficie} down')
    try:
        return prova()
    finally:
        # En baixar una interfície, Linux n'esborra les adreces IPv6
        dins(equip, f'ip link set {interficie} up; ' + ' '.join(f'ip -6 addr replace {a} dev {interficie};' for a in v6))


def veins(r, v6=False):
    d = js(r, 'show ipv6 ospf6 neighbor' if v6 else 'show ip ospf neighbor', True).get('neighbors', {})
    if v6:
        return sum(str(x.get('state', '')).startswith('Full') for x in d)
    return sum('Full' in str(x.get('nbrState', x.get('state', ''))) for l in d.values() for x in l)


def rutes(r, v6=False):
    return js(r, f'show {"ipv6" if v6 else "ip"} route', True)


def origen(r, xarxa, v6=False):
    return {x['protocol'] for x in rutes(r, v6).get(xarxa, []) if x.get('selected') or x.get('installed')}


def reconverge():
    espera(lambda: veins('r1') == 2 and veins('r2') == 2 and veins('r3') == 2, 50)


def p1():
    yield 'pc1 i pc3 (VLAN 10) es veuen', ping('pc1', '192.168.10.13'), 'el port de pc3 i el troncal, a sw2'
    yield 'pc2 i pc4 (VLAN 20) es veuen', ping('pc2', '192.168.20.14'), 'el port de pc4 i el troncal, a sw2'
    yield 'una difusió de pc1 només arriba a la VLAN 10', senten('pc1') == {'pc3'}, 'hi ha algun port amb una VLAN de més'
    yield 'una difusió de pc4 només arriba a la VLAN 20', senten('pc4') == {'pc2'}, 'hi ha algun port amb una VLAN de més'
    v = {s: vlans(s) for s in SWITCHES}
    troncals = [v['sw1'].get('eth0', {}), v['sw1'].get('eth3', {}), v['sw2'].get('eth0', {})]
    yield 'els troncals porten la 10 i la 20, etiquetades, i cap més', all(set(t) == {10, 20} and not any(t.values()) for t in troncals), 'bridge vlan show, a sw1 (eth0 i eth3) i a sw2 (eth0)'
    yield 'la VLAN 1 no és a cap port amb cable', not any(1 in p for s in v.values() for n, p in s.items() if n != 'br0'), 'bridge vlan del dev … vid 1'


def p2():
    yield 'pc1 arriba a la seva passarel·la', ping('pc1', '192.168.10.1'), 'la subinterfície eth3.10 de r1'
    yield 'pc4 arriba a la seva passarel·la', ping('pc4', '192.168.20.1'), 'la subinterfície eth3.20 de r1'
    yield 'pc1 arriba a pc4, d\'una VLAN a l\'altra', ping('pc1', '192.168.20.14'), 'el reenviament de r1: sysctl net.ipv4.ip_forward'
    yield 'hi arriba passant per r1 (TTL 63)', 'ttl=63' in dins('pc1', 'ping -n -c 1 -w 5 192.168.20.14')[1], 'si el TTL és 64, són a la mateixa VLAN'


def p3():
    yield 'pc1 arriba a web', ping('pc1', '192.168.30.10'), 'rutes d\'anada a r1 i de tornada a r3'
    yield 'pc4 arriba a web', ping('pc4', '192.168.30.10'), 'la tornada de 192.168.20.0/24'
    yield 'pc1 arriba a r2 pels dos costats', ping('pc1', '172.16.12.2') and ping('pc1', '172.16.23.1'), 'les rutes de r2'
    yield 'el camí normal és r1 – r3', '172.16.13.2' in {h.get('ip') for x in rutes('r1').get('192.168.30.0/24', []) if x.get('selected') for h in x.get('nexthops', [])}, 'la ruta principal ha d\'anar per 172.16.13.2'
    yield 'si cau l\'enllaç r1 – r3, hi arriba per r2', sense_enllac('r1', 'eth2', lambda: espera(lambda: ping('pc1', '192.168.30.10'))), 'rutes flotants a r1 i a r3. Si hi són: show ip route amb el cable tret. La principal diu «recursive»?'


def p4():
    n = [espera(lambda: veins(r) == 2, 50) and 2 for r in ROUTERS]
    yield 'cada encaminador té dos veïns en estat Full', n == [2, 2, 2], 'show ip ospf neighbor'
    yield 'r1 aprèn 192.168.30.0/24 per OSPF', espera(lambda: origen('r1', '192.168.30.0/24') == {'ospf'}), 'encara hi ha la ruta estàtica? Guanya sempre (distància 1 contra 110)'
    yield 'r3 aprèn les dues VLAN per OSPF', all(espera(lambda: origen('r3', x) == {'ospf'}) for x in ('192.168.10.0/24', '192.168.20.0/24')), 'eth3.10 i eth3.20 han de ser a l\'àrea 0'
    yield 'r2 i r3 reben la ruta per defecte de r1', all(espera(lambda: origen(r, '0.0.0.0/0') == {'ospf'}) for r in ('r2', 'r3')), 'default-information originate, i que no quedin les estàtiques'
    i = {r: js(r, 'show ip ospf interface', True).get('interfaces', {}) for r in ROUTERS}
    pas = [('r1', 'eth3.10'), ('r1', 'eth3.20'), ('r3', 'eth2')]
    yield 'cap Hello cap als usuaris: eth3.10, eth3.20 i eth2 de r3, passives', all(i[r].get(x, {}).get('timerPassiveIface') or i[r].get(x, {}).get('passive') for r, x in pas), 'ip ospf passive'
    c = {r: vtysh(r, 'show running-config')[1] for r in ROUTERS}
    yield 'els enllaços entre encaminadors, autenticats amb HMAC-SHA-256', all(x.count('ip ospf authentication key-chain') >= 2 and 'hmac-sha-256' in x for x in c.values()), 'key chain, i ip ospf authentication key-chain a cada enllaç'
    yield 'si cau l\'enllaç r1 – r3, OSPF troba el camí per r2', sense_enllac('r1', 'eth2', lambda: espera(lambda: ping('pc1', '192.168.30.10'), 30)), 'el veïnatge r2 – r3'
    reconverge()


def p5():
    a = {p: espera(lambda: ip6(p), 40) for p in ('pc1', 'pc4')}
    yield 'pc1 s\'ha fet una adreça de la VLAN 10', str(a['pc1']).startswith('2001:db8:7:10:'), 'r1 ha d\'enviar RA per eth3.10: no ipv6 nd suppress-ra'
    yield 'pc4 s\'ha fet una adreça de la VLAN 20', str(a['pc4']).startswith('2001:db8:7:20:'), 'r1 ha d\'enviar RA per eth3.20'
    yield 'la passarel·la de pc1 és una adreça fe80::', any(str(r.get('gateway', '')).startswith('fe80') for r in js('pc1', 'ip -j -6 route show default')), 'la posa el RA'
    yield 'cada encaminador té dos veïns OSPFv3 en estat Full', all(espera(lambda: veins(r, True) == 2, 50) for r in ROUTERS), 'show ipv6 ospf6 neighbor'
    yield 'r3 aprèn les dues VLAN per OSPFv3', all(espera(lambda: origen('r3', x, True) == {'ospf6'}) for x in ('2001:db8:7:10::/64', '2001:db8:7:20::/64')), 'ipv6 ospf6 area 0 a eth3.10 i eth3.20'
    yield 'pc1 obre el web de web per IPv6', espera(lambda: web('pc1', '2001:db8:7:30::10', 80, 'web')), 'reenviament IPv6 a r1: sysctl net.ipv6.conf.all.forwarding'
    yield 'pc4 surt a Internet per IPv6, sense NAT', espera(lambda: web('pc4', '2001:db8:ffff::1', 80, 'isp')), 'la ruta ::/0 de r1'


def p6():
    yield 'pc1 surt a Internet per IPv4', web('pc1', '203.0.113.1', 80, 'isp'), 'masquerade a la sortida per eth0'
    dins('isp', 'nft delete table inet mira 2>/dev/null; nft "add table inet mira; add chain inet mira e { type filter hook input priority 0; }; '
                'add rule inet mira e ip saddr 203.0.113.2 tcp dport 80 counter; add rule inet mira e ip saddr 192.168.0.0/16 counter"')
    web('pc4', '203.0.113.1')
    vist = [int(x) for x in re.findall(r'packets (\d+)', dins('isp', 'nft list table inet mira; nft delete table inet mira')[1])]
    yield 'a fora només es veu l\'adreça de r1', len(vist) == 2 and vist[0] > 0 and vist[1] == 0, 'conntrack -L a r1, o tcpdump a isp'
    yield 'des d\'Internet, 203.0.113.2:8080 obre el web de web', web('isp', '203.0.113.2', 8080, 'web'), 'dnat cap a 192.168.30.10:80, només per al que entra per eth0'
    yield 'el port 81 de web (administració) no es publica', not web('isp', '203.0.113.2', 81) and not web('isp', '203.0.113.2', 8081), 'publica només el que cal'


def p7():
    pc1 = str(ip6('pc1'))
    yield 'els PC continuen sortint, per IPv4 i per IPv6', web('pc1', '203.0.113.1') and web('pc4', '2001:db8:ffff::1'), 'ct state established,related accept; i la sortida per eth0'
    yield 'des d\'Internet no s\'arriba a pc1 per IPv6', not web('isp', pc1), 'a IPv6 no hi ha NAT que tapi res: ho ha de fer el tallafoc'
    yield 'des d\'Internet s\'arriba al web públic, pels dos protocols', web('isp', '203.0.113.2', 8080, 'web') and web('isp', '2001:db8:7:30::10', 80, 'web'), 'permet el port 80 de web'
    yield 'des d\'Internet no s\'arriba a l\'administració de web (81)', not web('isp', '2001:db8:7:30::10', 81), 'només el port 80'
    yield 'la VLAN 10 administra web; la VLAN 20, no', web('pc1', '192.168.30.10', 81, 'web') and not web('pc4', '192.168.30.10', 81), 'eth3.10 pot anar al port 81; eth3.20, només al 80'
    yield 'la VLAN 20 no obre res a la VLAN 10; al revés, sí', not web('pc4', '192.168.10.11') and web('pc1', '192.168.20.12', 80, 'pc2'), 'el sentit de la regla: iifname i oifname'
    yield 'des d\'Internet, r1 no ofereix res', not web('isp', '203.0.113.2', 22) and 'policy drop' in dins('r1', 'nft list chain inet filtre entrada')[1], 'cadena entrada amb policy drop'
    yield 'OSPF continua viu', espera(lambda: veins('r1') == 2 and veins('r1', True) == 2, 50), 'permet el protocol 89 pels enllaços eth1 i eth2, no per eth0'
    yield 'ICMPv6 «paquet massa gran» no es bloqueja', 'packet-too-big' in dins('r1', 'nft list ruleset')[1] or re.search(r'l4proto (ipv6-icmp|icmpv6) accept', dins('r1', 'nft list ruleset')[1]) is not None, 'sense ell, algunes webs es queden a mitges'


PRACTIQUES = {1: ('VLAN i troncals', p1), 2: ('Encaminament entre VLAN', p2), 3: ('Rutes estàtiques i flotants', p3), 4: ('OSPF', p4),
              5: ('IPv6 i OSPFv3', p5), 6: ('NAT', p6), 7: ('Filtratge', p7)}


def comprova(quines):
    tot = fet = 0
    for n in quines:
        nom, f = PRACTIQUES[n]
        print(f'\nPràctica {n}. {nom}')
        for text, ok, pista in f():
            tot += 1
            fet += bool(ok)
            print(f'  {"BÉ   " if ok else "FALTA"} {text}' + ('' if ok else f'\n        mira: {pista}'), flush=True)
    print(f'\n{fet} de {tot}')
    return fet == tot


# ---------------------------------------------------------------- avaries
AVARIES = [
    ('El troncal de sw2 ha perdut la VLAN 20.', '@sw2\nbridge vlan del dev eth0 vid 20\n'),
    ('L\'enllaç r2 – r3 té un interval de Hello diferent a cada banda: no es fan veïns.', '@r2 frr\ninterface eth1\nip ospf hello-interval 5\n'),
    ('r1 ha perdut el reenviament IPv4.', '@r1\nsysctl -qw net.ipv4.ip_forward=0\n'),
    ('pc4 té la passarel·la equivocada.', '@pc4\nip route replace default via 192.168.20.2\n'),
    ('A r1 falta la regla de NAT de sortida.', '@r1\nnft flush chain ip nat sortida\n'),
    ('r3 llença l\'ICMPv6 que arriba: no hi ha descobriment de veïns i cau tot l\'IPv6 de web.', '@r3\nnft "add table inet avaria; add chain inet avaria e { type filter hook input priority 0; }; add rule inet avaria e meta l4proto ipv6-icmp drop"\nip -6 neigh flush all\n'),
    ('r1 ja no envia anuncis d\'encaminador a la VLAN 10, i ha dit als PC que no és passarel·la.', '@r1 frr\ninterface eth3.10\nipv6 nd ra-lifetime 0\n'),
]


def avaria(args):
    if '--quina' in args:
        sys.exit(AVARIES[int(ESTAT.read_text())][0] if ESTAT.exists() else 'No hi ha cap avaria feta amb aquesta eina.')
    if ESTAT.exists():
        sys.exit('Ja n\'hi ha una. Arregla-la, mira quina era amb --quina, i torna a muntar per fer-ne una altra.')
    n = int(args[0]) - 1 if args and args[0].isdigit() else random.randrange(len(AVARIES))
    if not 0 <= n < len(AVARIES):
        sys.exit(f'Hi ha {len(AVARIES)} avaries.')
    so = sys.stdout
    with open(os.devnull, 'w') as sys.stdout:
        executa(AVARIES[n][1])
    sys.stdout = so
    ESTAT.write_text(str(n))
    print('Fet. Hi ha una avaria. Troba-la abans de tocar res: comprova, i mira capa per capa.')


def main(a):
    if not a or a[0] not in ('munta', 'desmunta', 'consola', 'frr', 'executa', 'comprova', 'avaria'):
        sys.exit(__doc__)
    if os.geteuid():
        sys.exit('Cal sudo: crear equips i cables és cosa de l\'administrador.')
    if a[0] == 'munta':
        return munta()
    if a[0] == 'desmunta':
        return desmunta()
    if len(muntats()) != len(EQUIPS):
        sys.exit('La xarxa no està muntada: sudo python3 lab/xarxa.py munta')
    if a[0] in ('consola', 'frr'):
        if len(a) != 2 or a[1] not in (EQUIPS if a[0] == 'consola' else ROUTERS):
            sys.exit('Quin equip? ' + ', '.join(EQUIPS if a[0] == 'consola' else ROUTERS))
        n = PRE + a[1]
        if a[0] == 'frr':
            os.execvp('ip', frr(a[1], 'vtysh'))
        r, w = os.pipe()
        os.write(w, f'PS1="{a[1]}# "\n'.encode())
        os.close(w)
        os.dup2(r, 9)
        os.execvp('ip', ['ip', 'netns', 'exec', n, 'bash', '--rcfile', '/dev/fd/9'])
    if a[0] == 'executa':
        return executa(pathlib.Path(a[1]).read_text(encoding='utf-8')) if len(a) == 2 else sys.exit('Quin fitxer?')
    if a[0] == 'avaria':
        return avaria(a[1:])
    quines = [int(x) for x in a[1:] if x.isdigit() and int(x) in PRACTIQUES] or list(PRACTIQUES)
    sys.exit(not comprova(quines))


if __name__ == '__main__':
    main(sys.argv[1:])
