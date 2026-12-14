# 2. Integració d'elements en una xarxa

!!! abstract "Resultat d'aprenentatge"
    **RA2.** Integra ordinadors i perifèrics en xarxes cablejades i sense fils, avaluant-ne el funcionament i les prestacions.

    Criteris d'avaluació: 2.1 estàndards de xarxes cablejades i sense fils · 2.2 muntatge de cables directes, creuats i de consola · 2.3 comprovadors de cables · 2.4 adreçament IP i màscares · 2.5 configuració d'adaptadors en diferents sistemes · 2.6 integració de dispositius · 2.7 comprovació de la connectivitat · 2.8 mapes físic i lògic · 2.9 monitoratge amb SNMP.

    A la pràctica: [Guia del laboratori · RA2](../ra2-integracio.md) i [Gestió i monitoratge](../ra2-monitoratge.md).

## 2.1 Els medis físics

El **medi físic** és el camí per on viatja el senyal. N'hi ha de tres famílies, i cada una codifica els bits d'una manera diferent:

| Medi | Senyal | Avantatges | Limitacions |
| --- | --- | --- | --- |
| **Coure** (parell trenat, coaxial) | Impulsos elèctrics | Barat, fàcil d'instal·lar, pot portar alimentació (PoE) | Distància limitada (100 m en parell trenat), sensible a interferències |
| **Fibra òptica** | Impulsos de llum | Molta amplada de banda, grans distàncies, immune a interferències, aïllament elèctric | Més cara i delicada; cal transceptors |
| **Sense fils** | Ones electromagnètiques (ràdio, microones, infraroig) | Mobilitat, sense cablatge | Medi compartit, interferències, menys rendiment efectiu, seguretat |

La capa física defineix la **codificació** (com es representen els 0 i 1: Manchester a 10BASE-T, 4B5B a 100BASE-TX, modulacions de diversos nivells PAM a Gigabit i superiors) i la **senyalització** (nivells de tensió, potència de llum, freqüències). Codificar més bits per símbol és el que permet que el mateix cable de coure arribi a velocitats molt més altes.

## 2.2 Ample de banda i tasa de transferència

| Concepte | Definició | Exemple |
| --- | --- | --- |
| **Amplada de banda** (*bandwidth*) | Capacitat màxima teòrica d'un enllaç, en bit/s | Un port Gigabit: 1 Gbit/s |
| **Taxa de transferència** (*throughput*) | Bits que realment passen per unitat de temps | 940 Mbit/s mesurats amb `iperf3` |
| **Rendiment útil** (*goodput*) | Dades útils de l'aplicació, sense capçaleres ni retransmissions | Velocitat de descàrrega d'un fitxer |
| **Latència** (retard) | Temps que triga un bit a anar d'un extrem a l'altre | 20 ms d'anada i tornada (RTT) |
| **Variació del retard** (*jitter*) | Diferència entre els retards de paquets successius | Molt important per a la veu i el vídeo |

La taxa de transferència sempre és inferior a l'amplada de banda per les capçaleres, els temps entre trames, les confirmacions de TCP, les retransmissions i el trànsit d'altres usuaris. En un camí amb diversos enllaços, el rendiment el marca l'enllaç més lent (**coll d'ampolla**).

!!! example "Càlcul de temps de transferència"
    Un fitxer de 2 GB per un enllaç de 100 Mbit/s amb un rendiment efectiu del 90 %:
    2 GB = 2 · 8 · 10⁹ bits = 16 · 10⁹ bits. Velocitat efectiva: 90 · 10⁶ bit/s.
    Temps = 16 · 10⁹ / 90 · 10⁶ ≈ **178 s** (uns 3 minuts). Amb un enllaç Gigabit, uns 18 s.

La latència té quatre components: **propagació** (la distància: la llum a la fibra recorre uns 200 km per mil·lisegon), **transmissió** (posar els bits al cable, depèn de la velocitat), **processament** a cada equip i **cues** quan hi ha congestió.

## 2.3 Els cables metàl·lics (coaxial, STP i UTP)

### Cable coaxial

Format per un conductor central, un aïllant (dielèctric), una malla conductora que fa de blindatge i una coberta. Va ser el medi de les primeres Ethernet (10BASE5 i 10BASE2, en topologia de bus amb terminadors). Avui s'utilitza en televisió per cable, antenes i accés a Internet **HFC** (híbrid fibra-coaxial, estàndard DOCSIS), amb connectors F i BNC.

### Parell trenat sense blindatge (UTP)

Quatre parells de fils trenats amb un nombre de voltes diferent per parell per reduir la diafonia. És el cable de les LAN d'oficina: lleuger, flexible i barat. Les categories i distàncies són al [bloc 1](1-caracteritzacio-xarxes.md#19-tipus-de-cablatge-ethernet).

### Parell trenat blindat (STP i variants)

Afegeix làmines d'alumini o malla, al voltant de cada parell, del conjunt, o tots dos (F/UTP, U/FTP, S/FTP). Es fa servir en entorns amb moltes interferències (indústria, prop de motors o de línies elèctriques) i en categories altes (6A, 7, 8). És més rígid i car, i el blindatge s'ha de connectar a terra correctament.

### Cables de les instal·lacions

- **Rígid** (*solid*): un fil massís per conductor. Per al cablatge horitzontal fix, entre el panell i la presa de paret.
- **Flexible** (*stranded*): diversos fils per conductor. Per als latiguillos.
- **LSZH** (*Low Smoke Zero Halogen*): coberta que no fa fums tòxics en cas d'incendi. És el que es demana als edificis públics.

## 2.4 Factors físics que afecten la transmissió

| Factor | Què passa | Com es redueix |
| --- | --- | --- |
| **Atenuació** | El senyal perd potència amb la distància (es mesura en dB) | Respectar les distàncies màximes; repetidors o fibra |
| **Soroll i interferències (EMI/RFI)** | Senyals externs (motors, fluorescents, ràdio) es sumen al senyal | Trenat, blindatge, separació de cables elèctrics, fibra |
| **Diafonia** (*crosstalk*) | Un parell indueix senyal en un altre del mateix cable: NEXT (a l'extrem proper), FEXT (a l'extrem llunyà), *alien crosstalk* (entre cables veïns) | Trenat ben fet fins al connector, categories superiors |
| **Pèrdua de retorn** | Part del senyal rebota per canvis d'impedància (connectors mal fets, cables esclafats) | Connexions de qualitat, respectar el radi de curvatura |
| **Retard i desfasament** (*delay skew*) | Els parells tenen longituds diferents i els bits arriben desfasats | Cable de qualitat |
| **Dispersió** (fibra) | Els impulsos de llum s'eixamplen: modal (a la multimode, pels diversos camins) i cromàtica | Fibra monomode, longitud d'ona adequada |
| **Brutícia i corbes** (fibra) | Pols als connectors i corbes massa tancades fan perdre llum | Netejar els connectors, respectar el radi mínim |
| **Propagació per ràdio** | Pèrdua amb la distància, obstacles (parets, metall, aigua), reflexions (multicamí), interferències d'altres xarxes | Bona ubicació dels punts d'accés, planificació de canals |

## 2.5 La connexió sense fils. Els espectres d'ona de microones i radio. Tipologies. Associació i autenticació a la WLAN

### L'espectre electromagnètic

Les xarxes sense fils fan servir ones de **ràdio** i **microones**. Les bandes més usades per a xarxes locals són bandes **ISM** o d'ús comú, que no requereixen llicència però que tenen límits de potència:

| Banda | Característiques | Ús |
| --- | --- | --- |
| **2,4 GHz** | Més abast i millor penetració de parets; només 3 canals de 20 MHz sense solapament (1, 6 i 11 a Europa, on n'hi ha 13); molt saturada (Bluetooth, microones) | Wi-Fi 4, 6; IoT |
| **5 GHz** | Menys abast, molts més canals, canals amples (40, 80, 160 MHz); alguns canals requereixen DFS (cedir el pas als radars) | Wi-Fi 5, 6, 7 |
| **6 GHz** | Molts canals nets; a Europa, la part baixa (5945–6425 MHz); només per a equips nous | Wi-Fi 6E, 7 |
| **Infraroig, 60 GHz** | Molt poc abast, visió directa | Enllaços específics (WiGig) |

Altres tecnologies sense fils: **Bluetooth** (PAN, 2,4 GHz), **Zigbee** i **Thread** (IoT de baix consum), **LoRaWAN** (IoT de llarg abast), **xarxes mòbils** (4G, 5G) i **WiMAX** (vegeu el [bloc 7](7-acces-internet.md)).

### Estàndards Wi-Fi (IEEE 802.11)

| Estàndard | Nom comercial | Any | Bandes | Velocitat màxima teòrica |
| --- | --- | --- | --- | --- |
| 802.11b | — | 1999 | 2,4 GHz | 11 Mbit/s |
| 802.11a | — | 1999 | 5 GHz | 54 Mbit/s |
| 802.11g | — | 2003 | 2,4 GHz | 54 Mbit/s |
| 802.11n | Wi-Fi 4 | 2009 | 2,4 i 5 GHz | 600 Mbit/s (MIMO) |
| 802.11ac | Wi-Fi 5 | 2013 | 5 GHz | ~6,9 Gbit/s (MU-MIMO de baixada) |
| 802.11ax | Wi-Fi 6 / 6E | 2019 / 2021 | 2,4, 5 (i 6) GHz | ~9,6 Gbit/s (OFDMA, més eficient amb molts clients) |
| 802.11be | Wi-Fi 7 | 2024 | 2,4, 5 i 6 GHz | ~46 Gbit/s (canals de 320 MHz, *multi-link*) |

Les velocitats reals són molt més baixes: el medi és compartit i semidúplex, i depèn de la distància i del nombre de clients. Wi-Fi no pot detectar col·lisions mentre transmet, i per això fa servir **CSMA/CA** (evitar col·lisions): escolta, espera un temps aleatori i el receptor confirma cada trama. Opcionalment es fa servir **RTS/CTS** per reservar el medi.

### Tipologies

- **Ad hoc** (IBSS): els equips es connecten directament entre si, sense punt d'accés.
- **Infraestructura**: els clients es connecten a un **punt d'accés** (AP), que els uneix a la xarxa cablejada. Un AP i els seus clients formen un **BSS**, identificat pel **BSSID** (la MAC de la ràdio de l'AP). Diversos AP amb el mateix nom de xarxa (**SSID**) formen un **ESS**, i els clients poden passar d'un a l'altre (**itinerància**, *roaming*).
- **Malla** (*mesh*): els AP es connecten entre si per ràdio per estendre la cobertura sense cablejar-los tots.
- **Pont** (*bridge*, punt a punt o punt a multipunt): uneix dues xarxes cablejades per ràdio, per exemple entre edificis.

Els AP poden ser **autònoms** (cadascun es configura per separat) o **lleugers**, gestionats per un **controlador de xarxa sense fils** (WLC), que en centralitza la configuració, els canals, la potència i la itinerància. Molts fabricants ofereixen controladors al núvol.

### Associació i autenticació

Un client s'uneix a una WLAN en tres passos:

1. **Descoberta**: escolta les **balises** (*beacons*) que envien els AP o envia **sol·licituds de sondeig** (*probe requests*). Si l'SSID està amagat, no apareix a les balises, però això no és cap mesura de seguretat.
2. **Autenticació 802.11**: a les xarxes actuals és un pas formal (sistema obert); la seguretat real ve després.
3. **Associació**: el client i l'AP acorden els paràmetres i l'AP li assigna un identificador d'associació.

Després, segons la seguretat configurada, es fa l'autenticació real i es generen les claus de xifratge (encaixada de quatre vies a WPA2/WPA3):

| Mètode | Xifratge | Estat |
| --- | --- | --- |
| Obert | Cap | Només amb portal captiu o OWE (*Enhanced Open*), que xifra sense contrasenya |
| WEP | RC4 | **Trencat**, no s'ha de fer servir |
| WPA (TKIP) | RC4 amb TKIP | Obsolet |
| **WPA2** | AES-CCMP | Acceptable; vulnerable a atacs de diccionari si la contrasenya és feble |
| **WPA3** | AES (GCMP-256 a Enterprise 192 bits); **SAE** a Personal | Recomanat: SAE resisteix els atacs de diccionari fora de línia |

Cada versió té dos modes:

- **Personal** (PSK o SAE): una contrasenya compartida per tots els usuaris. Per a llars i petites oficines.
- **Enterprise** (802.1X): cada usuari s'autentica amb les seves credencials o un certificat contra un servidor **RADIUS**, mitjançant un mètode **EAP** (PEAP, EAP-TLS). Per a empreses: permet revocar un usuari sense canviar la contrasenya de tothom.

## 2.6 Adreçament

Les xarxes fan servir tres nivells d'adreces, cadascun amb el seu paper (vegeu també [1.4](1-caracteritzacio-xarxes.md#14-encapsulat-de-la-informacio)):

- **Adreça física (MAC)**: identifica la interfície dins de la xarxa local. Es fa servir per lliurar la trama al següent equip.
- **Adreça lògica (IP)**: identifica l'equip a escala global i és jeràrquica (xarxa + equip), cosa que permet encaminar. Es configura, no ve gravada.
- **Port**: identifica el servei o l'aplicació dins de l'equip.

Per lligar les dues primeres, cada equip manté una **taula ARP** (IPv4) o de **veïns** (IPv6). Si necessita enviar un paquet a una IP de la seva xarxa i no en sap la MAC, fa una **petició ARP** en difusió («qui té 192.168.1.20?») i l'equip amb aquesta IP respon amb la seva MAC.

```text
C:\> arp -a                   # Windows
$ ip neigh                    # Linux
R1# show ip arp               # Cisco
```

### IPv6 en resum

IPv4 té unes 4 300 milions d'adreces, i els registres regionals ja les han esgotades (l'IANA va repartir els darrers blocs el 2011 i el RIPE NCC es va quedar sense adreces lliures el 2019). **IPv6** amplia l'adreça a **128 bits**:

- S'escriu en 8 grups de 4 xifres hexadecimals separats per `:`. Es poden ometre els zeros inicials de cada grup i substituir **una sola vegada** una seqüència de grups de zeros per `::`. Exemple: `2001:0db8:0000:0000:0010:0000:0000:0001` → `2001:db8::10:0:0:1`.
- Una xarxa local té normalment un prefix **/64**: 64 bits de xarxa i 64 d'identificador d'interfície.
- Tipus principals: **unidifusió global** (GUA, `2000::/3`), **enllaç local** (LLA, `fe80::/10`, totes les interfícies en tenen una, no s'encamina), **local única** (ULA, `fc00::/7`, equivalent a les privades), **multidifusió** (`ff00::/8`). **No hi ha difusió**: les funcions de difusió es fan amb multidifusió.
- Configuració automàtica: **SLAAC** (l'equip forma la seva adreça amb el prefix que anuncia l'encaminador), **DHCPv6** amb estat o sense estat, o manual. L'identificador d'interfície pot ser **EUI-64** (derivat de la MAC: s'insereix `FFFE` al mig i s'inverteix el setè bit) o aleatori per privadesa.

## 2.7 Dominis de col·lisió i de difusió

- Un **domini de col·lisió** és el conjunt d'equips que comparteixen el medi i les trames dels quals poden col·lisionar. Amb concentradors, tots els ports en formen un de sol; cada port d'un commutador en full dúplex és un domini separat (i sense col·lisions reals).
- Un **domini de difusió** és el conjunt d'equips que reben les trames de difusió (`FF:FF:FF:FF:FF:FF`) d'un d'ells. Els commutadors reenvien la difusió per tots els ports de la mateixa VLAN; només un **encaminador** (o una frontera de VLAN) la talla.

| Dispositiu | Separa dominis de col·lisió | Separa dominis de difusió |
| --- | --- | --- |
| Concentrador | No | No |
| Pont / commutador | Sí, un per port | No (sí entre VLAN) |
| Encaminador | Sí | Sí, un per interfície |

Un domini de difusió massa gran degrada la xarxa: tots els equips han de processar ARP, DHCP, anuncis de serveis… Per això les xarxes es divideixen en subxarxes i VLAN de mida raonable (sovint, no més de 254 equips).

!!! example "Comptar dominis"
    Un encaminador amb dues interfícies, cadascuna connectada a un commutador de 24 ports amb 10 PC, i a un dels commutadors un concentrador amb 4 PC més: hi ha **2 dominis de difusió** (un per interfície de l'encaminador). Dominis de col·lisió: cada port de commutador en ús és un domini (els 10 PC de cada commutador, el port cap a l'encaminador de cada un i el port cap al concentrador), i el concentrador amb els seus 4 PC compta com un sol domini.

## 2.8 Adreces IPv4 i màscares de xarxa

### Estructura

Una adreça IPv4 té **32 bits**, escrits en **notació decimal amb punts**: quatre octets de 0 a 255 (192.168.10.25). Té dues parts:

- **Part de xarxa**: comuna a tots els equips de la mateixa xarxa.
- **Part d'equip** (*host*): identifica cada equip dins de la xarxa.

La **màscara de xarxa** indica on acaba la part de xarxa: els bits a 1 marquen la xarxa i els bits a 0 l'equip. S'escriu en decimal (255.255.255.0) o amb la **longitud del prefix** (/24 = 24 bits a 1).

### Càlculs bàsics

Per a 192.168.10.25/26:

1. **Adreça de xarxa**: operació AND bit a bit entre l'adreça i la màscara. L'últim octet: 25 = 00011001; màscara 192 = 11000000 → 00000000 = 0. Xarxa: **192.168.10.0/26**.
2. **Adreça de difusió**: tots els bits d'equip a 1. Amb 6 bits d'equip: 00111111 = 63 → **192.168.10.63**.
3. **Rang d'adreces utilitzables**: de la xarxa + 1 a la difusió − 1: **192.168.10.1 – 192.168.10.62**.
4. **Nombre d'equips**: 2ʰ − 2, on *h* són els bits d'equip: 2⁶ − 2 = **62**.

| Prefix | Màscara | Adreces | Equips |
| --- | --- | --- | --- |
| /24 | 255.255.255.0 | 256 | 254 |
| /25 | 255.255.255.128 | 128 | 126 |
| /26 | 255.255.255.192 | 64 | 62 |
| /27 | 255.255.255.224 | 32 | 30 |
| /28 | 255.255.255.240 | 16 | 14 |
| /29 | 255.255.255.248 | 8 | 6 |
| /30 | 255.255.255.252 | 4 | 2 |
| /16 | 255.255.0.0 | 65 536 | 65 534 |

Un equip decideix si un destí és a la seva xarxa comparant la part de xarxa (aplicant la seva màscara). Si és a la mateixa xarxa, li envia la trama directament; si no, l'envia a la **passarel·la per defecte**.

### Classes (història) i adreces especials

Al començament, la màscara venia donada per la **classe** de l'adreça (el valor del primer octet). Avui s'encamina **sense classe** (CIDR, [bloc 6](6-protocols-dinamics.md)), però els termes encara apareixen:

| Classe | Primer octet | Màscara per defecte | Ús |
| --- | --- | --- | --- |
| A | 1–126 | /8 | Unidifusió |
| B | 128–191 | /16 | Unidifusió |
| C | 192–223 | /24 | Unidifusió |
| D | 224–239 | — | Multidifusió |
| E | 240–255 | — | Reservades |

| Bloc | Ús | Referència |
| --- | --- | --- |
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | **Privades**: no s'encaminen a Internet | RFC 1918 |
| 127.0.0.0/8 | Bucle local (*loopback*) | RFC 1122 |
| 169.254.0.0/16 | Enllaç local (APIPA): l'equip se la posa si no troba cap servidor DHCP | RFC 3927 |
| 100.64.0.0/10 | Espai compartit per al CGNAT dels operadors | RFC 6598 |
| 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 | Documentació i exemples | RFC 5737 |
| 0.0.0.0/8 | «Aquesta xarxa»; 0.0.0.0/0 és la ruta per defecte | RFC 1122 |
| 255.255.255.255 | Difusió limitada a la xarxa local | RFC 919 |

El registre complet d'adreces de propòsit especial és a l'[RFC 6890](https://www.rfc-editor.org/rfc/rfc6890).

### Subxarxes de mida fixa

**Fer subxarxes** és prendre bits de la part d'equip per crear diverses xarxes més petites. Amb *n* bits presos s'obtenen 2ⁿ subxarxes.

!!! example "192.168.10.0/24 en 4 subxarxes"
    Calen 2 bits (2² = 4): prefix /26, màscara 255.255.255.192, 62 equips per subxarxa. El salt entre subxarxes és 256 − 192 = **64**.

    | Subxarxa | Xarxa | Primera | Última | Difusió |
    | --- | --- | --- | --- | --- |
    | 1 | 192.168.10.0 | .1 | .62 | .63 |
    | 2 | 192.168.10.64 | .65 | .126 | .127 |
    | 3 | 192.168.10.128 | .129 | .190 | .191 |
    | 4 | 192.168.10.192 | .193 | .254 | .255 |

Quan les xarxes necessiten mides diferents, es fan servir màscares de longitud variable (**VLSM**, [bloc 6.4](6-protocols-dinamics.md#64-la-subdivisio-de-xarxes-i-lus-de-mascares-de-longitud-variable-vlm)).

## 2.9 Adreçament dinàmic (DHCP)

**DHCP** (*Dynamic Host Configuration Protocol*, RFC 2131) assigna automàticament la configuració IP als equips. Fa servir UDP: el servidor escolta al port **67** i el client al **68**.

### El procés DORA

| Pas | Missatge | De → a | Contingut |
| --- | --- | --- | --- |
| 1 | **DHCPDISCOVER** | Client → difusió | «Necessito una adreça» (el client encara no en té: origen 0.0.0.0) |
| 2 | **DHCPOFFER** | Servidor → client | Oferta d'adreça i paràmetres |
| 3 | **DHCPREQUEST** | Client → difusió | «Accepto l'oferta d'aquest servidor» (els altres servidors en retiren la seva) |
| 4 | **DHCPACK** | Servidor → client | Confirmació; l'adreça queda concedida |

Altres missatges: **DHCPNAK** (el servidor rebutja la petició), **DHCPRELEASE** (el client allibera l'adreça), **DHCPDECLINE** (el client detecta que l'adreça ja està en ús), **DHCPINFORM** (només demana paràmetres).

### Concessions i paràmetres

- L'adreça es dona per un temps limitat, la **concessió** (*lease*). A la meitat del temps (T1, 50 %) el client intenta renovar-la amb el mateix servidor, i al 87,5 % (T2) amb qualsevol servidor.
- Paràmetres habituals (opcions): màscara (opció 1), passarel·la (3), servidors DNS (6), nom de domini (15), temps de concessió (51), servidor TFTP i fitxer d'arrencada (66, 67, per a telèfons IP i arrencada per xarxa).
- **Assignació dinàmica** (d'un rang), **automàtica** (permanent) i **reserves** o assignació manual (sempre la mateixa adreça per a una MAC concreta, útil per a impressores i servidors).

### Agent de retransmissió (relay)

Els missatges DISCOVER són de difusió i no travessen els encaminadors. Si el servidor és en una altra xarxa, l'encaminador fa d'**agent de retransmissió**: rep la difusió, la converteix en unidifusió cap al servidor i hi afegeix el camp **giaddr** (l'adreça de la interfície per on ha arribat), perquè el servidor sàpiga de quin rang ha de donar l'adreça. A Cisco: `ip helper-address`.

### DHCP en IPv6

A IPv6 l'encaminador anuncia el prefix amb missatges **RA** (*Router Advertisement*), que porten indicadors per dir al client què ha de fer: **SLAAC** (formar-se l'adreça sol), **DHCPv6 sense estat** (SLAAC per a l'adreça i DHCPv6 per al DNS) o **DHCPv6 amb estat** (DHCPv6 dona l'adreça). Els ports són UDP 546 (client) i 547 (servidor).

!!! warning "Seguretat"
    Qualsevol equip pot fer de servidor DHCP i donar una passarel·la falsa (atac d'home al mig) o esgotar el rang (*DHCP starvation*). Les defenses, com el *DHCP snooping*, es treballen al mòdul de seguretat en xarxes.

## 2.10 Adaptadors

L'**adaptador** o **targeta de xarxa** (NIC, *Network Interface Card*) connecta l'equip al medi. Fa les funcions de les capes 1 i 2: codifica i descodifica el senyal, construeix i comprova les trames i filtra les que no són per a ell (excepte en **mode promiscu**, el que fan servir els analitzadors de trànsit).

- **Formats**: integrada a la placa, targeta PCIe, USB, M.2 (Wi-Fi), mòduls SFP als servidors.
- **Característiques**: velocitats suportades, nombre de ports, Wi-Fi i Bluetooth, PoE (a l'inrevés, com a equip alimentat), suport de VLAN, *Wake-on-LAN*, descàrrega de tasques al maquinari (sumes de verificació, segmentació TCP), cues múltiples per a servidors, SR-IOV per a virtualització.
- **Controlador** (*driver*): el programari que permet al sistema operatiu fer servir l'adaptador. Sovint el problema d'un adaptador que «no funciona» és el controlador.
- **Indicadors (LED)**: enllaç (connexió física establerta) i activitat (trànsit), i a vegades el color indica la velocitat.

Quan cal connectar un equip a la fibra, hi ha dues opcions:

- **Targeta de fibra**: un adaptador amb port de fibra (SC o LC) o amb una ranura per a transceptors SFP. Cal que l'estàndard coincideixi amb el de l'altre extrem (per exemple, 1000BASE-SX amb 1000BASE-SX).
- **Convertidor de mitjà** (*media converter*): una caixa amb un port de coure (RJ-45) i un de fibra que converteix el senyal d'un medi a l'altre. Permet allargar un enllaç de coure més enllà dels 100 m o connectar per fibra equips que no tenen ports de fibra. Es fan servir per parelles, un a cada extrem, i també han de coincidir en estàndard, velocitat, longitud d'ona i tipus de fibra.

En màquines virtuals, l'adaptador és virtual (e1000, VirtIO, vmxnet3) i es connecta a un pont o commutador virtual de l'hipervisor.

## 2.11 Adaptadors amb fil: instal·lació i configuració

### Passos generals

1. Instal·lar físicament l'adaptador (si no és integrat) i comprovar que el sistema el detecta.
2. Instal·lar o actualitzar el controlador.
3. Connectar el cable i comprovar els LED d'enllaç.
4. Configurar l'adreçament: automàtic (DHCP) o estàtic (adreça, màscara, passarel·la, DNS).
5. Comprovar la configuració i la connectivitat.

### Windows

```powershell
Get-NetAdapter                                   # adaptadors i estat
Get-NetIPConfiguration                           # configuració IP
New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.10.20 `
                 -PrefixLength 24 -DefaultGateway 192.168.10.1
Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 192.168.10.10
Set-NetIPInterface -InterfaceAlias "Ethernet" -Dhcp Enabled   # tornar a DHCP
ipconfig /all                                    # resum clàssic
ipconfig /release ; ipconfig /renew              # renovar la concessió DHCP
```

També es pot fer des de *Configuració > Xarxa i Internet* o amb `netsh interface ip set address`.

### Linux

```bash
ip -br link                     # interfícies i estat
ip -br addr                     # adreces
ip route                        # taula de rutes
# Configuració temporal (es perd en reiniciar):
sudo ip addr add 192.168.10.20/24 dev enp1s0
sudo ip route add default via 192.168.10.1
# Configuració persistent amb NetworkManager (Fedora, RHEL, AlmaLinux, Ubuntu escriptori):
sudo nmcli con mod enp1s0 ipv4.method manual ipv4.addresses 192.168.10.20/24 \
     ipv4.gateway 192.168.10.1 ipv4.dns 192.168.10.10
sudo nmcli con up enp1s0
# Velocitat i dúplex negociats:
sudo ethtool enp1s0
```

A Ubuntu Server la configuració persistent es fa amb **netplan** (fitxers YAML a `/etc/netplan/`, aplicats amb `sudo netplan apply`), i a Debian amb `/etc/network/interfaces` o systemd-networkd.

### Comprovació

| Ordre | Què comprova |
| --- | --- |
| `ping 127.0.0.1` | La pila TCP/IP de l'equip |
| `ping` a la pròpia adreça | L'adaptador i la configuració |
| `ping` a la passarel·la | L'enllaç i la xarxa local |
| `ping` a una adreça externa | L'encaminament |
| `ping` a un nom | La resolució DNS |
| `tracert` (Windows) / `traceroute` o `tracepath` (Linux) | El camí salt a salt |

## 2.12 Adaptadors sense fil: instal·lació i configuració

A més dels passos de l'adaptador amb fil, cal tenir en compte:

- **Domini regulador**: el país determina quins canals i quina potència es poden fer servir. Un adaptador amb el país mal configurat pot no veure algunes xarxes de 5 o 6 GHz.
- **Compatibilitat**: l'adaptador ha de suportar l'estàndard, la banda i la seguretat de la xarxa (per exemple, WPA3 o la banda de 6 GHz).
- **Perfil de xarxa**: SSID, tipus de seguretat, contrasenya o certificat (Enterprise), i si s'hi ha de connectar automàticament.

### Windows

```powershell
netsh wlan show interfaces                       # estat, senyal, canal, velocitat
netsh wlan show networks mode=bssid              # xarxes visibles i canals
netsh wlan connect name="NomPerfil"
netsh wlan show profiles
```

### Linux

```bash
nmcli dev wifi list                                       # xarxes visibles
sudo nmcli dev wifi connect "SSID" password "contrasenya"
nmcli -f ACTIVE,SSID,CHAN,SIGNAL,SECURITY dev wifi
iw dev                                                    # interfícies sense fils
iw dev wlp2s0 link                                        # AP, freqüència i senyal
```

### Qualitat del senyal

La potència rebuda (**RSSI**) es mesura en dBm (valors negatius: com més proper a 0, millor):

| RSSI | Qualitat |
| --- | --- |
| −30 a −50 dBm | Excel·lent |
| −50 a −67 dBm | Bona; recomanat per a veu i vídeo |
| −67 a −75 dBm | Justa: navegació, però poc rendiment |
| Per sota de −80 dBm | Connexió inestable |

També s'ha de mirar la relació senyal/soroll (SNR) i la saturació del canal, no només el senyal.

## Complements per als criteris d'avaluació

### Muntatge de cables (criteri 2.2)

Material: cable, connectors RJ-45 (de la categoria adequada), protectors, tenalles de crimpar i tallador. Procediment:

1. Tallar el cable a la longitud i treure uns 2–3 cm de coberta sense fer malbé els fils.
2. Destrenar els parells i ordenar els fils segons l'esquema (T568B és el més habitual).
3. Retallar els fils rectes deixant-ne uns 12 mm; el trenat s'ha de mantenir fins al més a prop possible del connector.
4. Introduir els fils fins al fons del connector, amb la coberta dins del connector (per a la subjecció).
5. Crimpar i repetir a l'altre extrem: el mateix esquema per a un cable directe, l'altre per a un creuat, o l'ordre invertit per a un de consola.

### Comprovadors (criteri 2.3)

| Eina | Què verifica |
| --- | --- |
| **Comprovador de continuïtat** (*wiremap*) | Que cada pin arriba al pin correcte: detecta fils oberts, curtcircuits, parells creuats i parells separats |
| **Qualificador** | Si el cable suporta una tecnologia concreta (per exemple, 1 Gbit/s) |
| **Certificador** | Mesures completes (atenuació, NEXT, pèrdua de retorn…) contra una norma (Cat 6A, classe EA); és el que demana un instal·lador professional |
| **TDR** | Distància fins a una avaria en un cable de coure |
| **Localitzador de fallades visual (VFL)** i **mesurador de potència** | Continuïtat i pèrdues en fibra |
| **OTDR** | Perfil complet d'un enllaç de fibra, amb la posició d'empalmaments i avaries |

Molts commutadors tenen una prova de cable integrada (TDR) que es pot llançar des de la línia d'ordres.

### Connectorització i empalmament de fibra (criteris 2.2 i 2.3)

La fibra no es crimpa com el coure. Hi ha tres maneres d'unir-la:

| Mètode | Com | Pèrdua típica | Ús |
| --- | --- | --- | --- |
| **Connectors** | Dos connectors units en un adaptador (SC, LC…) | Fins a 0,75 dB per parell segons TIA-568; molt menys amb connectors de qualitat | Punts on cal connectar i desconnectar: panells, equips |
| **Empalmament per fusió** | Les dues fibres s'alineen i es fonen amb un arc elèctric | Centèsimes de dB (la norma admet fins a 0,3 dB) | Unions permanents; connectorització amb *pigtails* |
| **Empalmament mecànic** | Les fibres s'uneixen dins d'una peça amb gel adaptador d'índex | Més alta que la fusió | Reparacions ràpides, sense fusionadora |

Per connectoritzar un cable de fibra, el més habitual és **fusionar un *pigtail***: un tros de fibra que ja ve amb el connector polit de fàbrica. El procés té sempre els mateixos passos: posar el protector termoretràctil, **pelar** el recobriment, **netejar** amb alcohol isopropílic, **tallar** amb una talladora de precisió (*cleaver*) perquè l'extrem quedi pla i perpendicular, **fusionar**, i **protegir** l'empalmament escalfant el protector. Les fibres que s'uneixen han de ser del mateix tipus: fusionar una multimode amb una monomode dona pèrdues molt altes.

Comprovació de la fibra:

- **Localitzador visual (VFL)**: injecta llum vermella visible per trobar talls i corbes excessives.
- **Font de llum i mesurador de potència**: mesuren la pèrdua total de l'enllaç, que s'ha de comparar amb el **pressupost de pèrdues** (suma de l'atenuació per quilòmetre, connectors i empalmaments) i amb el que admet l'estàndard.
- **OTDR**: dibuixa el perfil de l'enllaç i localitza cada connector, empalmament o avaria.
- **Microscopi o sonda d'inspecció**: per veure si els connectors estan nets. La brutícia és la primera causa de problemes en fibra.

!!! warning "Seguretat amb la fibra"
    Els trossos de fibra que sobren són agulles de vidre: es recullen i es llencen en un contenidor tancat. La llum dels equips (850, 1310, 1550 nm) és invisible i pot fer mal als ulls: mai no s'ha de mirar l'extrem d'una fibra connectada.

### Mapa físic i lògic (criteri 2.8)

- El **mapa físic** mostra on és cada equip, armari i cable: plànols, bastidors, ports i etiquetes.
- El **mapa lògic** mostra com circulen les dades: subxarxes, VLAN, adreces, encaminadors, enllaços i serveis.

Es fan amb eines de diagramació (draw.io/diagrams.net, Visio, Packet Tracer) o es descobreixen automàticament amb eines de monitoratge que fan servir **LLDP**, **CDP** i **SNMP**. Convé fer servir símbols estàndard, una llegenda, i posar-hi data i versió.

### Monitoratge amb SNMP (criteri 2.9)

**SNMP** (*Simple Network Management Protocol*) permet consultar i modificar l'estat dels equips de xarxa.

- **Gestor** (*manager*): el programa de monitoratge (Zabbix, LibreNMS, PRTG, Nagios…).
- **Agent**: el servei que s'executa a l'equip gestionat (commutador, encaminador, servidor).
- **MIB** (*Management Information Base*): l'arbre d'objectes que es poden consultar. Cada objecte té un **OID**, un identificador numèric jeràrquic. Exemples: `1.3.6.1.2.1.1.5.0` (sysName), `1.3.6.1.2.1.2.2.1.8` (ifOperStatus, l'estat de cada interfície).
- Operacions: **GET**, **GETNEXT**, **GETBULK** (consultes), **SET** (modificació), **TRAP** i **INFORM** (avisos que l'agent envia sense que se li demanin; l'INFORM es confirma).
- Ports: UDP **161** (consultes a l'agent) i UDP **162** (avisos al gestor).

| Versió | Seguretat |
| --- | --- |
| SNMPv1 | Comunitat (una contrasenya) en text clar |
| SNMPv2c | Comunitat en text clar; afegeix GETBULK i comptadors de 64 bits |
| **SNMPv3** | Usuaris, autenticació (SHA) i xifratge (AES) amb el nivell **authPriv**: és la que s'ha de fer servir |

Amb SNMP s'obtenen gràfiques d'ús de les interfícies, d'errors, de temperatura o de CPU, i es generen alertes (per exemple, quan cau un enllaç). Es complementa amb **syslog** (registre centralitzat dels missatges dels equips) i **NetFlow/IPFIX** (qui parla amb qui i quant).

## Per repassar

??? question "1. Calcula la xarxa, la difusió i el rang útil de 172.16.45.200/20."
    La màscara /20 és 255.255.240.0; el salt al tercer octet és 16. 45 cau entre 32 i 47. Xarxa 172.16.32.0, difusió 172.16.47.255, rang 172.16.32.1 – 172.16.47.254 (4094 equips).

??? question "2. Per què 172.32.1.1 no és una adreça privada?"
    Perquè el bloc privat 172.16.0.0/12 només va de 172.16.0.0 a 172.31.255.255.

??? question "3. Un client té l'adreça 169.254.33.10. Què ha passat?"
    No ha rebut resposta de cap servidor DHCP i s'ha assignat una adreça d'enllaç local (APIPA). Cal revisar el cable o la Wi-Fi, la VLAN del port, el servidor DHCP o l'agent de retransmissió.

??? question "4. Quina diferència hi ha entre WPA3-Personal i WPA3-Enterprise?"
    Personal fa servir una contrasenya compartida, protegida amb SAE. Enterprise autentica cada usuari amb 802.1X contra un servidor RADIUS, amb credencials o certificats individuals.

??? question "5. Per què una xarxa de 2,4 GHz amb quatre punts d'accés hauria de fer servir els canals 1, 6 i 11?"
    Perquè són els únics canals de 20 MHz que no se solapen entre si: amb canals intermedis, els AP s'interferirien. Si n'hi ha quatre, dos que no siguin veïns poden repetir canal.

??? question "6. Quant trigaria un fitxer de 500 MB per un enllaç de 50 Mbit/s, suposant un 100 % de rendiment?"
    500 MB = 4 · 10⁹ bits; 4 · 10⁹ / 50 · 10⁶ = 80 s.

??? question "7. Per què el servidor DHCP necessita el camp giaddr quan hi ha un agent de retransmissió?"
    Per saber de quina xarxa ve la petició i donar una adreça del rang corresponent: sense aquest camp només veuria l'adreça de l'agent.

??? question "8. Quina versió d'SNMP s'ha de fer servir i per què?"
    SNMPv3 amb nivell authPriv, perquè autentica els missatges i els xifra; v1 i v2c envien la comunitat en text clar i qualsevol que capturi el trànsit la pot llegir.
