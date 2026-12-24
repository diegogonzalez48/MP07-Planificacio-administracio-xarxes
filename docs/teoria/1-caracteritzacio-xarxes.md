# 1. Caracterització de xarxes

!!! abstract "Resultat d'aprenentatge"
    **RA1.** Reconeix l'estructura de les xarxes de dades identificant-ne els elements i els principis de funcionament.

    Criteris d'avaluació: 1.1 factors d'expansió i evolució de les xarxes · 1.2 mitjans de transmissió · 1.3 tipus de xarxa i topologies · 1.4 arquitectures i nivells · 1.5 concepte de protocol · 1.6 piles de protocols · 1.7 elements funcionals, físics i lògics · 1.8 dispositius d'interconnexió segons el nivell.

    A la pràctica: [Guia del laboratori · RA1](../ra1-arquitectures.md).

## 1.1 Terminologia: xarxes LAN, MAN i WAN, topologies, arquitectures, protocols

### Què és una xarxa de dades

Una **xarxa de dades** és un conjunt de dispositius connectats entre si per mitjans de transmissió que segueixen unes regles comunes (protocols) per intercanviar informació i compartir recursos. Qualsevol xarxa, per petita que sigui, té quatre tipus d'elements:

| Element | Funció | Exemples |
| --- | --- | --- |
| **Dispositius finals** (*hosts*) | Originen o reben les dades. Tenen una adreça que els identifica | Ordinadors, servidors, telèfons IP, impressores, càmeres, sensors IoT |
| **Dispositius intermedis** | Connecten els finals entre si, decideixen el camí de les dades, les filtren o les regeneren | Commutadors, encaminadors, punts d'accés, tallafocs, mòdems |
| **Mitjans de transmissió** | Transporten el senyal | Coure (parell trenat, coaxial), fibra òptica, ràdio |
| **Serveis i protocols** | Defineixen com es comuniquen | Ethernet, IP, TCP, DNS, HTTP |

Es parla de **dispositiu client** quan demana un servei i de **servidor** quan l'ofereix; un mateix equip pot fer tots dos papers. En les xarxes **entre iguals** (*peer-to-peer*) cada equip fa de client i de servidor alhora, sense un equip central.

### Tipus de xarxa segons l'abast

| Tipus | Abast típic | Qui la gestiona | Tecnologies habituals |
| --- | --- | --- | --- |
| **PAN** (*Personal Area Network*) | Pocs metres, al voltant d'una persona | L'usuari | Bluetooth, USB, NFC |
| **LAN** (*Local Area Network*) | Un edifici o un campus | La mateixa organització | Ethernet (IEEE 802.3), Wi-Fi (IEEE 802.11) |
| **WLAN** | Com una LAN, sense fils | La mateixa organització | Wi-Fi |
| **MAN** (*Metropolitan Area Network*) | Una ciutat o una àrea metropolitana | Un operador o una administració | Fibra en anell, Metro Ethernet |
| **WAN** (*Wide Area Network*) | Regions, països, continents | Operadors de telecomunicacions | Enllaços dedicats, MPLS, fibra, satèl·lit, xarxes mòbils |
| **SAN** (*Storage Area Network*) | Un centre de dades | L'organització | Fibre Channel, iSCSI |

**Internet** és una xarxa de xarxes: milers de xarxes independents (els **sistemes autònoms**) interconnectades. Una **intranet** és una xarxa privada que fa servir les tecnologies d'Internet per a ús intern; una **extranet** obre una part de la intranet a socis externs, com proveïdors o clients.

### Topologies

La **topologia física** descriu com estan connectats els cables i els equips. La **topologia lògica** descriu com circulen les dades. No sempre coincideixen: una xarxa Ethernet antiga amb concentrador era físicament una estrella però lògicament un bus, perquè tots els equips compartien el mateix medi.

| Topologia | Descripció | Avantatges | Inconvenients |
| --- | --- | --- | --- |
| **Bus** | Tots els equips connectats a un únic cable | Barata, poc cable | Una avaria al cable atura tota la xarxa; col·lisions |
| **Anell** | Cada equip connectat a dos veïns formant un cercle | Accés ordenat | Una avaria talla l'anell (excepte amb anell doble) |
| **Estrella** | Tots connectats a un dispositiu central | Fàcil d'ampliar i de diagnosticar | El dispositiu central és un punt únic de fallada |
| **Estrella estesa o arbre** | Diverses estrelles connectades jeràrquicament | És la de les LAN actuals; escalable | Depèn dels nivells superiors |
| **Malla completa** | Cada equip connectat amb tots els altres | Màxima redundància | Cost: amb *n* nodes calen n·(n−1)/2 enllaços |
| **Malla parcial** | Alguns nodes amb diversos camins | Equilibri entre cost i redundància | Més complexa de dissenyar |
| **Híbrida** | Combinació de les anteriors | S'adapta a cada cas | Diagnòstic més complex |

En xarxes WAN també es distingeixen els enllaços **punt a punt** (dos extrems), **concentrador i radis** (*hub and spoke*: les seus connectades a una central) i **malla**.

### Arquitectures i protocols

Una **arquitectura de xarxa** és el conjunt de capes, protocols i interfícies que defineixen com es comuniquen els equips (vegeu [1.3](#13-arquitectura-de-xarxes)). Un **protocol** és el conjunt de regles que han de seguir dos equips per comunicar-se. Tot protocol defineix:

- **Sintaxi**: el format dels missatges (camps, mida, ordre).
- **Semàntica**: el significat de cada camp i què s'ha de fer en rebre'l.
- **Temporització**: quan es pot enviar, a quina velocitat, quant s'espera una resposta.

En la pràctica, un protocol també concreta la **codificació** del senyal, l'**encapsulat** de les dades, el **control de flux** (que l'emissor no saturi el receptor), la **detecció d'errors** i les **opcions de lliurament**:

| Lliurament | Destinataris | Exemple |
| --- | --- | --- |
| **Unidifusió** (*unicast*) | Un sol equip | Un navegador que demana una pàgina |
| **Multidifusió** (*multicast*) | Un grup d'equips subscrits | Actualitzacions d'OSPF a 224.0.0.5, IPTV |
| **Difusió** (*broadcast*) | Tots els equips de la xarxa local | Una petició ARP, un DHCPDISCOVER |
| ***Anycast*** (IPv6 i DNS) | L'equip més proper d'un grup | Servidors arrel del DNS |

### Organismes d'estandardització i de govern d'Internet

Els protocols són útils perquè són **estàndards**: equips de fabricants diferents s'entenen perquè segueixen el mateix document.

| Organisme | Què fa |
| --- | --- |
| **IEEE** (*Institute of Electrical and Electronics Engineers*) | Estàndards de xarxes locals: família 802 (802.3 Ethernet, 802.11 Wi-Fi, 802.1Q VLAN, 802.1X) |
| **IETF** (*Internet Engineering Task Force*) | Protocols d'Internet, publicats com a **RFC** (*Request for Comments*): IP, TCP, DNS, HTTP, OSPF |
| **ISO** (*International Organization for Standardization*) | El model de referència OSI (ISO/IEC 7498-1) i normes de cablatge (ISO/IEC 11801) |
| **ITU-T** | Telecomunicacions: ADSL, fibra (GPON), telefonia |
| **TIA** | Cablatge estructurat (ANSI/TIA-568) als Estats Units |
| **IANA / ICANN** | Coordinen els recursos únics d'Internet: blocs d'adreces, números de port, zona arrel del DNS |
| **RIR** (registres regionals) | Reparteixen adreces IP i números de sistema autònom per regions. A Europa, Orient Mitjà i part d'Àsia Central: **RIPE NCC** |
| **W3C** i **WHATWG** | Estàndards web: el W3C, CSS i accessibilitat; el WHATWG manté l'estàndard viu d'HTML |

### Per què les xarxes no paren de créixer (criteri 1.1)

Les xarxes evolucionen perquè canvia el que se n'espera:

- **Convergència**: veu, vídeo i dades fan servir la mateixa xarxa IP en lloc de xarxes separades.
- **Mobilitat i BYOD** (*Bring Your Own Device*): els usuaris es connecten des de qualsevol lloc i amb dispositius propis.
- **Computació al núvol** i **teletreball**: les aplicacions ja no són a l'oficina, i la xarxa es converteix en el camí cap a elles.
- **Internet de les coses (IoT)**: milers de sensors i actuadors connectats, que necessiten adreces (IPv6) i seguretat.
- **Vídeo i col·laboració en temps real**: exigeixen amplada de banda i poca latència.
- **Intel·ligència artificial i grans volums de dades**: tràfic intens entre servidors dels centres de dades.

Per respondre-hi, una xarxa moderna ha de tenir quatre característiques:

1. **Tolerància a errors**: camins redundants perquè una avaria no aturi el servei.
2. **Escalabilitat**: poder créixer sense redissenyar-la.
3. **Qualitat de servei (QoS)**: prioritzar el trànsit sensible (veu, vídeo) quan hi ha congestió.
4. **Seguretat**: protegir la confidencialitat, la integritat i la disponibilitat de la informació.

## 1.2 Sistemes de numeració decimal, hexadecimal i binari. Conversió entre sistemes

Les adreces i els camps dels protocols es representen en tres sistemes de numeració. Tots tres són **posicionals**: cada xifra val el seu valor multiplicat per la base elevada a la posició (començant per 0 a la dreta).

| Sistema | Base | Xifres | On el trobem |
| --- | --- | --- | --- |
| Decimal | 10 | 0–9 | Adreces IPv4 (192.168.1.10), ports, VLAN |
| Binari | 2 | 0, 1 | Màscares, càlculs de subxarxes, bits de les capçaleres |
| Hexadecimal | 16 | 0–9, A–F | Adreces MAC, adreces IPv6, EtherType, captures de paquets |

### Binari a decimal

Se sumen els pesos de les posicions on hi ha un 1. Per a un octet (8 bits), els pesos són:

| Posició | 7 | 6 | 5 | 4 | 3 | 2 | 1 | 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Pes | 128 | 64 | 32 | 16 | 8 | 4 | 2 | 1 |

Exemple: 10101100₂ = 128 + 32 + 8 + 4 = **172**.

### Decimal a binari

Dos mètodes equivalents:

- **Restes del pes més gran**: es pregunta, de 128 a 1, si el pes «hi cap». 172 − 128 = 44 (1), 64 no (0), 44 − 32 = 12 (1), 16 no (0), 12 − 8 = 4 (1), 4 − 4 = 0 (1), 2 no (0), 1 no (0) → **10101100**.
- **Divisions successives per 2**: es divideix el nombre per 2 i es guarden els residus; el resultat es llegeix de baix a dalt.

### Hexadecimal

Cada xifra hexadecimal equival exactament a **4 bits** (un *nibble*), i això fa molt fàcil passar de binari a hexadecimal i a l'inrevés:

| Hex | Bin | Dec | Hex | Bin | Dec |
| --- | --- | --- | --- | --- | --- |
| 0 | 0000 | 0 | 8 | 1000 | 8 |
| 1 | 0001 | 1 | 9 | 1001 | 9 |
| 2 | 0010 | 2 | A | 1010 | 10 |
| 3 | 0011 | 3 | B | 1011 | 11 |
| 4 | 0100 | 4 | C | 1100 | 12 |
| 5 | 0101 | 5 | D | 1101 | 13 |
| 6 | 0110 | 6 | E | 1110 | 14 |
| 7 | 0111 | 7 | F | 1111 | 15 |

Exemples:

- 172 = 1010 1100₂ = **0xAC**.
- 0xC0A8 = 1100 0000 1010 1000₂ = 192 · 256 + 168 = **49 320** (és el començament de 192.168…).
- Decimal a hexadecimal: 255 = 15 · 16 + 15 = **0xFF**.

Els prefixos `0x` (o el sufix `h`) i `0b` indiquen la base quan hi pot haver confusió.

### Valors que convé saber de memòria

| Bits a 1 (per l'esquerra) | Binari | Decimal |
| --- | --- | --- |
| 0 | 00000000 | 0 |
| 1 | 10000000 | 128 |
| 2 | 11000000 | 192 |
| 3 | 11100000 | 224 |
| 4 | 11110000 | 240 |
| 5 | 11111000 | 248 |
| 6 | 11111100 | 252 |
| 7 | 11111110 | 254 |
| 8 | 11111111 | 255 |

Són els únics valors possibles d'un octet de màscara. També s'han de tenir presents les potències de 2: 2¹⁰ = 1024, 2¹⁶ = 65 536, 2²⁴ = 16 777 216, 2³² ≈ 4 300 milions (el nombre total d'adreces IPv4).

!!! tip "Unitats"
    En xarxes, la velocitat es mesura en **bits per segon** (kbit/s, Mbit/s, Gbit/s, amb prefixos decimals: 1 Gbit/s = 10⁹ bit/s). La mida dels fitxers sol anar en **bytes** (1 byte = 8 bits). Els prefixos binaris (KiB, MiB, GiB = 2¹⁰, 2²⁰, 2³⁰ bytes) s'usen per a memòria i emmagatzematge.

## 1.3 Arquitectura de xarxes

### Per què es divideix en capes

Comunicar dos equips implica resoldre molts problemes alhora: transmetre senyals, detectar errors, trobar un camí, recompondre les dades en ordre, presentar-les a l'aplicació. Una **arquitectura en capes** reparteix aquests problemes:

- Cada **capa** (o nivell) fa una funció concreta i ofereix **serveis** a la capa superior a través d'una **interfície**.
- Cada capa es comunica amb la **capa homòloga** de l'altre equip mitjançant un **protocol**. Aquesta comunicació és virtual: les dades realment baixen per totes les capes de l'emissor, viatgen pel medi físic i pugen per les del receptor.
- El conjunt de protocols que fa servir un equip, un per capa, s'anomena **pila de protocols** (*protocol stack*).

Avantatges:

- **Modularitat**: es pot canviar una capa sense tocar les altres (per exemple, passar de cable a Wi-Fi sense canviar el navegador).
- **Interoperabilitat**: fabricants diferents poden implementar capes diferents.
- **Aprenentatge i diagnòstic**: es pot localitzar un problema per capes («l'enllaç està aixecat, però no hi ha ruta»).

### Models de referència i models de protocols

- Un **model de referència** descriu les funcions de cada capa però no imposa protocols concrets. Serveix per entendre i per comparar. L'exemple és el **model OSI**.
- Un **model de protocols** descriu una pila concreta que funciona. L'exemple és **TCP/IP**, la pila d'Internet.

Al llarg de la història hi ha hagut altres arquitectures propietàries (SNA d'IBM, DECnet, AppleTalk, IPX/SPX de Novell). Totes han estat substituïdes per TCP/IP.

## 1.4 Encapsulat de la informació

### Del missatge al senyal

Quan una aplicació envia dades, cada capa hi afegeix la seva informació de control (una **capçalera**, i a vegades un **tràiler** al final). Aquest procés és l'**encapsulat**. El receptor fa el procés invers, el **desencapsulat**: cada capa llegeix la seva capçalera, la treu i passa la resta a la capa superior.

El bloc de dades de cada capa s'anomena **PDU** (*Protocol Data Unit*):

| Capa (TCP/IP) | PDU | Què s'hi afegeix |
| --- | --- | --- |
| Aplicació | **Dades** | Les dades de l'aplicació (per exemple, una petició HTTP) |
| Transport | **Segment** (TCP) o **datagrama** (UDP) | Ports d'origen i de destinació, números de seqüència |
| Internet | **Paquet** | Adreces IP d'origen i de destinació, TTL |
| Accés a la xarxa | **Trama** | Adreces MAC d'origen i de destinació, tipus; tràiler amb el codi de detecció d'errors (FCS) |
| Física | **Bits** | Codificació en senyals elèctrics, òptics o de ràdio |

```text
Aplicació         [ Dades HTTP                                   ]
Transport                [ TCP | Dades HTTP                       ]
Internet            [ IP | TCP | Dades HTTP                       ]
Enllaç     [ Eth | IP | TCP | Dades HTTP | FCS ]
Física     10110010 01101110 ...
```

### Les adreces de cada capa

| Adreça | Capa | Abast | Canvia en cada salt? |
| --- | --- | --- | --- |
| **Port** (16 bits) | Transport | Identifica l'aplicació dins de l'equip | No (excepte amb NAT/PAT) |
| **Adreça IP** (32 bits IPv4, 128 bits IPv6) | Xarxa | Identifica l'equip a qualsevol xarxa; té una part de xarxa i una d'equip | No (excepte amb NAT) |
| **Adreça MAC** (48 bits) | Enllaç | Identifica la interfície dins de la xarxa local | **Sí**: cada encaminador posa noves MAC d'origen i de destinació |

Exemple: un PC envia un paquet a un servidor d'una altra xarxa. Com que el servidor no és a la seva xarxa, el PC envia la trama a la **MAC de la passarel·la per defecte** (l'encaminador), però amb la **IP de destinació del servidor**. L'encaminador desencapsula fins a la capa 3, consulta la taula d'encaminament, decrementa el TTL i torna a encapsular el paquet en una trama nova per a la xarxa següent.

### Mida màxima: MTU i fragmentació

Cada tecnologia d'enllaç té una **MTU** (*Maximum Transmission Unit*), la mida màxima del paquet que pot transportar dins d'una trama. A Ethernet és de **1500 bytes**. Si un paquet IPv4 és més gran que la MTU d'un enllaç, l'encaminador el pot **fragmentar** (si no té activat el bit *Don't Fragment*); a IPv6 els encaminadors no fragmenten i és l'origen qui ha d'ajustar la mida (descobriment de la MTU del camí). Els túnels i les VPN afegeixen capçaleres i redueixen la MTU útil, cosa que és una causa habitual d'incidències.

## 1.5 El model OSI

El model **OSI** (*Open Systems Interconnection*), publicat per l'ISO el 1984, divideix la comunicació en set capes. Avui no hi ha cap xarxa que faci servir els protocols OSI, però el model és el vocabulari comú del sector: quan es diu «un commutador de capa 3» o «un tallafoc de capa 7», es parla de capes OSI.

| Núm. | Capa | Funció | PDU | Exemples |
| --- | --- | --- | --- | --- |
| 7 | **Aplicació** | Serveis de xarxa per a les aplicacions de l'usuari | Dades | HTTP, DNS, SMTP, SSH, DHCP |
| 6 | **Presentació** | Format comú de les dades: codificació, compressió, xifratge | Dades | TLS (en part), JPEG, ASCII, UTF-8 |
| 5 | **Sessió** | Establir, mantenir i acabar diàlegs entre aplicacions | Dades | RPC, NetBIOS, control de sessions |
| 4 | **Transport** | Comunicació d'extrem a extrem entre processos: segmentació, fiabilitat, control de flux, ports | Segment | TCP, UDP |
| 3 | **Xarxa** | Adreçament lògic i encaminament entre xarxes | Paquet | IPv4, IPv6, ICMP, OSPF |
| 2 | **Enllaç de dades** | Accés al medi, adreçament físic, entramat i detecció d'errors dins d'una xarxa local | Trama | Ethernet, Wi-Fi, PPP |
| 1 | **Física** | Transmissió de bits: senyals, connectors, cables, velocitats | Bits | Parell trenat, fibra, ràdio, RJ-45 |

Idees clau:

- Les capes 1 a 3 són les capes «de la xarxa» (on treballen commutadors i encaminadors); les capes 4 a 7 són les capes «dels extrems» (només les fan servir els equips finals).
- La **capa de transport** és la primera d'extrem a extrem: els dispositius intermedis no la necessiten per reenviar (llevat de tallafocs, NAT o equilibradors de càrrega, que hi miren).
- Per diagnosticar es recorre el model **de baix a dalt** (cable i enllaç, adreça IP, ruta, port, aplicació) o **de dalt a baix**, o bé es comença pel mig (un `ping` comprova les capes 1 a 3 de cop).

## 1.6 El model TCP/IP

El model **TCP/IP** neix dels protocols d'ARPANET i és el que fa servir Internet. L'RFC 1122 el descriu en **quatre capes** (molts llibres en fan servir cinc, separant la física i l'enllaç):

| Capa TCP/IP | Capes OSI equivalents | Protocols principals |
| --- | --- | --- |
| **Aplicació** | 5, 6 i 7 | HTTP/HTTPS, DNS, DHCP, SMTP, IMAP, SSH, FTP, SNMP, NTP |
| **Transport** | 4 | TCP, UDP (i QUIC, que va sobre UDP) |
| **Internet** | 3 | IPv4, IPv6, ICMP, ICMPv6, protocols d'encaminament |
| **Accés a la xarxa** (o enllaç) | 1 i 2 | Ethernet, Wi-Fi, PPP; ARP (a cavall entre 2 i 3) |

### Capa de transport: TCP i UDP

| | TCP | UDP |
| --- | --- | --- |
| Connexió | Orientat a connexió: encaixada de tres vies (SYN, SYN-ACK, ACK) | Sense connexió |
| Fiabilitat | Confirmacions (ACK), retransmissions, ordenació per números de seqüència | Cap: si es perd, es perd |
| Control de flux i de congestió | Sí (finestra lliscant) | No |
| Capçalera | 20 bytes mínim | 8 bytes |
| Ús | Web, correu, transferència de fitxers, SSH | DNS, DHCP, VoIP, vídeo en directe, SNMP, QUIC |

Els **ports** (0–65535) identifiquen el procés: **ben coneguts** (0–1023, serveis: 22 SSH, 53 DNS, 80 HTTP, 443 HTTPS), **registrats** (1024–49151) i **dinàmics o efímers** (49152–65535, els que tria el client). Una connexió queda identificada per cinc valors: IP i port d'origen, IP i port de destinació i protocol.

### Capa d'Internet: IP, ICMP i ARP

- **IP** ofereix un servei «del millor esforç» (*best effort*): sense connexió i sense garanties. Cada paquet porta l'adreça de destinació i els encaminadors el reenvien de manera independent.
- El camp **TTL** (IPv4) o **Hop Limit** (IPv6) es decrementa a cada salt; si arriba a 0, el paquet es descarta i s'avisa l'origen amb un missatge ICMP. Evita que un paquet doni voltes per sempre si hi ha un bucle, i és el que fa servir `traceroute`.
- **ICMP** transporta missatges de control i d'error: *echo request/reply* (`ping`), destinació inabastable, temps excedit.
- **ARP** tradueix una adreça IPv4 de la xarxa local a la seva adreça MAC (a IPv6 ho fa el **descobriment de veïns**, amb ICMPv6).

### Una comunicació completa

Quan un navegador obre `https://www.example.com`:

1. Si no la té a la memòria cau, el sistema pregunta al **DNS** (UDP 53) l'adreça IP del nom.
2. Si el servidor és en una altra xarxa, l'equip necessita la MAC de la **passarel·la**: la busca a la taula ARP o fa una petició **ARP**.
3. S'obre una connexió **TCP** al port 443 (encaixada de tres vies).
4. Es negocia el xifratge **TLS**.
5. S'envia la petició **HTTP** i el servidor respon.
6. En acabar, es tanca la connexió TCP (FIN/ACK).

## 1.7 Les tecnologies Ethernet

### Origen i evolució

Ethernet va néixer a Xerox PARC als anys setanta; el 1980 Digital, Intel i Xerox van publicar l'estàndard **DIX** (Ethernet II) i el 1983 l'IEEE el va estandarditzar com a **IEEE 802.3**. Ha sobreviscut a totes les alternatives (Token Ring, FDDI) perquè és barata, senzilla i ha sabut créixer en velocitat mantenint el mateix format de trama.

| Estàndard | Any | Nom | Velocitat | Medi |
| --- | --- | --- | --- | --- |
| 802.3 | 1983 | 10BASE5 | 10 Mbit/s | Coaxial gruixut (bus) |
| 802.3a | 1985 | 10BASE2 | 10 Mbit/s | Coaxial prim (bus) |
| 802.3i | 1990 | 10BASE-T | 10 Mbit/s | Parell trenat, Cat 3 |
| 802.3u | 1995 | 100BASE-TX | 100 Mbit/s | Parell trenat, Cat 5 |
| 802.3z | 1998 | 1000BASE-SX/LX | 1 Gbit/s | Fibra |
| 802.3ab | 1999 | 1000BASE-T | 1 Gbit/s | Parell trenat, Cat 5e |
| 802.3ae | 2002 | 10GBASE-SR/LR | 10 Gbit/s | Fibra |
| 802.3an | 2006 | 10GBASE-T | 10 Gbit/s | Parell trenat, Cat 6A |
| 802.3ba | 2010 | 40G/100G | 40 i 100 Gbit/s | Fibra, coure de curta distància |
| 802.3bz | 2016 | 2.5GBASE-T, 5GBASE-T | 2,5 i 5 Gbit/s | Parell trenat, Cat 5e/6 (útil per a punts d'accés Wi-Fi) |
| 802.3bs | 2017 | 200G/400G | 200 i 400 Gbit/s | Fibra |
| 802.3df | 2024 | 800G | 800 Gbit/s | Fibra |

El nom de cada variant segueix el patró **velocitat + BASE + medi**: *BASE* vol dir transmissió en banda base; *T* és parell trenat; *SX/SR* fibra multimode de curt abast; *LX/LR* fibra (monomode) de llarg abast.

### Accés al medi: CSMA/CD i full dúplex

A l'Ethernet original tots els equips compartien el medi. Per decidir qui transmetia es feia servir **CSMA/CD** (*Carrier Sense Multiple Access with Collision Detection*): escoltar abans de transmetre, i si dos equips transmetien alhora (col·lisió), aturar-se, enviar un senyal d'embús i esperar un temps aleatori abans de tornar-ho a provar.

Avui, amb commutadors, cada port és un enllaç dedicat entre dos equips en **full dúplex** (transmetre i rebre alhora): no hi ha col·lisions i CSMA/CD no s'utilitza. Només té sentit en **semidúplex** (*half duplex*), que avui és senyal d'un problema de negociació.

L'**autonegociació** fa que els dos extrems acordin la velocitat i el dúplex més alts que tenen en comú. Si un extrem es configura a mà i l'altre no, pot aparèixer un **desajust de dúplex**: l'enllaç funciona però amb errors i lentitud.

### La trama Ethernet II

| Camp | Mida | Contingut |
| --- | --- | --- |
| Preàmbul + SFD | 8 bytes | Patró de sincronització (no es compta en la mida de la trama) |
| MAC de destinació | 6 bytes | Destinatari |
| MAC d'origen | 6 bytes | Emissor |
| EtherType | 2 bytes | Protocol que porta a dins: 0x0800 IPv4, 0x86DD IPv6, 0x0806 ARP, 0x8100 etiqueta 802.1Q |
| Dades | 46–1500 bytes | El paquet (s'omple fins a 46 si és més petit) |
| FCS | 4 bytes | Codi CRC per detectar errors |

Mida de trama: entre **64 i 1518 bytes** (1522 amb etiqueta de VLAN). Una trama més curta és un *runt*, i una de més llarga, un *giant* (llevat de les *jumbo frames*, de fins a uns 9000 bytes, que s'han d'activar a tots els equips del camí). Si el camp de 2 bytes té un valor de 1536 (0x0600) o més, és un EtherType; si és de 1500 o menys, és una trama IEEE 802.3 amb camp de longitud (avui poc freqüent).

### Adreces MAC

Una adreça **MAC** té **48 bits**, escrits en hexadecimal: `00-1A-2B-3C-4D-5E` (Windows), `00:1a:2b:3c:4d:5e` (Linux) o `001a.2b3c.4d5e` (Cisco).

- Els 24 primers bits són l'**OUI** (*Organizationally Unique Identifier*), que l'IEEE assigna a cada fabricant; els 24 restants els assigna el fabricant.
- El bit menys significatiu del primer byte indica si és **individual** (0) o de **grup** (1, multidifusió).
- El segon bit menys significatiu del primer byte indica si és **universal** (0, assignada pel fabricant) o **administrada localment** (1). Els sistemes operatius actuals fan servir adreces locals aleatòries a la Wi-Fi per protegir la privadesa.
- **Difusió**: `FF:FF:FF:FF:FF:FF`. **Multidifusió IPv4**: comencen per `01:00:5E`; **IPv6**: per `33:33`.

### Alimentació per Ethernet (PoE)

**PoE** permet alimentar punts d'accés, telèfons IP i càmeres pel mateix cable de dades.

| Estàndard | Nom | Potència a l'equip que alimenta (PSE) |
| --- | --- | --- |
| 802.3af | PoE | 15,4 W |
| 802.3at | PoE+ | 30 W |
| 802.3bt tipus 3 | PoE++ | 60 W |
| 802.3bt tipus 4 | PoE++ | 90 W |

Cal tenir en compte el **pressupost de potència** total del commutador: no tots els ports poden donar la potència màxima alhora.

## 1.8 El model OSI i Ethernet

Ethernet ocupa les **dues capes inferiors** del model OSI. L'IEEE divideix la capa d'enllaç en dues subcapes:

| Capa OSI | Subcapa | Funció | Estàndard |
| --- | --- | --- | --- |
| 2. Enllaç | **LLC** (*Logical Link Control*) | Comunica amb la capa de xarxa i identifica el protocol que es transporta | IEEE 802.2 (a Ethernet II ho fa l'EtherType) |
| 2. Enllaç | **MAC** (*Media Access Control*) | Entramat, adreçament MAC, control d'accés al medi, detecció d'errors (FCS) | IEEE 802.3 |
| 1. Física | Subcapes PCS, PMA, PMD | Codificació (per exemple 8b/10b, 64b/66b, PAM), adaptació al medi, connector | IEEE 802.3 (una clàusula per variant) |

Conseqüències pràctiques:

- La subcapa LLC és comuna a totes les LAN de l'IEEE (Ethernet, Wi-Fi): la capa de xarxa no ha de saber quin medi hi ha a sota.
- La subcapa MAC i la física sí que són específiques: per això una trama Wi-Fi (802.11) té un format diferent d'una trama Ethernet, i el punt d'accés l'ha de convertir.
- Un **commutador** treballa a la capa 2 (mira les MAC); un **concentrador** o un **repetidor**, només a la capa 1 (repeteix bits).

## 1.9 Tipus de cablatge Ethernet

### Parell trenat

El **parell trenat** està format per quatre parells de fils de coure trenats entre si. El trenat fa que les interferències afectin igual els dos fils d'un parell i es cancel·lin. Es classifica per **categories** (TIA-568) o **classes** (ISO/IEC 11801):

| Categoria | Freqüència | Ús Ethernet típic | Distància |
| --- | --- | --- | --- |
| Cat 5e | 100 MHz | 1000BASE-T, 2.5GBASE-T | 100 m |
| Cat 6 | 250 MHz | 1 Gbit/s; 5GBASE-T; 10GBASE-T fins a uns 55 m | 100 m (1 Gbit/s) |
| Cat 6A | 500 MHz | 10GBASE-T | 100 m |
| Cat 7 / 7A (només ISO, classe F/FA) | 600 / 1000 MHz | 10 Gbit/s, amb connectors no RJ-45 en molts casos | 100 m |
| Cat 8 | 2000 MHz | 25GBASE-T i 40GBASE-T en centres de dades | 30 m |

La distància de **100 m** és la del **canal** complet: 90 m de cablatge permanent i fins a 10 m de latiguillos als dos extrems.

Segons el blindatge, ISO/IEC 11801 fa servir la notació *blindatge global / blindatge de cada parell*:

| Nom | Significat |
| --- | --- |
| U/UTP | Sense cap blindatge (el més habitual a les oficines) |
| F/UTP (FTP) | Làmina d'alumini al voltant dels quatre parells |
| U/FTP | Cada parell amb làmina |
| S/FTP | Malla global i cada parell amb làmina (màxima protecció) |

El cable blindat només protegeix si la presa de terra és correcta a tots dos extrems.

### Connectors i esquemes de connexió

El connector és el **RJ-45** (8P8C). Les normes TIA-568 defineixen dos ordres de colors:

| Pin | T568A | T568B |
| --- | --- | --- |
| 1 | Blanc-verd | Blanc-taronja |
| 2 | Verd | Taronja |
| 3 | Blanc-taronja | Blanc-verd |
| 4 | Blau | Blau |
| 5 | Blanc-blau | Blanc-blau |
| 6 | Taronja | Verd |
| 7 | Blanc-marró | Blanc-marró |
| 8 | Marró | Marró |

- **Cable directe**: el mateix esquema als dos extrems (B-B o A-A). Connecta equips de tipus diferent: PC–commutador, encaminador–commutador.
- **Cable creuat**: A en un extrem i B a l'altre (s'intercanvien els parells 2 i 3). Connectava equips del mateix tipus: commutador–commutador, PC–PC, PC–encaminador.
- **Cable de consola** (*rollover*): els pins s'inverteixen (1↔8, 2↔7…). Connecta un ordinador al port de consola d'un equip de xarxa. Avui sovint se substitueix per un cable USB.

La funció **Auto-MDIX** detecta el tipus de cable i intercanvia els parells automàticament; la majoria d'equips actuals la tenen, i a més a Gigabit els quatre parells transmeten en els dos sentits. Així i tot, cal conèixer la regla per als equips antics i per a les proves.

### Fibra òptica

La **fibra** transmet llum per un nucli de vidre. És immune a les interferències electromagnètiques, no es pot «punxar» fàcilment, arriba més lluny i té més amplada de banda.

| Tipus | Nucli | Font de llum | Abast típic | Classes |
| --- | --- | --- | --- | --- |
| **Multimode (MMF)** | 50 µm (o 62,5 µm) | LED o làser VCSEL, 850 nm | Centenars de metres | OM1–OM5 (a 10 Gbit/s: OM3 ~300 m, OM4 ~400 m) |
| **Monomode (SMF)** | 9 µm | Làser, 1310/1550 nm | Quilòmetres o desenes de quilòmetres | OS1, OS2 |

- Connectors habituals: **LC** (el més comú en equips actuals), **SC**, **MPO/MTP** (multifibra, per a 40/100 Gbit/s).
- Els equips es connecten a la fibra amb **transceptors** intercanviables: **SFP** (1 Gbit/s), **SFP+** (10 Gbit/s), **SFP28** (25 Gbit/s), **QSFP+/QSFP28** (40/100 Gbit/s). Per a distàncies molt curtes hi ha cables **DAC** (coure amb transceptors integrats).
- La fibra sempre treballa en parells (una per transmetre i una per rebre), excepte els transceptors **BiDi**, que fan servir dues longituds d'ona en una sola fibra.

### Cablatge estructurat

El **cablatge estructurat** (TIA-568, ISO/IEC 11801, EN 50173) és un sistema de cablatge genèric, independent de les aplicacions, que s'instal·la una vegada i dura molts anys. Els seus subsistemes són:

- **Àrea de treball**: de la presa de paret a l'equip.
- **Cablatge horitzontal**: de la presa a l'armari de planta (màxim 90 m).
- **Cablatge vertical o troncal d'edifici**: entre armaris de planta i la sala d'equips.
- **Troncal de campus**: entre edificis (normalment fibra).
- **Sales i armaris de telecomunicacions**: amb panells de connexió (*patch panels*), bastidors i electrònica.

Tot el cablatge s'etiqueta i es documenta; és el que permet trobar un cable concret anys després.

## Complements per als criteris d'avaluació

### Elements funcionals, físics i lògics de les xarxes (criteri 1.7)

| Tipus d'element | Exemples |
| --- | --- |
| **Físics** | Cables, connectors, panells de connexió, bastidors, targetes de xarxa, commutadors, encaminadors, punts d'accés, transceptors |
| **Lògics** | Adreces (MAC, IP), màscares, VLAN, taules MAC i d'encaminament, protocols, noms DNS, polítiques de seguretat |
| **Funcionals** | Els serveis que ofereix la xarxa: connectivitat, resolució de noms, assignació d'adreces, autenticació, monitoratge, sortida a Internet |

### Dispositius d'interconnexió segons el nivell (criteri 1.8)

| Dispositiu | Capa OSI | Què fa | Dominis |
| --- | --- | --- | --- |
| **Repetidor** | 1 | Regenera el senyal per allargar l'abast | No separa res |
| **Concentrador** (*hub*) | 1 | Repetidor multiport: tot el que entra per un port surt per tots | Un sol domini de col·lisió |
| **Pont** (*bridge*) | 2 | Filtra trames per MAC entre dos segments | Separa dominis de col·lisió |
| **Commutador** (*switch*) | 2 | Pont multiport amb maquinari dedicat; cada port és un domini de col·lisió | Separa col·lisió; la difusió només amb VLAN |
| **Punt d'accés** | 2 | Pont entre la xarxa sense fils i la cablejada | — |
| **Encaminador** (*router*) | 3 | Reenvia paquets entre xarxes segons la IP de destinació | Separa dominis de difusió |
| **Commutador de capa 3** | 2 i 3 | Commuta dins de cada VLAN i encamina entre VLAN per maquinari | Separa difusió entre VLAN |
| **Tallafoc** | 3 a 7 | Filtra el trànsit segons regles, amb estat | — |
| **Passarel·la** (*gateway*) d'aplicació | 7 | Tradueix entre protocols o aplicacions (proxy, passarel·la de veu) | — |

!!! info "Passarel·la per defecte"
    En la configuració d'un equip, la **passarel·la per defecte** (*default gateway*) és l'adreça IP de l'encaminador de la xarxa local a qui s'envien els paquets destinats a altres xarxes. No s'ha de confondre amb el dispositiu «passarel·la» de capa 7.

## Aprofundiment

### Llegir una trama byte a byte

Aquesta és una petició ARP real, tal com surt de la targeta. L'equip `192.168.10.20` pregunta qui té la `192.168.10.80`:

```text
0x0000:  ffff ffff ffff 001a 2b3c 4d5e 0806 0001
0x0010:  0800 0604 0001 001a 2b3c 4d5e c0a8 0a14
0x0020:  0000 0000 0000 c0a8 0a50
```

| Bytes | Valor | Camp |
| --- | --- | --- |
| 0–5 | `ff ff ff ff ff ff` | MAC de destinació: difusió |
| 6–11 | `00 1a 2b 3c 4d 5e` | MAC d'origen |
| 12–13 | `08 06` | EtherType: ARP |
| 14–15 | `00 01` | Tipus de maquinari: Ethernet |
| 16–17 | `08 00` | Protocol: IPv4 |
| 18, 19 | `06`, `04` | Longitud de les adreces: 6 i 4 bytes |
| 20–21 | `00 01` | Operació: 1 = petició (2 = resposta) |
| 22–27 | `00 1a 2b 3c 4d 5e` | MAC de qui pregunta |
| 28–31 | `c0 a8 0a 14` | IP de qui pregunta: 192.168.10.20 |
| 32–37 | tot zeros | MAC buscada: encara no se sap |
| 38–41 | `c0 a8 0a 50` | IP buscada: 192.168.10.80 |

Són 42 bytes, i el mínim d'Ethernet és 64. Al cable s'hi afegeixen 18 bytes de farciment i els 4 de l'FCS: 42 + 18 + 4 = 64. Les captures fetes a l'equip emissor no els mostren, perquè els posa la targeta.

### Una petició web, paquet a paquet

La mateixa parella d'equips, demanant una pàgina de tres caràcters (captura real, resumida):

```text
 1  ARP  Request who-has 192.168.10.80 tell 192.168.10.20
 2  ARP  Reply 192.168.10.80 is-at 00:1a:2b:00:00:80
 3  .20:35962 > .80:80   [S]   seq 3655069644, mss 1460        ← SYN
 4  .80:80 > .20:35962   [S.]  seq 1666809740, ack 3655069645  ← SYN-ACK
 5  .20:35962 > .80:80   [.]   ack 1                           ← ACK: connexió oberta
 6  .20:35962 > .80:80   [P.]  76 bytes                        ← petició HTTP
 7  .80:80 > .20:35962   [.]   ack 77
 8  .80:80 > .20:35962   [P.]  41 bytes                        ← resposta
 9  .20:35962 > .80:80   [.]   ack 42
10  .80:80 > .20:35962   [F.]                                  ← FIN
11  .20:35962 > .80:80   [F.]                                  ← FIN
12  .80:80 > .20:35962   [.]                                   ← tancada
```

- L'`ack` és sempre **el proper byte que s'espera**: SYN i FIN compten com un byte. Per això el servidor respon `3655069645`, un més.
- La **MSS** de 1460 surt de l'MTU: 1500 − 20 (IP) − 20 (TCP).
- El client tria un port **efímer** (35962); el servidor escolta sempre al 80.

I si no hi ha cap servei al port? La mateixa prova al port 81:

```text
.20:49702 > .80:81   [S]
.80:81 > .20:49702   [R.]        ← RST: «aquí no escolta ningú»
```

| Resposta al SYN | Què vol dir |
| --- | --- |
| SYN-ACK | Servei actiu |
| RST | L'equip hi és, però el servei no: *connection refused* |
| Res | Tallafoc que descarta, equip apagat o ruta incorrecta: *timed out* |

Aquesta taula resol moltes incidències: «rebutjada» i «temps esgotat» són problemes **diferents**.

### Quant ocupa de debò una trama

Per cada trama, a més dels 1518 bytes, el cable porta 8 de preàmbul i 12 de separació: **1538 bytes** per transportar 1460 de dades TCP.

> Rendiment màxim: 1460 / 1538 = 94,9 %. En un enllaç d'1 Gbit/s, com a molt **949 Mbit/s** de dades.

Amb paquets petits el límit és el nombre de trames. Una trama mínima ocupa 64 + 20 = 84 bytes: a 1 Gbit/s hi caben 1 000 000 000 / (84 × 8) = **1,488 milions de trames per segon**. És el valor que surt a les fitxes dels commutadors (Mpps).

### Diagnosticar per capes

| Capa | Pregunta | Prova |
| --- | --- | --- |
| 1 | Hi ha senyal? | LED, `ip link`, comprovador de cables |
| 2 | Es veuen les MAC? | `ip neigh`, `show mac address-table` |
| 3 local | Arribo a la passarel·la? | `ping` a la passarel·la |
| 3 remota | On s'atura? | `traceroute` / `tracert` |
| 4 | Contesta el port? | `nc -vz equip port`, `Test-NetConnection -Port` |
| 7 | Contesta l'aplicació? | `curl -v`, `dig` |

Es pot començar per baix, per dalt o pel mig. **Pel mig** (un `ping` a la destinació) sol ser el més ràpid: si funciona, les capes 1 a 3 queden descartades de cop.

## Exercicis resolts

??? example "1. Encapsular a mà"
    Una aplicació envia 3 000 bytes per TCP en una xarxa Ethernet amb MTU 1500, sense opcions. Quants segments calen i quants bytes viatgen comptant fins a l'FCS?

    MSS 1460: 1460 + 1460 + 80 = **3 segments**. Cadascun hi afegeix 20 (TCP) + 20 (IP) + 18 (Ethernet) = 58 bytes: 3 000 + 3 × 58 = **3 174 bytes**. La tercera trama fa 138 bytes i no necessita farciment.

??? example "2. Interpretar una captura"
    Un client envia SYN tres vegades, a 0, 1 i 3 segons, i no rep res. Què vol dir i què no pot ser?

    Són retransmissions amb espera creixent: el SYN o la resposta es perden. **No** pot ser que el servei estigui aturat en un equip accessible sense tallafoc, perquè hauria arribat un RST. Cal buscar un tallafoc, l'equip apagat o la ruta de tornada.

??? example "3. Convertir amb sentit"
    Quin EtherType és `0x86DD` i quin valor decimal té? I quina IP és `0xC0000250`?

    0x86DD = 8·4096 + 6·256 + 13·16 + 13 = 32768 + 1536 + 208 + 13 = **34525**: IPv6. `C0 00 02 50` = 192.0.2.80.

## Per repassar

??? question "1. Per què es diu que la comunicació entre capes homòlogues és virtual?"
    Perquè les dades no viatgen directament de la capa *n* d'un equip a la capa *n* de l'altre: baixen per totes les capes de l'emissor, travessen el medi físic i pugen per totes les capes del receptor. Cada capa només «veu» la capçalera de la seva homòloga.

??? question "2. Converteix 11000000.10101000.00001010.00000001 a decimal i 10.20.30.40 a hexadecimal."
    192.168.10.1. I 10.20.30.40 = 0x0A.0x14.0x1E.0x28 (0A141E28).

??? question "3. Un paquet passa per tres encaminadors fins al destí. Quantes vegades canvia la MAC de destinació i quantes la IP de destinació?"
    La MAC de destinació canvia a cada salt: el PC l'envia a la MAC del primer encaminador, i cada encaminador posa la del següent equip (en total, quatre trames diferents). La IP de destinació no canvia mai (sense NAT).

??? question "4. Quina diferència hi ha entre la topologia física i la lògica? Posa un exemple."
    La física és com estan connectats els cables; la lògica, com circulen les dades. Una LAN amb concentrador és físicament una estrella i lògicament un bus (tots comparteixen el medi i reben totes les trames).

??? question "5. Per què l'Ethernet actual no fa servir CSMA/CD?"
    Perquè amb commutadors cada enllaç és dedicat i full dúplex: no hi ha medi compartit i, per tant, no hi pot haver col·lisions.

??? question "6. Quin cable faries servir per unir dos edificis a 350 m a 10 Gbit/s, i per què no parell trenat?"
    Fibra (multimode OM4 o, millor, monomode). El parell trenat només arriba a 100 m i, entre edificis, la fibra també evita problemes de diferències de potencial elèctric i de llamps.

??? question "7. Identifica el fabricant i el tipus de l'adreça 01:00:5E:00:00:05."
    No identifica cap fabricant: el primer byte (0x01) té el bit de grup activat, i el prefix 01:00:5E correspon a la multidifusió IPv4. És l'adreça MAC de 224.0.0.5 (tots els encaminadors OSPF).

??? question "8. Ordena de més a menys abast: LAN, PAN, WAN, MAN."
    WAN, MAN, LAN, PAN.
