# RA2 · Integració d'equips i adreçament

> **RA2.** Integra ordinadors i perifèrics en xarxes cablejades i sense fils, avaluant-ne el funcionament i les prestacions.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La part pràctica de fibra òptica (fusió, convertidors i targeta de fibra) és a [Fibra òptica al laboratori](fibra-optica.md). La teoria completa, amb els títols del currículum, és a [2. Integració d'elements en una xarxa](teoria/2-integracio-elements.md).

!!! abstract "A2 · Pla d'adreces de l'organització, cablejat i xarxa sense fils (14 h, setmanes 5–8)"
    - Muntatge i verificació de cables directes, creuats i de consola.
    - Exercicis de numeració (qüestionari de Moodle) i subxarxes IPv4 i IPv6.
    - Configuració d'adaptadors a Windows i Linux i d'un punt d'accés Aironet 1830i i d'un DIR-882 amb OpenWrt, tots dos amb WPA3.
    - **Lliurable (Pt2):** pla d'adreces de l'organització (gestió, servidors, usuaris, veu i enllaços) que fan servir 0374 i 0375.

## 1. Sistemes de numeració

Les adreces IPv4 i les màscares s'escriuen en decimal però es calculen en binari; les MAC i les IPv6 s'escriuen en hexadecimal (cada dígit hexadecimal són 4 bits).

| Decimal | Binari | Hexadecimal |
| --- | --- | --- |
| 0 | 0000 0000 | 00 |
| 10 | 0000 1010 | 0A |
| 128 | 1000 0000 | 80 |
| 168 | 1010 1000 | A8 |
| 192 | 1100 0000 | C0 |
| 224 | 1110 0000 | E0 |
| 255 | 1111 1111 | FF |

- **Decimal → binari**: restar els pesos 128, 64, 32, 16, 8, 4, 2, 1 d'esquerra a dreta. 168 = 128 + 32 + 8 → 1010 1000.
- **Binari → hexadecimal**: agrupar de 4 en 4 bits. 1010 1000 → A8.
- **Màscara**: el prefix compta els uns. /26 = 11111111.11111111.11111111.11000000 = 255.255.255.192.

Es practica amb el qüestionari de Moodle *Numeració* (10 minuts, un sol intent).

## 2. Rangs IPv4: no totes les adreces són públiques

De 0.0.0.0 a 255.255.255.255 hi ha blocs reservats per a usos concrets. El registre oficial és l'RFC 6890 (amb l'actualització de l'RFC 8190).

| Bloc | Ús | Referència |
| --- | --- | --- |
| 10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16 | Privades: no s'encaminen a Internet | RFC 1918 |
| 100.64.0.0/10 | Espai compartit dels operadors (CGNAT) | RFC 6598 |
| 127.0.0.0/8 | Loopback | RFC 1122 |
| 169.254.0.0/16 | Enllaç local (APIPA) quan no hi ha DHCP | RFC 3927 |
| 192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24 | Documentació i exemples | RFC 5737 |
| 224.0.0.0/4 | Multidifusió | RFC 5771 |
| 240.0.0.0/4 | Reservat | RFC 1112 |
| 255.255.255.255/32 | Difusió limitada | RFC 919 |

Les classes A, B i C (amb màscares fixes /8, /16 i /24) només tenen interès històric: des del 1993 Internet funciona amb CIDR.

**Subxarxes de mida variable (VLSM): exemple resolt.** Repartir 172.16.128.0/18 per a xarxes de 257, 126, 91, 31 i 13 equips. S'ordenen de més gran a més petita i cadascuna rep el prefix més petit que hi càpiga (2ⁿ − 2 ≥ equips):

| Equips | Bits de host | Prefix | Xarxa | Rang útil | Difusió |
| --- | --- | --- | --- | --- | --- |
| 257 | 9 (510) | /23 | 172.16.128.0 | .128.1 – .129.254 | 172.16.129.255 |
| 126 | 7 (126) | /25 | 172.16.130.0 | .130.1 – .130.126 | 172.16.130.127 |
| 91 | 7 (126) | /25 | 172.16.130.128 | .130.129 – .130.254 | 172.16.130.255 |
| 31 | 6 (62) | /26 | 172.16.131.0 | .131.1 – .131.62 | 172.16.131.63 |
| 13 | 4 (14) | /28 | 172.16.131.64 | .131.65 – .131.78 | 172.16.131.79 |

Amb 31 equips no n'hi ha prou amb 5 bits (30 adreces útils): cal un /26. Queda lliure la resta del bloc, de 172.16.131.80 a 172.16.191.255.

**Subxarxes iguals: exemple resolt.** Repartir 10.0.200.0/24 entre almenys 10 grups, tots de la mateixa mida i tan grans com es pugui. Amb 3 bits de subxarxa n'hi ha 8 (no n'hi ha prou); amb 4 bits, 16. Per tant, /28: 16 subxarxes de 14 adreces útils.

| Grup | Xarxa | Rang útil | Difusió |
| --- | --- | --- | --- |
| 1 | 10.0.200.0/28 | .1 – .14 | 10.0.200.15 |
| 2 | 10.0.200.16/28 | .17 – .30 | 10.0.200.31 |
| 3 | 10.0.200.32/28 | .33 – .46 | 10.0.200.47 |
| … | … | … | … |
| 16 | 10.0.200.240/28 | .241 – .254 | 10.0.200.255 |

**CGNAT i reenviament de ports.** Si l'adreça WAN del router de casa és del bloc 100.64.0.0/10 (o una privada), l'operador fa NAT al seu costat i el reenviament de ports del router no funciona des d'Internet. Cal demanar a l'operador que tregui el CGNAT o li assigni una IP pública.

## 3. Equivalents en IPv6

| Prefix | Ús |
| --- | --- |
| fe80::/10 | Enllaç local. Sempre present a cada interfície, no només quan falla el DHCP com l'APIPA |
| fc00::/7 | Adreces locals úniques (ULA), l'equivalent a les privades |
| 2000::/3 | Adreces globals (públiques) |
| ::1/128 | Loopback |
| ff00::/8 | Multidifusió (IPv6 no té difusió) |
| 2001:db8::/32 | Documentació |

Un equip obté l'adreça global per SLAAC (a partir del prefix que anuncia l'encaminador), per DHCPv6 o per configuració manual.

**Tipus d'adreces IPv6.** *Unicast* identifica una interfície; *multicast* arriba a un grup; *anycast* és una adreça unicast assignada a diversos equips, i el paquet arriba al més proper. El prefix habitual d'una LAN és /64: 64 bits de xarxa i 64 d'identificador d'interfície. Un operador sol assignar un /48 (o un /56) a cada client.

**Enllaç local.** Tota interfície IPv6 en té una, encara que no tingui adreça global. Els encaminadors no la reenvien mai fora de l'enllaç, i normalment és la que fan servir els equips com a passarel·la per defecte.

**Grups de multidifusió coneguts.**

- `FF02::1`: tots els nodes de l'enllaç (el que en IPv4 seria la difusió). L'encaminador hi envia els anuncis d'encaminador (RA, ICMPv6).
- `FF02::2`: tots els encaminadors de l'enllaç. Un Cisco s'hi uneix en executar `ipv6 unicast-routing`.

```bash
ping -6 ff02::1%enp0s3      # qui respon a l'enllaç (Linux; a Windows: ping ff02::1%12)
ping -6 ff02::2%enp0s3      # quins encaminadors hi ha
ip -6 neigh                 # taula de veïns (l'equivalent a ARP)
```

**Com obté l'adreça un equip.** Ho decideixen els indicadors del missatge RA:

| Opció | Adreça global | DNS i altres paràmetres | Servidor amb estat |
| --- | --- | --- | --- |
| 1. SLAAC | L'equip la crea amb el prefix del RA | Al mateix RA (RDNSS) | No |
| 2. SLAAC + DHCPv6 sense estat | L'equip la crea amb el prefix del RA | DHCPv6 | No |
| 3. DHCPv6 amb estat | L'assigna el servidor DHCPv6 | DHCPv6 | Sí, com DHCP en IPv4 |

En les tres opcions la passarel·la és l'adreça d'enllaç local de l'encaminador que envia el RA.

**Identificador d'interfície EUI-64.** Es parteix la MAC pel mig, s'hi insereix `FFFE` i s'inverteix el setè bit (universal/local) del primer octet:

```text
MAC        00:1A:2B:3C:4D:5E
EUI-64     021A:2BFF:FE3C:4D5E      (00 = 0000 0000 → 0000 0010 = 02)
Adreça     2001:db8:acad:1:21a:2bff:fe3c:4d5e/64
```

Per privadesa, Windows, macOS, Android i la majoria de distribucions Linux generen avui l'identificador a l'atzar (RFC 8981) en lloc d'usar la MAC.

**Provar IPv6 des de casa.** El túnel Teredo que es feia servir abans ja no és fiable. Es comprova si l'operador dona IPv6 natiu a test-ipv6.com i amb `nslookup -type=AAAA isc.org` i `ping -6 isc.org`; si no n'hi ha, la prova es fa al laboratori.

## 4. De qui és una adreça

Amb `traceroute` (Linux) o `tracert` (Windows) es veuen els salts fins a un destí. Cada adreça pública es pot consultar al registre regional que l'ha assignat: [RIPE NCC](https://apps.db.ripe.net/db-web-ui/query?searchtext=72.14.209.128) per a Europa i [ARIN (RDAP)](https://search.arin.net/rdap/?query=72.14.209.128) per a Amèrica del Nord. Així s'identifica l'operador i el sistema autònom de cada salt. Els cables submarins com [MAREA](https://es.wikipedia.org/wiki/MAREA) expliquen per on surt el trànsit des de la península cap als grans proveïdors.

## 5. Fibra i mòduls SFP

- **Multimode (OM3, OM4)**: distàncies curtes dins d'un edifici; mòduls 1000BASE-SX o 10GBASE-SR.
- **Monomode (OS2)**: distàncies llargues i accés FTTH; mòduls 1000BASE-LX/LH o 10GBASE-LR.
- Connector habitual: LC dúplex. Cal que els dos extrems tinguin el mateix tipus de mòdul i de fibra.

En encaminadors amb ports combinats (coure o SFP), com els ISR 4000, cal indicar quin medi es fa servir:

```text
Router(config)# interface GigabitEthernet0/0/0
Router(config-if)# media-type sfp
Router# show interfaces transceiver
```

Als Catalyst 2960-X i 3850 del bastidor els ports SFP són independents i no cal `media-type`.

### Al laboratori: muntar i comprovar enllaços de fibra

La fibra es treballa a la mateixa sessió que el cablejat de coure (criteris 2.1, 2.2 i 2.3). Els passos detallats són a [Fibra òptica al laboratori](fibra-optica.md):

1. **Connectoritzar per fusió** ([pràctica 1](fibra-optica.md#practica-1-fusionar-un-pigtail-sc)): pelar, netejar, tallar amb la talladora FC-200/FC-300, fusionar un *pigtail* SC amb la fusionadora KF-2000 i protegir l'empalmament. S'anota la pèrdua estimada que dona la fusionadora.
2. **Comprovar** el latiguillo o l'empalmament amb el localitzador visual i, si n'hi ha, amb el mesurador de potència.
3. **Enllaç de 100 Mbit/s** ([pràctica 2](fibra-optica.md#practica-2-enllac-de-100-mbits-amb-els-convertidors)): dos convertidors LNK-1100 units per fibra, amb un PC o un commutador a cada costat; `ping` i `iperf3` (uns 94 Mbit/s).
4. **Equip amb targeta de fibra** ([pràctica 3](fibra-optica.md#practica-3-targeta-de-fibra-gigabit-en-un-equip)): la StarTech PEX1000MMSC2 en un PC, connectada a un port SFP 1000BASE-SX d'un Catalyst; `ethtool` a Linux i `show interfaces transceiver` al commutador (uns 940 Mbit/s amb `iperf3`).

Si un enllaç de fibra no s'aixeca, l'ordre de revisió és: estàndard igual als dos extrems (SX amb SX, FX amb FX), mateix tipus de fibra, TX d'un extrem a RX de l'altre (intercanviar les dues fibres en un costat) i connectors nets.

## 6. Cablejat de coure: directe, creuat i de consola

Els connectors RJ45 segueixen la norma TIA-568 en una de les dues variants:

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

- **Directe**: els dos extrems iguals (T568B–T568B). Equip final ↔ commutador.
- **Creuat**: un extrem T568A i l'altre T568B. Abans calia entre equips del mateix tipus (commutador ↔ commutador); avui l'Auto-MDIX ho resol sol, excepte en equips antics com els Catalyst XL.
- **Consola (*rollover*)**: un extrem és l'invers de l'altre (pin 1 ↔ 8). Connecta el port de consola de l'equip Cisco amb l'ordinador, sovint amb un adaptador USB-sèrie.

Un comprovador de cables verifica la continuïtat dels 8 fils i l'ordre; un certificador (com els de Fluke Networks) mesura a més la longitud, la diafonia i si el cable compleix la categoria (Cat 6A fins a 10 Gbit/s en 100 m).

## 7. Configuració d'adaptadors de xarxa

=== "Ubuntu 26.04 (netplan)"

    ```yaml
    # /etc/netplan/50-asix.yaml
    network:
      version: 2
      ethernets:
        enp1s0:
          addresses: [192.168.150.20/24]
          routes:
            - to: default
              via: 192.168.150.254
          nameservers:
            addresses: [192.168.150.10]
    ```

    ```bash
    sudo netplan try        # aplica i torna enrere si es perd la connexió
    ip addr; ip route; resolvectl status
    ```

=== "AlmaLinux 10 (NetworkManager)"

    ```bash
    sudo nmcli con mod enp1s0 ipv4.method manual ipv4.addresses 192.168.150.21/24 \
         ipv4.gateway 192.168.150.254 ipv4.dns 192.168.150.10
    sudo nmcli con up enp1s0
    nmcli dev wifi list                       # xarxes sense fils
    sudo nmcli dev wifi connect ASIX-LAB --ask
    ```

=== "Windows 11"

    ```powershell
    New-NetIPAddress -InterfaceAlias "Ethernet" -IPAddress 192.168.150.22 -PrefixLength 24 -DefaultGateway 192.168.150.254
    Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses 192.168.150.10
    ipconfig /all
    netsh wlan show interfaces
    ```

**Comprovar la connectivitat**: `ping` a la pròpia IP, a la passarel·la, a una IP d'Internet (per exemple 1.1.1.1) i a un nom (`ping www.xtec.cat`). Si falla el darrer però no el tercer, el problema és el DNS.

<figure markdown="span">
  [![Arbre de diagnosi en cinc passos: enllaç, adreça IP, passarel·la, Internet i noms](assets/images/arbre-avaries.svg){ width="800" loading=lazy }](assets/images/arbre-avaries.svg)
  <figcaption>Cinc comprovacions, sempre en el mateix ordre.</figcaption>
</figure>

## 8. Xarxes sense fils

| Generació | Estàndard | Bandes | Velocitat teòrica màxima |
| --- | --- | --- | --- |
| Wi-Fi 4 | 802.11n | 2,4 i 5 GHz | 600 Mbit/s |
| Wi-Fi 5 | 802.11ac | 5 GHz | 3,5 Gbit/s |
| Wi-Fi 6 / 6E | 802.11ax | 2,4, 5 i 6 GHz (6E) | 9,6 Gbit/s |
| Wi-Fi 7 | 802.11be | 2,4, 5 i 6 GHz | 46 Gbit/s |
| Wi-Fi 8 \* | 802.11bn | 2,4, 5 i 6 GHz | ≈ Wi-Fi 7 (no augmenta la velocitat màxima) |

!!! warning "\* Dades provisionals"
    Wi-Fi 8 (IEEE 802.11bn, *Ultra High Reliability*) encara és un esborrany: el Draft 2.0 es va aprovar el juliol de 2026 i la ratificació de l'IEEE està prevista per al 2028, amb la certificació de la Wi-Fi Alliance cap a principis del mateix any. Les xifres poden canviar.

    A diferència de les generacions anteriors, no busca més velocitat màxima, sinó **més fiabilitat**: més rendiment amb senyal dolent, menys latència, menys pèrdua de paquets i menys consum. Per això fa servir les mateixes bandes i amplades de canal (fins a 320 MHz) que Wi-Fi 7. Ja hi ha xips i prototips basats en l'esborrany, però cap dispositiu certificat.

- **2,4 GHz**: més abast, però només 3 canals que no se solapen (1, 6 i 11) i moltes interferències.
- **5 i 6 GHz**: més canals i velocitat, menys abast i pitjor a través de parets.
- **Seguretat**: WPA3-Personal (contrasenya amb SAE) o WPA3-Enterprise (802.1X amb un servidor RADIUS, que es configura a C037). WEP i WPA-TKIP estan trencats.
- **Arquitectura**: punts d'accés autònoms, gestionats per una controladora (WLC) o, com els Aironet 1830i del laboratori, amb Mobility Express (un dels punts d'accés fa de controladora). El DIR-882 amb OpenWrt és un encaminador domèstic que fa també de punt d'accés autònom: vegeu [OpenWrt al DIR-882](openwrt-dir882.md#7-punt-dacces-wi-fi).
- Un analitzador d'espectre o una aplicació d'escaneig Wi-Fi ajuda a triar el canal menys ocupat.

## Autoavaluació

??? question "Quantes adreces útils té un /26 i quina és la màscara?"
    62 adreces útils (2⁶ − 2) i màscara 255.255.255.192.

??? question "Per què per a 31 equips no n'hi ha prou amb un /27?"
    Un /27 té 30 adreces útils (2⁵ − 2): una menys de les necessàries. Cal un /26.

??? question "Com sabem que el router de casa és darrere d'un CGNAT?"
    Si l'adreça WAN que mostra és del bloc 100.64.0.0/10 (o una privada) i no coincideix amb la IP pública que veuen les webs com ifconfig.me.

??? question "Quina adreça IPv6 té sempre una interfície, encara que no hi hagi cap router?"
    Una adreça d'enllaç local del bloc fe80::/10, que es genera sola.

??? question "Quan cal un cable creuat avui?"
    Gairebé mai: l'Auto-MDIX s'hi adapta. Només entre equips antics sense Auto-MDIX, com dos Catalyst 3500 XL.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 2a. Identifica els estàndards per a xarxes cablejades i sense fils. | 5, 6, 8 (i RA1 apartat 5) |
| 2b. Munta cables directes, creuats i de consola. | 6 |
| 2c. Utilitza comprovadors per verificar la connectivitat de diferents tipus de cables. | 6 |
| 2d\*. Utilitza el sistema d'adreçament lògic IP (IPv4 i IPv6) per assignar adreces de xarxa i màscares de subxarxa, i distingeix els rangs privats i especials. | 1, 2, 3 |
| 2e. Configura adaptadors de xarxa cablejats i sense fils sota diferents sistemes operatius. | 7 |
| 2f. Integra dispositius a xarxes cablejades i sense fils. | 7, 8 |
| 2g. Comprova la connectivitat entre diversos dispositius i adaptadors sense fils sobre diferents configuracions. | 7 |
| 2h. Utilitza aplicacions per representar el mapa físic i lògic d'una xarxa. | [Monitoratge](ra2-monitoratge.md) |
| 2i\*. Monitora la xarxa mitjançant aplicacions basades en el protocol SNMP (Zabbix) i compara SNMPv2c i SNMPv3. | [Monitoratge](ra2-monitoratge.md) |
