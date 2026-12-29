# 7. Configuració de l'accés a Internet des d'una LAN

!!! abstract "Resultat d'aprenentatge"
    **RA7.** Connecta xarxes privades a xarxes públiques identificant i aplicant diferents tecnologies.

    Criteris d'avaluació: 7.1 avantatges i inconvenients de NAT · 7.2 NAT estàtic · 7.3 NAT dinàmic · 7.4 Frame Relay, RDSI i ADSL · 7.5 Wi-Fi i WiMAX · 7.6 UMTS i HSDPA.

    A la pràctica: [Guia del laboratori · RA7](../ra7-xarxes-publiques.md).

## 7.1 Adreçament intern i adreçament extern

### Per què no n'hi ha prou amb adreces públiques

Una **adreça pública** és única a tot Internet i l'assigna un registre (a través del proveïdor). Una **adreça privada** (RFC 1918: 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16) es pot repetir a qualsevol xarxa interna, però **no s'encamina a Internet**: els encaminadors dels operadors descarten els paquets amb aquestes adreces.

IPv4 té unes 4 300 milions d'adreces, i fa anys que se'n van esgotar les reserves lliures: l'IANA va repartir els darrers blocs el 2011 i el RIPE NCC es va quedar sense adreces el 2019. Per això les organitzacions fan servir adreces **privades a l'interior** i unes poques adreces **públiques a l'exterior**, i un dispositiu de frontera **tradueix** les unes a les altres: és la **traducció d'adreces de xarxa** (NAT, RFC 3022). La solució definitiva és **IPv6**, amb prou adreces perquè no calgui traduir.

Molts operadors, a més, fan NAT dins de la seva pròpia xarxa (**CGNAT**, *Carrier-Grade NAT*) i donen als clients adreces del bloc compartit **100.64.0.0/10** (RFC 6598). Aquests clients no tenen una adreça pública pròpia, cosa que impedeix publicar serveis o obrir ports cap a casa.

### Terminologia de NAT

NAT parla de dues bandes (**interior**, *inside*, la xarxa privada; **exterior**, *outside*, Internet) i de dos punts de vista (**local**, l'adreça tal com es veu a la xarxa interna; **global**, tal com es veu a l'exterior):

| Terme | Significat | Exemple |
| --- | --- | --- |
| **Inside local** | Adreça de l'equip intern a la xarxa interna (normalment privada) | 192.168.10.20 |
| **Inside global** | Adreça amb què l'equip intern apareix a Internet | 203.0.113.5 |
| **Outside global** | Adreça real de l'equip extern | 198.51.100.80 |
| **Outside local** | Adreça amb què l'equip extern es veu des de dins (normalment igual a l'*outside global*) | 198.51.100.80 |

### Què contracta una organització

Per connectar la LAN a Internet, una organització contracta un **accés** amb un proveïdor (ISP). Les opcions habituals avui:

| Accés | Característiques |
| --- | --- |
| **Fibra (FTTH, GPON/XGS-PON)** | La més habitual; velocitats de centenars de Mbit/s a diversos Gbit/s, sovint simètriques |
| **Fibra dedicada** | Una fibra només per al client, amb cabal garantit i acord de nivell de servei (SLA); per a empreses i seus principals |
| **Coure (VDSL2, ADSL)** | On no arriba la fibra; en retirada |
| **Mòbil (4G/5G)** | Com a accés principal en llocs sense cable, o com a **línia de reserva** |
| **Ràdio punt a multipunt i satèl·lit** | Zones rurals; els satèl·lits d'òrbita baixa han reduït molt la latència respecte als geoestacionaris |

Aspectes que cal decidir:

- **Adreces públiques**: una adreça **dinàmica** (canvia de tant en tant) serveix per navegar; per publicar serveis convé una **adreça fixa** o un **bloc** d'adreces (per exemple, un /29), i comprovar que l'operador no faci CGNAT.
- **IPv6**: el proveïdor hauria de delegar un prefix (normalment un /48 o un /56) a l'encaminador del client.
- **Redundància**: dos accessos de proveïdors diferents (*multihoming*), amb rutes per defecte flotants o, en organitzacions grans, amb BGP i adreces pròpies.
- **Equip de frontera**: l'encaminador o tallafoc que fa NAT, filtra el trànsit i, sovint, termina les VPN.

## 7.2 Origen NAT i destinació NAT

Segons quina adreça del paquet es modifica:

- **NAT d'origen** (SNAT): es canvia l'**adreça d'origen** dels paquets que surten. És el cas normal: els equips interns surten a Internet amb una adreça pública. Les respostes tornen a l'adreça pública i el dispositiu NAT fa la traducció inversa (canvia la destinació) consultant la seva taula.
- **NAT de destinació** (DNAT): es canvia l'**adreça de destinació** (i sovint el port) dels paquets que entren. Serveix per **publicar serveis** interns: el client d'Internet es connecta a l'adreça pública i el dispositiu NAT ho reenvia al servidor intern. També s'anomena **reenviament de ports** (*port forwarding*).

| | NAT d'origen | NAT de destinació |
| --- | --- | --- |
| Sentit en què comença la connexió | De dins cap a fora | De fora cap a dins |
| Adreça modificada | Origen | Destinació |
| Ús | Sortida a Internet | Publicar servidors |
| A Linux (nftables / iptables) | Cadena *postrouting*: `snat`, `masquerade` | Cadena *prerouting*: `dnat`, `redirect` |
| A Cisco | `ip nat inside source …` | `ip nat inside source static …` (publicació) o `ip nat outside source …` |

El **mascarat** (*masquerade*) és un SNAT que fa servir automàticament l'adreça de la interfície de sortida, útil quan aquesta adreça és dinàmica.

## 7.3 NAT estàtic, dinàmic, de sobrecàrrega (PAT) i invers

| Tipus | Correspondència | Ús |
| --- | --- | --- |
| **Estàtic** | Una adreça interna ↔ una adreça pública, **fixa i bidireccional** | Servidors que han de ser accessibles des de fora |
| **Dinàmic** | Adreces internes ↔ un **grup** d'adreces públiques; cada equip en pren una de lliure mentre la necessita | Quan hi ha prou adreces públiques; avui poc habitual |
| **De sobrecàrrega o PAT** (*Port Address Translation*, NAPT) | Moltes adreces internes ↔ **una** (o poques) adreça pública; es distingeixen pel **port d'origen** | El cas habitual: encaminadors domèstics i d'empresa |
| **Invers** (reenviament de ports) | Una adreça pública i un port ↔ un servidor intern i un port | Publicar un servei concret sense dedicar-li una adreça pública |

Exemple de taula de PAT, amb tres equips que comparteixen l'adreça 203.0.113.2:

| Inside local | Inside global | Outside global |
| --- | --- | --- |
| 192.168.10.20:51000 | 203.0.113.2:51000 | 198.51.100.80:443 |
| 192.168.10.21:51000 | 203.0.113.2:1024 | 198.51.100.80:443 |
| 192.168.10.22:49200 | 203.0.113.2:49200 | 192.0.2.53:53 |

El dispositiu NAT intenta mantenir el port original; si ja està en ús, en tria un altre. Amb una sola adreça pública hi pot haver desenes de milers de connexions simultànies (fins a uns 65 000 ports per protocol).

<figure markdown="span">
  [![Dos PC i un servidor web comparteixen una adreça pública; a sota, la taula de traducció de l'encaminador](../assets/images/nat-pat.svg){ width="800" loading=lazy }](../assets/images/nat-pat.svg)
  <figcaption>PAT cap a fora i reenviament de ports cap a dins, amb la mateixa adreça pública.</figcaption>
</figure>

### Avantatges i inconvenients (criteri 7.1)

| Avantatges | Inconvenients |
| --- | --- |
| Estalvia adreces IPv4 públiques | Trenca la connectivitat d'extrem a extrem: des de fora no es pot iniciar una connexió cap a dins sense configurar-ho |
| Amaga l'estructura i l'adreçament de la xarxa interna | Complica els protocols que porten adreces o ports dins de les dades (FTP actiu, SIP, alguns jocs): necessiten **ALG** (passarel·les de nivell d'aplicació) o tècniques de travessa (STUN, TURN) |
| Permet canviar de proveïdor sense renumerar la xarxa interna | Problemes amb IPsec (cal **NAT-T**, que encapsula ESP dins d'UDP 4500) |
| Flexibilitat: diverses xarxes internes poden fer servir les mateixes adreces privades | Més processament i latència al dispositiu de frontera; la taula de traduccions consumeix memòria |
| — | Dificulta la traçabilitat: des de fora, tots els usuaris semblen el mateix equip; cal registrar les traduccions |

!!! warning "NAT no és un tallafoc"
    NAT amaga les adreces internes i, com a efecte secundari, bloqueja les connexions que comencen des de fora i no tenen entrada a la taula. Però **no és un mecanisme de seguretat**: no inspecciona el trànsit, i qualsevol NAT estàtic o reenviament de ports exposa directament el servidor intern. La protecció l'ha de donar un **tallafoc amb estat**. A IPv6, sense NAT, és el tallafoc qui decideix què entra.

**NAT64** i **DNS64** permeten que equips que només tenen IPv6 accedeixin a serveis que només tenen IPv4, durant la transició.

## 7.4 Configuració de NAT

### Passos (Cisco IOS)

1. Marcar les interfícies: `ip nat inside` a les interfícies de la xarxa interna i `ip nat outside` a la de sortida.
2. Definir la traducció: estàtica, dinàmica (grup + ACL) o PAT.
3. Comprovar-ho.

### NAT estàtic (criteri 7.2)

```text
R1(config)# interface gigabitethernet0/0
R1(config-if)#  ip address 192.168.10.1 255.255.255.0
R1(config-if)#  ip nat inside
R1(config)# interface gigabitethernet0/1
R1(config-if)#  ip address 203.0.113.2 255.255.255.248
R1(config-if)#  ip nat outside
R1(config)# ip nat inside source static 192.168.10.10 203.0.113.3
```

El servidor 192.168.10.10 surt sempre com a 203.0.113.3, i qualsevol connexió d'Internet cap a 203.0.113.3 arriba al servidor. Cal que l'operador encamini l'adreça 203.0.113.3 cap a l'encaminador (en aquest exemple, pertany a la xarxa de la interfície exterior).

### NAT dinàmic (criteri 7.3)

```text
R1(config)# ip nat pool PUBLIQUES 203.0.113.4 203.0.113.6 netmask 255.255.255.248
R1(config)# access-list 1 permit 192.168.20.0 0.0.0.255
R1(config)# ip nat inside source list 1 pool PUBLIQUES
```

- L'**ACL** selecciona quines adreces internes es tradueixen (fa servir el `permit` per seleccionar, no per filtrar trànsit).
- El **grup** (*pool*) defineix les adreces públiques disponibles.
- Si el grup s'esgota, els equips que no tenen traducció no poden sortir fins que una caduca (24 hores per defecte per a les traduccions simples) o s'esborra.

### NAT a Linux

Amb nftables (el sistema de tallafoc actual de Linux):

```text
table ip nat {
    chain postrouting {
        type nat hook postrouting priority srcnat;
        oifname "wan0" ip saddr 192.168.10.0/24 masquerade
    }
    chain prerouting {
        type nat hook prerouting priority dstnat;
        iifname "wan0" tcp dport 8080 dnat to 192.168.10.10:80
    }
}
```

També cal activar el reenviament (`net.ipv4.ip_forward = 1`) i permetre el trànsit a la cadena *forward* del filtre. Les eines d'alt nivell (firewalld, ufw, OpenWrt) generen aquestes regles a partir d'opcions més senzilles, com `--add-masquerade` o les seccions *redirect*.

## 7.5 Diagnòstic d'incidències de NAT

### Ordres

```text
R1# show ip nat translations              ! taula de traduccions
R1# show ip nat translations verbose
R1# show ip nat statistics                ! interfícies inside/outside, traduccions, encerts i errors, ús del grup
R1# clear ip nat translation *            ! esborrar les dinàmiques (per provar canvis)
R1# debug ip nat                          ! cada traducció en temps real (amb compte)
```

### Problemes habituals

| Símptoma | Causa probable | Comprovació |
| --- | --- | --- |
| No es crea cap traducció | Interfícies `inside` i `outside` intercanviades o sense marcar | `show ip nat statistics`, `show running-config` |
| No es tradueix cap equip | L'ACL no coincideix amb les adreces internes (màscara comodí incorrecta, xarxa equivocada) | `show access-lists` (comptadors a 0) |
| Només surt un equip alhora | Falta `overload` quan es fa servir una sola adreça | `show running-config | include nat` |
| Uns equips surten i altres no | Grup esgotat | `show ip nat statistics` (*misses*, adreces del grup en ús) |
| La traducció es crea però no hi ha resposta | Falta la ruta per defecte o la ruta de tornada; l'operador no encamina l'adreça pública | `show ip route`, `traceroute` |
| El servei publicat no és accessible des de fora | Falta el NAT estàtic o el reenviament de port, una ACL o un tallafoc el bloqueja, o el servidor no té la passarel·la correcta | `show ip nat translations`, `show access-lists` |
| Funciona des de fora però no des de dins amb l'adreça pública | El dispositiu no fa *NAT loopback* (*hairpinning*) | Fer servir DNS intern que resolgui l'adreça privada |
| Aplicacions concretes que fallen (VoIP, FTP actiu, VPN) | Protocols que porten adreces a les dades | ALG, NAT-T, configuració de l'aplicació |

Mètode: comprovar primer que hi ha connectivitat **sense NAT** fins a l'encaminador de frontera, després que les interfícies estiguin ben marcades, que l'ACL coincideixi (comptadors), que es creïn traduccions i, finalment, que hi hagi ruta de sortida i de tornada.

## 7.6 Configuració de PAT

### PAT amb l'adreça de la interfície

És la configuració més habitual, sobretot si l'adreça exterior la dona l'operador per DHCP:

```text
R1(config)# access-list 1 permit 192.168.10.0 0.0.0.255
R1(config)# access-list 1 permit 192.168.20.0 0.0.0.255
R1(config)# ip nat inside source list 1 interface gigabitethernet0/1 overload
```

### PAT amb un grup d'adreces

```text
R1(config)# ip nat pool PAT-GRUP 203.0.113.4 203.0.113.5 netmask 255.255.255.248
R1(config)# ip nat inside source list 1 pool PAT-GRUP overload
```

### Reenviament de ports (NAT estàtic amb ports)

```text
R1(config)# ip nat inside source static tcp 192.168.10.10 443 interface gigabitethernet0/1 443
R1(config)# ip nat inside source static tcp 192.168.10.11 22 203.0.113.2 2222
```

La primera publica el servidor web intern al port 443 de l'adreça de la interfície; la segona publica l'SSH d'un altre equip al port 2222 de l'adreça pública.

### Verificació

```text
R1# show ip nat translations
Pro Inside global        Inside local          Outside local         Outside global
tcp 203.0.113.2:443      192.168.10.10:443     ---                   ---
tcp 203.0.113.2:51000    192.168.10.20:51000   198.51.100.80:443     198.51.100.80:443
udp 203.0.113.2:49200    192.168.10.22:49200   192.0.2.53:53         192.0.2.53:53
```

Les entrades estàtiques es veuen sempre; les dinàmiques només mentre hi ha trànsit i fins que caduquen (els temps per defecte depenen del protocol: més curts per a UDP i DNS, més llargs per a TCP establert).

## Complements per als criteris d'avaluació

### Frame Relay, RDSI i ADSL (criteri 7.4)

Són tecnologies d'accés i de WAN que han marcat la història de les connexions d'empresa i domèstiques. Avui estan pràcticament retirades, però expliquen conceptes que continuen vigents.

**RDSI** (Xarxa Digital de Serveis Integrats, ISDN):

- Xarxa telefònica **digital** amb **commutació de circuits**: cada trucada reserva un canal durant tota la connexió.
- Canals **B** de 64 kbit/s per a veu o dades i un canal **D** de senyalització.
- **Accés bàsic** (BRI): 2B + D (16 kbit/s) = 144 kbit/s, en una línia; **accés primari** (PRI): a Europa 30B + D (64 kbit/s) sobre E1, 2,048 Mbit/s; als Estats Units 23B + D sobre T1, 1,544 Mbit/s.
- Es feia servir per a centraletes telefòniques, connexions de dades sota demanda i com a línia de reserva. L'han substituït la veu sobre IP i les connexions de banda ampla.

**Frame Relay**:

- Tecnologia WAN de **commutació de paquets** a la capa 2, successora d'X.25, molt utilitzada als anys noranta i dos mil per unir les seus d'una empresa.
- Els circuits són **virtuals** (PVC, permanents) i s'identifiquen amb un **DLCI** local a cada enllaç.
- L'operador garantia una velocitat compromesa (**CIR**) i permetia ràfegues per sobre si hi havia capacitat; els bits FECN, BECN i DE gestionaven la congestió. El protocol **LMI** informava de l'estat dels circuits.
- Topologies típiques: concentrador i radis, malla parcial.
- L'han substituït les xarxes **MPLS** dels operadors, les connexions Metro Ethernet i, més recentment, les **SD-WAN** sobre Internet.

**ADSL** (*Asymmetric Digital Subscriber Line*, ITU-T G.992):

- Accés de banda ampla sobre el **parell de coure telefònic**, compartit amb la línia de veu gràcies a freqüències diferents: veu per sota de 4 kHz i dades per sobre (en ADSL, aproximadament de 25 kHz a 1,1 MHz; fins a 2,2 MHz a ADSL2+). Un **filtre** (*splitter*) separa veu i dades a casa del client.
- **Asimètric**: molta més velocitat de baixada que de pujada, perquè els usuaris descarreguen més que no pugen.
- Velocitats màximes: ADSL fins a uns 8 Mbit/s de baixada i 1 de pujada; ADSL2 uns 12; **ADSL2+** fins a 24 Mbit/s de baixada.
- La velocitat real **baixa amb la distància** a la central, per l'atenuació del coure a les freqüències altes: a pocs quilòmetres ja no arriba al màxim.
- A la central, un **DSLAM** concentra les línies dels abonats.
- Successors: **VDSL2** (més velocitat en distàncies curtes, sovint des d'armaris de carrer) i sobretot la fibra fins a la llar (**FTTH**) amb **GPON** (2,5 Gbit/s de baixada i 1,25 de pujada compartits) o **XGS-PON** (10 Gbit/s simètrics). En una xarxa PON, una sola fibra arriba a diversos abonats per divisors òptics passius, i els dos sentits fan servir longituds d'ona diferents.

### Wi-Fi i WiMAX (criteri 7.5)

| | Wi-Fi | WiMAX |
| --- | --- | --- |
| Estàndard | IEEE 802.11 | IEEE 802.16 (802.16d fix, 802.16e mòbil) |
| Tipus de xarxa | WLAN (local) | WMAN (metropolitana, d'accés) |
| Abast típic | Desenes de metres | Quilòmetres (més amb visió directa) |
| Espectre | Bandes lliures (2,4, 5, 6 GHz) | Principalment bandes amb llicència (2,3, 2,5, 3,5 GHz) i alguna lliure (5,8 GHz) |
| Accés al medi | Per competició (CSMA/CA) | Planificat per l'estació base, amb qualitat de servei |
| Qui el desplega | L'usuari o l'organització | Un operador |
| Ús | Accés local dels dispositius | Accés a Internet sense fils on no arribava el cable (com a alternativa a l'ADSL) i *backhaul* |

**Analogies**: totes dues són estàndards de l'IEEE, transmeten per ràdio, fan servir modulacions OFDM (WiMAX mòbil, i Wi-Fi des de 802.11ax, també OFDMA) i porten trànsit IP.

**Diferències**: abast, qui gestiona la xarxa, el tipus d'espectre i el control de l'accés al medi. WiMAX no va arribar a quallar com a xarxa mòbil, perquè l'ecosistema dels operadors va triar **LTE (4G)**; avui el seu paper el fan el 4G/5G (també com a accés fix sense fils) i els enllaços ràdio punt a multipunt.

### UMTS i HSDPA (criteri 7.6)

**UMTS** (*Universal Mobile Telecommunications System*) és la tecnologia de telefonia mòbil de **tercera generació (3G)** de la família 3GPP, successora de GSM/GPRS/EDGE (2G i 2,5G):

- Interfície ràdio **W-CDMA**, amb canals de 5 MHz.
- Velocitats de dades inicials de fins a **384 kbit/s** en mobilitat (2 Mbit/s teòrics).
- Arquitectura: el terminal (**UE**), les estacions base (**Node B**), els controladors de ràdio (**RNC**) i la xarxa troncal (amb una part de commutació de circuits per a la veu i una de paquets per a les dades).

**HSDPA** (*High-Speed Downlink Packet Access*), conegut comercialment com a **3,5G**, millora la baixada d'UMTS:

- Modulació adaptativa (fins a 16-QAM), retransmissions ràpides (HARQ) i planificació a l'estació base.
- Fins a **14,4 Mbit/s** de baixada teòrics.
- El complementa **HSUPA** (pujada) i, junts, formen **HSPA**; l'evolució **HSPA+** arriba a desenes de Mbit/s.

Evolució posterior:

| Generació | Tecnologia | Novetats |
| --- | --- | --- |
| 2G | GSM, GPRS, EDGE | Veu digital, SMS, dades de baixa velocitat |
| 3G | UMTS | Dades mòbils, videotrucada |
| 3,5G | HSPA, HSPA+ | Banda ampla mòbil |
| 4G | **LTE**, LTE-Advanced | Xarxa totalment IP (veu amb VoLTE), centenars de Mbit/s |
| 5G | **5G NR** | Gbit/s, latència molt baixa, connexió massiva de dispositius (IoT), *network slicing* |

A Europa moltes xarxes 3G s'han apagat o s'estan apagant per reaprofitar-ne l'espectre per a 4G i 5G.

## Aprofundiment

### La taula de traduccions, de debò

Dos equips interns, `.20` i `.21`, obren alhora una connexió cap a `203.0.113.80`, **tots dos amb el port d'origen 51000**. L'encaminador (Linux amb nftables) té l'adreça pública `203.0.113.2`. Sortida real de `conntrack -L`, resumida:

```text
src=192.168.10.20 dst=203.0.113.80 sport=51000 dport=80  |  src=203.0.113.80 dst=203.0.113.2 sport=80 dport=51000
src=192.168.10.21 dst=203.0.113.80 sport=51000 dport=80  |  src=203.0.113.80 dst=203.0.113.2 sport=80 dport=42327
```

Cada línia té dues meitats: el que surt i **la resposta que s'espera**. El primer equip conserva el port; per al segon, el 51000 ja estava ocupat i l'encaminador li ha posat el **42327**. El servidor ho veu així:

```text
connexió de 203.0.113.2, port 51000
connexió de 203.0.113.2, port 42327
```

Per al servidor són el mateix equip. Per saber qui era, cal el registre de l'encaminador **amb l'hora i el port**: només amb l'adreça pública no n'hi ha prou.

El mateix cas amb la terminologia de Cisco:

| *Inside local* | *Inside global* | *Outside* (local i global) |
| --- | --- | --- |
| 192.168.10.20:51000 | 203.0.113.2:51000 | 203.0.113.80:80 |
| 192.168.10.21:51000 | 203.0.113.2:42327 | 203.0.113.80:80 |

### Un port reenviat, vist per dins

Des de fora es demana `203.0.113.2:8080` i respon el servidor intern `192.168.10.20:80`:

```text
src=203.0.113.80 dst=203.0.113.2 sport=39098 dport=8080  |  src=192.168.10.20 dst=203.0.113.80 sport=80 dport=39098
```

Es canvia la **destinació**, no l'origen: el servidor intern veu l'adreça real del client (`203.0.113.80`), i això permet registrar-la i filtrar-la. L'ordre intern també importa: el canvi de destinació es fa **abans** d'encaminar i filtrar, i per això la regla del tallafoc de Linux ha de permetre l'adreça **interna** i el port 80, no el 8080.

### Per què falla el «loopback» de NAT

Un PC intern (`.30`) demana `203.0.113.2:8080`:

1. L'encaminador canvia la destinació per `192.168.10.20:80` i l'envia a la LAN.
2. El servidor veu que el client és `.30`, de la **seva mateixa xarxa**, i li respon directament.
3. El PC rep una resposta de `192.168.10.20`, quan esperava `203.0.113.2`, i la descarta.

Per arreglar-ho cal traduir **també l'origen** en aquest cas, i fer passar la resposta per l'encaminador. La solució neta és que el **DNS intern** doni l'adreça privada.

### Quants usuaris caben darrere d'una adreça?

Una adreça té uns 64 000 ports útils per protocol i, cap a **cada** destinació, cada connexió en necessita un. Amb 300 connexions simultànies per equip, 200 equips en fan 60 000. Com que un port es pot reutilitzar cap a destinacions diferents, el límit real sol ser la **memòria de la taula** i els temps d'expiració, no els ports.

Senyals d'esgotament: pàgines que carreguen a mitges i falles intermitents que desapareixen de nit. Es mira `show ip nat statistics` i el nombre d'entrades. Un sol equip amb milers de connexions sol ser programari maliciós o P2P.

### L'MTU i les línies d'accés

Molts accessos de fibra i xDSL fan servir **PPPoE**, que afegeix 8 bytes: l'MTU baixa a **1492** i la MSS, a **1452**. Si l'encaminador no ho ajusta i algú bloqueja els avisos ICMP, passa una avaria molt característica: el ping funciona, les pàgines petites també, i **les grans es queden penjades**.

```text
R1(config)# interface dialer1
R1(config-if)#  ip mtu 1492
R1(config-if)#  ip tcp adjust-mss 1452
```

Prova: `ping -M do -s 1464 equip` a Linux o `ping -f -l 1464 equip` a Windows (1464 + 28 = 1492) ha de funcionar, i amb 1465 ha de fallar.

### Triar l'accés d'una seu

| Necessitat | Què mirar | Tecnologia habitual avui |
| --- | --- | --- |
| Oficina petita | Preu, IP fixa si cal | Fibra (GPON o XGS-PON) |
| Seu amb serveis publicats | **Pujada**, SLA, IP fixa, resposta davant d'avaries | Fibra dedicada o fibra simètrica amb SLA |
| Zona rural | Cobertura i latència | 4G/5G fix, satèl·lit d'òrbita baixa |
| Línia de reserva | Que **no comparteixi** traçat ni operador | 4G/5G |
| Unir seus | Xifratge i encaminament | VPN per Internet o SD-WAN |

Els noms antics que demana el currículum continuen explicant conceptes vius: RDSI és commutació de **circuits**, Frame Relay és commutació de **paquets amb circuits virtuals** (com després MPLS), i ADSL mostra què és una línia **asimètrica** i dependent de la distància.

## Exercicis resolts

??? example "1. Configuració completa"
    LAN 192.168.10.0/24 a G0/0; WAN 203.0.113.2/29 a G0/1, passarel·la .1. Tots han de navegar per PAT; el servidor .10 ha de publicar HTTPS a la mateixa adreça i el servidor .25, tenir la 203.0.113.5 en exclusiva.

    ```text
    interface g0/0
     ip address 192.168.10.1 255.255.255.0
     ip nat inside
    interface g0/1
     ip address 203.0.113.2 255.255.255.248
     ip nat outside
    ip route 0.0.0.0 0.0.0.0 203.0.113.1
    access-list 1 permit 192.168.10.0 0.0.0.255
    ip nat inside source list 1 interface g0/1 overload
    ip nat inside source static tcp 192.168.10.10 443 203.0.113.2 443
    ip nat inside source static 192.168.10.25 203.0.113.5
    ```

    El .25 surt sempre amb la .5, perquè la traducció estàtica té preferència. Amb un NAT estàtic complet, **tots** els ports del .25 queden exposats: cal una ACL.

??? example "2. Llegir una traducció"
    `tcp 203.0.113.2:1025  192.168.10.33:51844  198.51.100.7:443  198.51.100.7:443`. Qui és el client i què fa?

    Les columnes de l'IOS són *inside global, inside local, outside local* i *outside global*. El PC **192.168.10.33** té una connexió HTTPS amb 198.51.100.7, que el veu com a 203.0.113.2 i port 1025.

??? example "3. Doble NAT"
    La WAN de l'encaminador té l'adreça 100.72.15.8 i els ports reenviats no funcionen. Per què?

    100.64.0.0/10 és l'espai compartit dels operadors: hi ha **CGNAT**. L'adreça pública és de l'operador i la comparteixen diversos clients. Opcions: demanar una IP pública, publicar el servei per IPv6 o fer servir un túnel sortint cap a un servidor amb adreça pública.

## Per repassar

??? question "1. Quina diferència hi ha entre inside local i inside global?"
    Inside local és l'adreça de l'equip intern a la xarxa interna (privada); inside global és l'adreça pública amb què es veu aquest equip a Internet.

??? question "2. Quin tipus de NAT faries servir per publicar un servidor web intern si només tens una adreça pública?"
    Un NAT estàtic amb ports (reenviament de ports): el port 443 de l'adreça pública cap al 443 del servidor intern.

??? question "3. Has configurat ip nat inside source list 1 interface g0/1, però només navega un equip alhora. Què falta?"
    La paraula overload, que activa PAT i permet que molts equips comparteixin l'adreça de la interfície.

??? question "4. Per què NAT no substitueix un tallafoc?"
    Perquè no inspecciona ni filtra el trànsit per polítiques; només tradueix. Qualsevol NAT estàtic o reenviament de port deixa el servidor exposat, i no protegeix de res el trànsit que surt.

??? question "5. Per què la velocitat d'una línia ADSL depenia de la distància a la central?"
    Perquè el coure atenua molt les freqüències altes amb la distància, i ADSL fa servir freqüències de fins a 1,1 MHz (2,2 MHz a ADSL2+): com més lluny, menys freqüències útils i menys velocitat.

??? question "6. Quina diferència principal hi ha entre RDSI i Frame Relay pel que fa a la commutació?"
    RDSI fa commutació de circuits (reserva un canal durant tota la connexió); Frame Relay fa commutació de paquets sobre circuits virtuals.

??? question "7. En què s'assemblen i en què es diferencien Wi-Fi i WiMAX?"
    Totes dues són estàndards de l'IEEE per a xarxes de ràdio que porten IP i fan servir OFDM. Wi-Fi és una xarxa local en bandes lliures gestionada per l'usuari; WiMAX era una xarxa d'accés metropolitana, sovint en bandes amb llicència i gestionada per un operador, amb accés planificat per l'estació base.

??? question "8. Què és HSDPA i quina velocitat teòrica oferia?"
    L'evolució d'UMTS (3,5G) que millora la baixada amb modulació adaptativa i retransmissions ràpides; fins a 14,4 Mbit/s teòrics.
