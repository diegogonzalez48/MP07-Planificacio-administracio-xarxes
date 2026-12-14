# RA1 · Estructura de les xarxes

> **RA1.** Reconeix l'estructura de les xarxes de dades identificant-ne els elements i els principis de funcionament.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [1. Caracterització de xarxes](teoria/1-caracteritzacio-xarxes.md).

!!! abstract "A1 · Arquitectures de xarxa i organització d'Internet (14 h, setmanes 1–4)"
    - Captura amb Wireshark d'una petició HTTP i d'un inici de sessió SSH per relacionar-ne les capes.
    - Recerca sobre organismes d'Internet, sistemes autònoms i punts neutres (RIPE NCC, CATNIX, RedIRIS).
    - Presentació grupal per capes (8 minuts per persona).
    - **Lliurable (Pt1):** inventari i diagrama de la xarxa actual del laboratori.

## 1. Per què les xarxes no paren de créixer

- **Més dispositius per persona**: mòbils, portàtils, rellotges i tot l'internet de les coses (sensors, càmeres, electrodomèstics).
- **Més trànsit per dispositiu**: vídeo en alta resolució, videoconferència, jocs en línia i còpies de seguretat al núvol.
- **Serveis al núvol i centres de dades**: les aplicacions ja no són a l'ordinador sinó en servidors remots, i l'entrenament d'IA demana xarxes internes de centenars de Gbit/s.
- **Mobilitat**: Wi-Fi 6/7 i 5G permeten estar sempre connectat.
- **Esgotament d'IPv4**: no queden adreces lliures i cal NAT o IPv6.
- **Teletreball i seus distribuïdes**: VPN i xarxes que uneixen oficines a través d'Internet.

## 2. Topologies

| Topologia | Com es connecta | Equip típic |
| --- | --- | --- |
| Bus | Tots comparteixen el mateix medi; hi ha col·lisions | Coaxial, concentrador (hub) |
| Estrella | Tots a un node central | Commutador, punt d'accés |
| Estrella estesa | Estrelles enllaçades sense camins repetits | Commutadors en cascada |
| Malla | Diversos camins entre nodes | Encaminadors, commutadors amb STP |
| Malla completa | Tots amb tots | Nucli d'operador, centres de dades |

## 3. Models OSI i TCP/IP

| OSI | TCP/IP | PDU | Camps clau de la capçalera | Exemples | Equip |
| --- | --- | --- | --- | --- | --- |
| 7 Aplicació · 6 Presentació · 5 Sessió | Aplicació | Dades | Segons el protocol | HTTP, DNS, DHCP, SSH, TLS | Servidors, tallafoc d'aplicació |
| 4 Transport | Transport | Segment (TCP) / datagrama (UDP) | Ports d'origen i de destí, número de seqüència | TCP, UDP, QUIC | — |
| 3 Xarxa | Internet | Paquet | IP d'origen i de destí, TTL, protocol | IPv4, IPv6, ICMP | Encaminador |
| 2 Enllaç · 1 Físic | Accés a la xarxa | Trama / bits | MAC d'origen i de destí, EtherType, FCS | Ethernet, Wi-Fi | Commutador / cable, concentrador |

A Wireshark, les dues primeres línies del detall d'un paquet (*Frame* i *Ethernet II*) corresponen a la capa d'accés a la xarxa del model TCP/IP. Una trama Ethernet fa entre 64 i 1518 bytes (1522 amb etiqueta 802.1Q).

## 4. Ports i protocols d'aplicació

Els ports els registra la [IANA](https://www.iana.org/assignments/service-names-port-numbers/service-names-port-numbers.xhtml) i cada protocol es defineix en un RFC de l'IETF (per exemple, SMTP a l'[RFC 5321](https://datatracker.ietf.org/doc/html/rfc5321)).

| Protocol | Port | Transport | Nota |
| --- | --- | --- | --- |
| HTTP | 80 | TCP |  |
| HTTPS | 443 | TCP; UDP amb HTTP/3 | HTTP/3 va sobre QUIC, que porta TLS 1.3 integrat |
| DNS | 53 | UDP i TCP | TCP per a respostes grans i transferències de zona |
| DHCP | 67 servidor / 68 client | UDP |  |
| SSH i SFTP | 22 | TCP | SFTP va dins d'SSH |
| TFTP | 69 | UDP | Còpies de configuració i arrencada per xarxa |
| FTP | 20 dades / 21 control | TCP |  |
| SMTP | 25 entre servidors; 587 i 465 per enviar des del client | TCP |  |
| SNMP | 161 consultes / 162 traps | UDP |  |
| Syslog | 514 | UDP |  |
| NTP | 123 | UDP |  |

## 5. Organismes i estàndards

- **Internet**: IETF (RFC), IANA (ports, protocols i blocs d'adreces), ICANN (noms de domini), RIPE NCC (registre d'adreces d'Europa) i red.es (domini .es).
- **IEEE 802**: 802.3 Ethernet (coure fins a 100 m; 1, 2,5, 5 i 10 Gbit/s; també Ethernet per fibra), 802.11 Wi-Fi (Wi-Fi 5 = 802.11ac, Wi-Fi 6/6E = 802.11ax, Wi-Fi 7 = 802.11be), 802.15.4 (base de Zigbee), 802.16 WiMAX (retirat), 802.1Q (VLAN), 802.1X (control d'accés). Bluetooth va néixer com a 802.15.1, però avui el manté el Bluetooth SIG.
- **ITU-T**: fibra i xarxes d'accés (G.652 monomode, G.657 per a interiors, GPON, XGS-PON).

## 6. Medis físics

| Medi | Font de llum | Abast típic | Ús |
| --- | --- | --- | --- |
| Parell trenat (UTP/STP Cat 6A) | — | 100 m | LAN |
| Fibra multimode (50 µm, OM3/OM4) | LED o làser VCSEL | 550 m a 1 Gbit/s | LAN, entre armaris |
| Fibra monomode (9 µm, OS2) | Làser | 10–80 km segons el mòdul; 20 km en una PON | WAN, FTTH |

A l'FTTH arriba un sol fil a cada casa. GPON separa els dos sentits per longitud d'ona (1490 nm de baixada i 1310 nm de pujada) i reparteix el temps de pujada entre els abonats que comparteixen el divisor òptic.

### Al laboratori: reconèixer els medis físics

Abans de la teoria de les capes, cada grup identifica a la mà el material del laboratori i n'omple una fitxa (medi, connector, estàndard, velocitat, abast, longitud d'ona):

| Material | Què cal observar |
| --- | --- |
| Latiguillos de coure Cat 5e / Cat 6 i cable de consola | Categoria impresa a la coberta, connector RJ-45, ordre dels colors, si és blindat |
| Latiguillos i *pigtails* de fibra SC | Color de la coberta: **taronja** multimode OM1/OM2, **aigua** OM3/OM4 (l'OM4 també en violeta), **verd llima** OM5 i **groc** monomode. El diàmetre del nucli (50, 62,5 o 9 µm) sol anar imprès |
| Convertidors LNK-1100 | L'etiqueta: 10/100BASE-TX a **100BASE-FX**, multimode, **1310 nm**, 2 km, connectors SC dúplex (TX i RX) |
| Targeta StarTech PEX1000MMSC2 | **1000BASE-SX** (850 nm), multimode, 550 m, SC dúplex, bus PCI Express x1 |
| Transceptors SFP dels commutadors | Model gravat (SX, LX, T…), connector LC, longitud d'ona |

Demostració del docent (10 minuts): dos PC units amb els dos convertidors LNK-1100 i un latiguillo SC–SC, `ping` entre ells i, després, desconnectar una sola de les dues fibres per veure que l'enllaç cau (cada fibra porta un sentit). Amb un localitzador visual de llum vermella es veu la llum sortint per l'altre extrem del latiguillo, **desconnectat dels equips**.

Pregunta per a la fitxa: es poden connectar la targeta StarTech i un convertidor LNK-1100 amb un latiguillo SC–SC? (No: 1000BASE-SX a 850 nm contra 100BASE-FX a 1310 nm; vegeu [Fibra òptica al laboratori](fibra-optica.md).)

!!! warning "Seguretat"
    No es mira mai l'extrem d'una fibra connectada a un equip encès: la llum de 850 i 1310 nm és invisible. Les normes completes són a [Fibra òptica al laboratori](fibra-optica.md#seguretat).

## 7. Accés al medi

- **CSMA/CD**: Ethernet compartit (bus, concentrador). Es detecten les col·lisions i es retransmet. Amb commutadors i dúplex complet ja no hi ha col·lisions.
- **CSMA/CA**: Wi-Fi. Com que no es poden detectar col·lisions per ràdio, s'evita transmetre si el canal és ocupat i s'espera un temps aleatori addicional curt.

## 8. Lliurament local o remot

Abans d'enviar, l'equip compara la xarxa de destí amb la seva (adreça i màscara). Si és la mateixa, envia directament al destí; si no, envia a la passarel·la per defecte. En tots dos casos necessita la MAC del següent salt: si no la té a la taula ARP, la demana amb una difusió (FF:FF:FF:FF:FF:FF).

```bash
$ ip route
default via 192.168.1.1 dev enp3s0 proto static metric 100
169.254.0.0/16 dev enp3s0 scope link metric 1000
192.168.1.0/24 dev enp3s0 proto kernel scope link src 192.168.1.2 metric 100
$ ip neigh            # taula ARP (abans: arp -a)
```

Si dos equips responen a l'ARP de la mateixa IP (per exemple, dues passarel·les configurades amb 10.0.200.1), cada client fa servir la MAC de la resposta que li arriba, i el trànsit es reparteix de manera imprevisible. És el mateix mecanisme que aprofita l'enverinament d'ARP, contra el qual protegeix la DAI (es configura a C037).

## Autoavaluació

??? question "Quina PDU correspon a cada capa del model TCP/IP?"
    Aplicació: dades; transport: segment (TCP) o datagrama (UDP); internet: paquet; accés a la xarxa: trama (i bits al medi físic).

??? question "A quina capa treballa un commutador i a quina un encaminador?"
    El commutador decideix per adreça MAC (capa 2 OSI, accés a la xarxa en TCP/IP); l'encaminador decideix per adreça IP (capa 3 OSI, internet).

??? question "Per què HTTP/3 fa servir UDP si necessita fiabilitat?"
    Perquè QUIC, que va sobre UDP, implementa ell mateix la fiabilitat, el control de congestió i el xifratge TLS 1.3, i evita el bloqueig de TCP quan es perd un paquet.

??? question "Quin organisme assigna les adreces IP a Europa?"
    El RIPE NCC, que és el registre regional (RIR) d'Europa, l'Orient Mitjà i part d'Àsia Central.

??? question "Què fa un equip abans d'enviar un paquet a una IP d'una altra xarxa?"
    L'envia a la passarel·la per defecte: busca la MAC de la passarel·la a la taula ARP i, si no hi és, la demana amb una difusió ARP.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 1a. Identifica factors que impulsen la contínua expansió i evolució de les xarxes de dades. | 1 |
| 1b. Diferencia els diferents mitjans de transmissió utilitzats en les xarxes. | 6 |
| 1c. Reconeix els diferents tipus de xarxa i les seves topologies. | 2 |
| 1d. Descriu les arquitectures de xarxa i els nivells que les componen. | 3 |
| 1e. Descriu el concepte de protocol de comunicació. | 4 |
| 1f. Descriu el funcionament de les piles de protocols en les diferents arquitectures de xarxa. | 3 |
| 1g. Presenta i descriu elements funcionals, físics i lògics, de les xarxes de dades. | 2, 6, 8 |
| 1h. Diferencia els dispositius d'interconnexió de xarxes atenent el nivell funcional on s'enquadren. | 3 |
| 1i\*. Identifica els organismes d'estandardització i de governança d'Internet i l'organització d'Internet en sistemes autònoms i punts neutres. | 5 |
