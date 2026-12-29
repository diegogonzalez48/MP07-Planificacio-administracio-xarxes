"""Genera els dibuixos de MP07.

    python3 eines/dibuixos/genera.py    ->  docs/assets/images/*.svg

Els SVG es desen al repositori: el web no carrega cap script ni cap CDN.
Per canviar un dibuix, edita aquest fitxer i torna'l a executar; no retoquis
els SVG a mà. Les adreces són les de les pàgines de teoria (blocs 2, 4, 5, 6 i 7)
i, al mapa, les de docs/laboratori.md.
"""
import pathlib
from estil import *

def zona(d, x, y, w, h, nom, color, fons, ratlla=""):
    d.caixa(x, y, w, h, fons, color, 12, 1.6, ratlla)
    d.text(x + 14, y + 23, nom, 15, color, "start", 700)

def mapa():
    d = Dibuix("mapa-aula", 690, "De l'aula al CPD",
        "El commutador sw2profe dona la VLAN 201 a l'aula, 192.168.150.0/24 amb passarel·la .254, i les VLAN 700 i 701, "
        "aïllades. Els troncals van de commutador en commutador fins als servidors SuperMicro del CPD. A Proxmox, vmbr0 "
        "rep les VLAN i vmbr1 és una xarxa interna sense targeta real ni Internet. La gestió IPMI és una xarxa a part.")
    zona(d, 28, 64, 330, 220, "VLAN 201 · Aula", BLAU, BLAU_C)
    d.text(42, 108, "192.168.150.0/24", 14, TINTA, "start", mono=True)
    zona(d, 548, 64, 224, 220, "VLAN 700 i 701", VERMELL, VERMELL_C, "7 5")
    d.caixa(28, 392, 744, 236, GRIS_C, SUAU, 12)
    d.text(42, 416, "CPD", 16, SUAU, "start", 700)
    d.linia([(122, 160), (453, 160)], BLAU, 3)
    d.linia([(453, 176), (640, 176)], VERMELL, 2.5, "7 5")
    d.encaminador(95, 160, BLAU)
    d.text(95, 207, "Passarel·la", 14); d.text(95, 226, "192.168.150.254", 13, mono=True)
    for x in (205, 260, 315):
        d.linia([(x, 160), (x, 212)], BLAU, 2); d.pc(x, 228, BLAU)
    d.text(260, 270, "Equips de l'aula", 14)
    d.servidor(660, 176, VERMELL)
    d.text(660, 222, "Projectes aïllats", 14); d.text(660, 242, "Sense sortida a l'aula", 13, SUAU)
    d.linia([(453, 238), (453, 340), (453, 478)], LILA, 6)
    d.commutador(453, 168); d.commutador(453, 340)
    d.text(453, 210, "sw2profe", 15, pes=700); d.text(453, 229, "Catalyst 3500 XL", 13, SUAU)
    d.etiqueta(453, 268, "Fa0/23–24", LILA, LILA_C, 14)
    d.text(504, 336, "Troncals 802.1Q", 15, LILA, "start", 700)
    d.text(504, 356, "de commutador en commutador", 14, SUAU, "start")
    zona(d, 238, 430, 518, 182, "Servidors SuperMicro · Proxmox VE", TEAL, FONS)
    d.caixa(254, 478, 486, 54, TEAL_C, TEAL, 8)
    d.text(268, 511, "vmbr0", 15, TEAL, "start", 700, True)
    d.text(334, 500, "Connectat al troncal: rep les VLAN.", 14, anc="start")
    d.text(334, 520, "Màquines virtuals que surten a la xarxa.", 14, SUAU, "start")
    d.caixa(254, 544, 486, 54, VERMELL_C, VERMELL, 8, ratlla="7 5")
    d.text(268, 577, "vmbr1", 15, VERMELL, "start", 700, True)
    d.text(334, 566, "Aïllat: sense targeta real ni Internet.", 14, anc="start")
    d.text(334, 586, "Les màquines només es veuen entre elles.", 14, SUAU, "start")
    zona(d, 44, 430, 164, 182, "Gestió · IPMI", VERMELL, VERMELL_C, "7 5")
    for i, t in enumerate(("Xarxa a part.", "Engega i atura", "els servidors", "encara que no", "arrenquin.")):
        d.text(58, 482 + i * 22, t, 14, anc="start")
    d.linia([(208, 521), (238, 521)], VERMELL, 2.5, "7 5")
    d.linia([(40, 660), (84, 660)], VERMELL, 2.5, "7 5")
    d.text(96, 665, "Línia o vora discontínua: xarxa aïllada.", 14, anc="start")
    return d

def vlan():
    d = Dibuix("vlan-troncals", 570, "Dues VLAN, dos commutadors i un sol cable",
        "Els commutadors S1 i S2 s'uneixen amb un troncal 802.1Q que porta trames etiquetades de les VLAN 10 i 20. "
        "Els ports d'accés envien trames sense etiqueta. L'encaminador R1 té una subinterfície per VLAN.")
    d.linia([(230, 120), (230, 250)], LILA, 6); d.linia([(230, 250), (570, 250)], LILA, 6)
    d.encaminador(230, 110); d.text(188, 116, "R1", 16, anc="end", pes=700)
    for i, (n, ip, c, f) in enumerate((("G0/0.10", "192.168.10.1", BLAU, BLAU_C), ("G0/0.20", "192.168.20.1", TARONJA, TARONJA_C))):
        d.caixa(290, 74 + i * 38, 262, 31, f, c, 7)
        d.text(302, 95 + i * 38, n, 14, c, "start", 700, True); d.text(540, 95 + i * 38, ip, 14, TINTA, "end", mono=True)
    d.text(568, 95, "passarel·la VLAN 10", 14, SUAU, "start"); d.text(568, 133, "passarel·la VLAN 20", 14, SUAU, "start")
    d.etiqueta(230, 183, "Troncal", LILA, LILA_C)
    d.etiqueta(400, 214, "Troncal 802.1Q", LILA, LILA_C)
    for x, n, c, f in ((318, "10", BLAU, BLAU_C), (410, "20", TARONJA, TARONJA_C)):
        d.caixa(x, 266, 30, 25, c, c, 4); d.text(x + 15, 284, n, 14, "#ffffff", pes=700)
        d.caixa(x + 30, 266, 50, 25, f, c, 4); d.text(x + 55, 283, "trama", 13)
    d.text(400, 311, "amb etiqueta de VLAN", 13, SUAU)
    for x, sw, eq in ((150, 230, 0), (310, 230, 1), (490, 570, 2), (650, 570, 3)):
        c = (BLAU, TARONJA)[eq % 2]
        d.linia([(sw + (-22 if eq % 2 == 0 else 22), 262), (x, 392)], c, 3)
        (d.pc if eq % 2 == 0 else d.servidor)(x, 412, c)
        d.text(x, 456, ("PC A", "Servidor A", "PC B", "Servidor B")[eq], 15, pes=600)
        d.text(x, 476, ("VLAN 10 · USUARIS", "VLAN 20 · SERVIDORS")[eq % 2], 13, c, pes=700)
    d.commutador(230, 250); d.commutador(570, 250)
    d.text(178, 256, "S1", 16, anc="end", pes=700); d.text(622, 256, "S2", 16, anc="start", pes=700)
    for x in (230, 570): d.etiqueta(x, 352, "sense etiqueta", SUAU, FONS, 13, pes=400)
    d.caixa(28, 496, 744, 56, GRIS_C, VORA, 8)
    d.text(44, 519, "PC A → PC B (mateixa VLAN): passa pel troncal i no necessita R1.", 14, anc="start")
    d.text(44, 541, "PC A → Servidor A (VLAN diferents): ha de pujar a R1, encara que siguin al mateix S1.", 14, anc="start")
    return d

def dhcp():
    d = Dibuix("dhcp-relay", 650, "DHCP quan el servidor és en una altra xarxa",
        "El client de la VLAN 10 envia DISCOVER i REQUEST per difusió. R1 els reenvia en unidifusió al servidor 192.168.20.11 "
        "amb giaddr 192.168.10.1. OFFER i ACK tornen al client a través de R1.")
    xs = (120, 400, 680)
    for x in xs: d.linia([(x, 190), (x, 556)], VORA, 2, "4 5")
    d.pc(120, 92, BLAU); d.encaminador(400, 90); d.servidor(680, 92, TARONJA)
    for x, a, b in zip(xs, ("Client", "R1 · agent relay", "Servidor DHCP"), ("VLAN 10, encara sense IP", "192.168.10.1", "192.168.20.11")):
        d.text(x, 144, a, 15, pes=700); d.text(x, 164, b, 13, SUAU, mono=b[0] == "1")
    passos = (("DISCOVER", "Hi ha algú que doni adreces?", 0), ("OFFER", "Et puc donar la 192.168.10.x", 1),
              ("REQUEST", "Accepto l'oferta", 0), ("ACK", "Feta: ja és teva", 1))
    for i, (m, frase, torna) in enumerate(passos):
        y = 226 + i * 88; c = TARONJA if torna else BLAU; f = TARONJA_C if torna else BLAU_C
        d.numero(36, y, i + 1, c)
        trams = [((680, 412), "unidifusió"), ((388, 132), "cap al client")] if torna else [((132, 388), "difusió"), ((412, 668), "unidifusió + giaddr")]
        for ((a, b), nota) in trams:
            d.linia([(a, y), (b, y)], c, 2.5, "9 5" if nota == "difusió" else "", True)
            m_x = 260 if max(a, b) < 400 else 540
            d.etiqueta(m_x, y - 2, m, c, f, 14)
            d.text(m_x, y + 27, nota, 13, SUAU)
        d.text(260, y - 22, "«" + frase + "»", 13, c, pes=600)
    d.caixa(28, 566, 744, 66, GRIS_C, VORA, 8)
    d.text(44, 590, "giaddr = 192.168.10.1: diu al servidor de quin rang ha de donar l'adreça.", 14, anc="start")
    d.text(44, 613, "A la interfície de R1 que dona als clients:", 14, anc="start")
    d.text(322, 613, "ip helper-address 192.168.20.11", 14, TEAL, "start", 700, True)
    return d

def ospf():
    d = Dibuix("ospf-costos", 560, "OSPF tria el camí més barat, no el més curt",
        "Tres encaminadors en triangle. R1-R2 i R2-R3 tenen cost 10; R1-R3, cost 100. De R1 a la LAN de R3 el camí per R2 "
        "costa 30. Si cau l'enllaç R2-R3, OSPF passa a l'enllaç directe, amb cost 110.")
    for k, (x0, nom) in enumerate(((28, "Tot funciona"), (408, "Cau l'enllaç R2–R3"))):
        d.caixa(x0, 62, 364, 400, FONS, VORA, 12)
        d.text(x0 + 182, 90, nom, 17, (TEAL, VERMELL)[k], pes=700)
        r1, r2, r3 = (x0 + 62, 270), (x0 + 182, 150), (x0 + 302, 270)
        lan = (x0 + 302, 372)
        if k == 0:
            d.linia([r1, r3], SUAU, 3, "3 6")
            d.linia([r1, r2, r3, lan], TEAL, 8)
        else:
            d.linia([r1, r2], SUAU, 3, "3 6"); d.linia([r2, r3], VERMELL, 3, "3 6")
            d.linia([r1, r3, lan], TEAL, 8)
        for (x, y), n in ((r1, "R1"), (r2, "R2"), (r3, "R3")):
            d.encaminador(x, y)
        d.text(r1[0], 318, "R1", 16, pes=700); d.text(r2[0] + 38, 145, "R2", 16, anc="start", pes=700)
        d.text(r3[0] - 38, 306, "R3", 16, anc="end", pes=700)
        d.etiqueta(x0 + 122, 210, "10", TEAL if k == 0 else SUAU, FONS, 15)
        if k == 0: d.etiqueta(x0 + 242, 210, "10", TEAL, FONS, 15)
        else:
            d._(f'<circle cx="{x0+242}" cy="210" r="15" fill="{VERMELL}"/><path d="M{x0+236} 204l12 12m0-12l-12 12" stroke="#fff" stroke-width="3" stroke-linecap="round"/>')
        d.etiqueta(x0 + 182, 270, "100", SUAU if k == 0 else TEAL, FONS, 15)
        d.etiqueta(x0 + 302, 334, "10", TEAL, FONS, 15)
        d.caixa(x0 + 214, 366, 140, 32, BLAU_C, BLAU, 7); d.text(x0 + 284, 387, "192.168.30.0/24", 13, mono=True)
        d.text(x0 + 20, 426, ("Per R2:", "Directe:")[k], 15, anc="start")
        d.text(x0 + 84, 426, ("10 + 10 + 10 = 30", "100 + 10 = 110")[k], 16, TEAL, "start", 700)
        d.text(x0 + 20, 448, ("Directe: 100 + 10 = 110. Més car.", "Més car, però és l'únic que queda.")[k], 14, SUAU, "start")
    d.text(28, 492, "El cost surt de la velocitat: l'enllaç directe és lent i per això val 100.", 15, anc="start")
    d.linia([(30, 526), (76, 526)], TEAL, 8); d.text(88, 531, "camí triat", 14, anc="start")
    d.linia([(180, 526), (226, 526)], SUAU, 3, "3 6"); d.text(238, 531, "disponible, no es fa servir", 14, anc="start")
    d.linia([(440, 526), (486, 526)], VERMELL, 3, "3 6"); d.text(498, 531, "tallat", 14, anc="start")
    return d

def nat():
    d = Dibuix("nat-pat", 590, "NAT: molts equips, una sola adreça pública",
        "Dos equips amb el mateix port d'origen 51000 surten amb l'adreça pública 203.0.113.2 i ports diferents, 51000 i 1024. "
        "El port 443 de l'adreça pública es reenvia al servidor intern 192.168.10.10.")
    zona(d, 28, 62, 262, 268, "Dins (inside)", BLAU, BLAU_C)
    zona(d, 510, 62, 262, 268, "Fora (outside)", TARONJA, TARONJA_C)
    d.linia([(262, 130), (330, 130), (374, 182)], BLAU, 3)
    d.linia([(262, 206), (372, 206)], BLAU, 3, "10 4")
    d.linia([(262, 282), (330, 282), (374, 228)], LILA, 3, "3 5")
    d.linia([(428, 206), (560, 206)], TARONJA, 3)
    for y, ip, n, c in ((130, "192.168.10.20", "PC A", BLAU), (206, "192.168.10.21", "PC B", BLAU), (282, "192.168.10.10", "Servidor web", LILA)):
        (d.pc if c == BLAU else d.servidor)(66, y, c)
        d.text(100, y - 4, n, 14, anc="start", pes=700); d.text(100, y + 15, ip, 14, anc="start", mono=True)
        d._(f'<rect x="258" y="{y-4}" width="8" height="8" fill="{c}"/>')
    d.encaminador(400, 206); d.text(400, 256, "R1", 16, pes=700)
    d.text(400, 100, "Adreça pública", 14, SUAU); d.etiqueta(400, 126, "203.0.113.2", TARONJA, FONS, 15, True)
    d.nuvol(604, 206); d.text(602, 212, "Internet", 13, pes=600)
    d.linia([(646, 206), (694, 206)], TARONJA, 3); d.servidor(720, 206, TARONJA)
    d.text(764, 256, "198.51.100.80", 13, anc="end", mono=True)
    d.text(28, 362, "La taula de R1, que fa la traducció", 16, TEAL, "start", 700)
    cols = (40, 268, 484, 640)
    for x, s in zip(cols, ("Adreça i port de dins", "Adreça i port de fora", "Qui comença", "Tipus")):
        d.text(x, 390, s, 14, SUAU, "start", 600)
    files = (("192.168.10.20:51000", "203.0.113.2:51000", "PC A", "PAT", BLAU, BLAU_C),
             ("192.168.10.21:51000", "203.0.113.2:1024", "PC B", "PAT", BLAU, BLAU_C),
             ("192.168.10.10:443", "203.0.113.2:443", "Algú de fora", "Reenviament", LILA, LILA_C))
    for i, (a, b, q, t, c, f) in enumerate(files):
        y = 402 + i * 42; d.caixa(28, y, 744, 36, f, c, 7)
        for x, s, m in ((cols[0], a, True), (cols[1], b, True), (cols[2], q, False), (cols[3], t, False)):
            d.text(x, y + 23, s, 14, TINTA, "start", 600 if x == cols[1] else 400, m)
    d.text(28, 552, "PC A i PC B fan servir el mateix port 51000. R1 en canvia un perquè, quan torni la resposta,", 14, anc="start")
    d.text(28, 572, "sàpiga de qui és. Sense la tercera fila, ningú de fora podria arribar al servidor web.", 14, anc="start")
    return d

def avaries():
    d = Dibuix("arbre-avaries", 800, "No hi ha xarxa: per on començo?",
        "Cinc comprovacions en ordre: enllaç, adreça IP, passarel·la, adreça d'Internet i noms. La primera que falla indica "
        "on és l'avaria i quina ordre cal mirar.")
    d.text(28, 66, "Comença per dalt i para't al primer «no». Allà és l'avaria.", 15, SUAU, "start")
    passos = (
        ("Hi ha enllaç?", "LED encès, ip link", "Cable, port o targeta", "show interfaces status", "Port apagat o err-disabled?"),
        ("Tinc una IP correcta?", "ip a  ·  ipconfig", "DHCP o VLAN del port", "show vlan brief", "169.254.x.x = cap DHCP ha respost"),
        ("Arribo a la passarel·la?", "ping 192.168.10.1", "VLAN, troncal o màscara", "show interfaces trunk", "Hi ha ARP? Mira-ho amb ip neigh"),
        ("Arribo a Internet per IP?", "ping 1.1.1.1", "Ruta per defecte, NAT o ACL", "show ip route", "I també show ip nat translations"),
        ("Es resolen els noms?", "nslookup example.com", "Servidor DNS", "resolvectl status", "Prova un altre: nslookup nom 1.1.1.1"),
    )
    for i, (q, prova, causa, ordre, pista) in enumerate(passos):
        y = 86 + i * 122
        d.caixa(28, y, 326, 78, TEAL_C, TEAL, 12, 2); d.numero(56, y + 39, i + 1)
        d.text(82, y + 33, q, 16, anc="start", pes=700); d.text(82, y + 57, prova, 14, SUAU, "start", mono=True)
        d.linia([(354, y + 39), (436, y + 39)], VERMELL, 2.5, fletxa=True); d.etiqueta(390, y + 39, "No", VERMELL, FONS, 14)
        d.caixa(438, y - 4, 334, 88, VERMELL_C, VERMELL, 12)
        d.text(454, y + 20, causa, 15, VERMELL, "start", 700); d.text(454, y + 43, ordre, 14, TINTA, "start", 600, True)
        d.text(454, y + 67, pista, 14, SUAU, "start")
        d.linia([(191, y + 78), (191, y + 120)], TEAL, 2.5, fletxa=True); d.etiqueta(191, y + 97, "Sí", TEAL, FONS, 14)
    y = 86 + 5 * 122
    d.caixa(28, y, 326, 62, GRIS_C, SUAU, 12, 2)
    d.text(191, y + 26, "La xarxa funciona", 16, pes=700); d.text(191, y + 48, "Mira el servei o el seu tallafoc", 14, SUAU)
    d.text(454, y + 20, "Compte: un equip pot no respondre", 14, SUAU, "start")
    d.text(454, y + 40, "al ping perquè un tallafoc el bloqueja.", 14, SUAU, "start")
    return d

def laboratori_linux():
    d = Dibuix("laboratori-linux", 640, "Tota la xarxa, dins d'un sol PC",
        "isp es connecta a r1. r1, r2 i r3 formen un triangle. r1 baixa per un troncal a sw1, que s'uneix amb sw2 per un altre troncal. "
        "pc1 i pc3 són a la VLAN 10; pc2 i pc4, a la VLAN 20. El servidor web és darrere de r3.")
    d.linia([(210, 96), (210, 190)], TARONJA, 3); d.linia([(210, 190), (590, 190)], TEAL, 3); d.linia([(210, 190), (590, 340)], TEAL, 3)
    d.linia([(590, 190), (590, 340)], TEAL, 3); d.linia([(210, 190), (210, 370)], LILA, 6); d.linia([(210, 370), (430, 370)], LILA, 6)
    d.linia([(590, 340), (720, 340), (720, 490)], TINTA, 3)
    d.nuvol(210, 92); d.text(208, 98, "isp", 14, pes=700); d.text(262, 97, "«Internet»", 14, SUAU, "start")
    d.text(224, 145, "203.0.113.0/24", 13, TARONJA, "start", 600, True)
    d.etiqueta(400, 190, "172.16.12.0/30", TEAL, FONS, 13, True); d.etiqueta(400, 265, "172.16.13.0/30", TEAL, FONS, 13, True); d.etiqueta(590, 262, "172.16.23.0/30", TEAL, FONS, 13, True)
    for x, y, n, a, dx in ((210, 190, "r1", "end", -38), (590, 190, "r2", "start", 38), (590, 340, "r3", "end", -36)):
        d.encaminador(x, y); d.text(x + dx, y + 6, n, 17, anc=a, pes=700)
    d.etiqueta(210, 288, "troncal 10 i 20", LILA, LILA_C, 13); d.etiqueta(320, 370, "troncal", LILA, LILA_C, 13)
    for sw, a, b in ((210, 90, 240), (430, 390, 540)):
        d.linia([(sw - 20, 384), (a, 470)], BLAU, 3); d.linia([(sw + 20, 384), (b, 470)], TARONJA, 3)
    d.commutador(210, 370); d.commutador(430, 370); d.text(164, 376, "sw1", 16, anc="end", pes=700); d.text(476, 376, "sw2", 16, anc="start", pes=700)
    for x, n, v, ip, c in ((90, "pc1", 10, "192.168.10.11", BLAU), (240, "pc2", 20, "192.168.20.12", TARONJA), (390, "pc3", 10, "192.168.10.13", BLAU), (540, "pc4", 20, "192.168.20.14", TARONJA)):
        d.pc(x, 490, c); d.text(x, 532, n, 15, pes=700); d.text(x, 551, f"VLAN {v}", 14, c, pes=700); d.text(x, 570, ip, 13, SUAU, mono=True)
    d.servidor(720, 494, TINTA); d.text(720, 540, "web", 15, pes=700); d.text(720, 559, "ports 80 i 81", 13, SUAU); d.text(716, 577, "192.168.30.10", 13, SUAU, mono=True)
    d.caixa(28, 590, 744, 36, GRIS_C, VORA, 8)
    d.text(44, 613, "Entre la VLAN 10 i la 20 sempre es passa per r1. Fins a web hi ha dos camins: directe o per r2.", 14, anc="start")
    return d

out = pathlib.Path(__file__).resolve().parents[2] / "docs/assets/images"; out.mkdir(parents=True, exist_ok=True)
for f in (mapa, vlan, dhcp, ospf, nat, avaries, laboratori_linux):
    d = f(); (out / f"{d.nom}.svg").write_text(d.svg(), encoding="utf-8")
