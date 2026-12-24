# 4. Configuració i administració bàsica d'encaminadors

!!! abstract "Resultat d'aprenentatge"
    **RA4.** Administra les funcions bàsiques d'un encaminador (router) establint opcions de configuració per a la seva integració a la xarxa.

    Criteris d'avaluació: 4.1 informació dels LED · 4.2 mètodes d'accés · 4.3 seqüència d'arrencada · 4.4 ordres de configuració i administració bàsica · 4.5 fitxers de configuració · 4.6 rutes estàtiques · 4.7 ordres de seguiment d'incidències · 4.8 encaminador com a servidor DHCP · 4.9 capacitats de filtratge · 4.10 llistes de control d'accés.

    A la pràctica: [Guia del laboratori · RA4](../ra4-encaminadors.md).

## 4.1 Els encaminadors a la LAN i a les WAN

Un **encaminador** (*router*) és un dispositiu de capa 3 que **interconnecta xarxes diferents** i decideix per on ha d'anar cada paquet a partir de la seva **adreça IP de destinació**.

Funcions principals:

1. **Determinar el camí**: consulta la **taula d'encaminament** i tria la millor ruta cap a la xarxa de destinació.
2. **Reenviar el paquet**: el desencapsula de la trama d'entrada, decrementa el TTL (o *Hop Limit*), recalcula la suma de verificació de la capçalera IPv4 i l'encapsula en una trama nova per a la interfície de sortida (amb les adreces MAC que corresponen a aquella xarxa).
3. **Separar dominis de difusió**: no reenvia les difusions de capa 2.
4. **Altres serveis**: filtratge (ACL), NAT, DHCP, VPN, qualitat de servei.

### A la LAN i a la WAN

- A la **LAN**, l'encaminador és la **passarel·la per defecte** dels equips: tot el trànsit cap a altres xarxes passa per ell. Pot encaminar entre les diverses subxarxes o VLAN de l'organització (també ho fan els commutadors de capa 3).
- A la **WAN**, l'encaminador connecta la xarxa local amb l'operador o amb altres seus: és l'**encaminador de frontera** (*edge router*). Té interfícies WAN (Ethernet cap a la fibra de l'operador, sèrie antigament, mòdems DSL o mòbils integrats) i sovint fa NAT i de tallafoc.
- Als **encaminadors domèstics i de petita oficina** (SOHO) s'integren en un sol equip: encaminador, commutador, punt d'accés, servidor DHCP, NAT i tallafoc.

### Com es reenvia el paquet

Per a cada paquet, l'encaminador busca a la taula la ruta amb la **coincidència més llarga** (*longest prefix match*): la que coincideix amb més bits de l'adreça de destinació. Si no en troba cap ni hi ha ruta per defecte, descarta el paquet i envia un missatge ICMP *destinació inabastable* a l'origen.

Hi ha tres mecanismes de reenviament, de més lent a més ràpid: **commutació de processos** (la CPU decideix cada paquet), **commutació ràpida** (*fast switching*, amb memòria cau del primer paquet de cada flux) i **CEF** (*Cisco Express Forwarding*), que precalcula una taula de reenviament (FIB) i una taula d'adjacències. CEF és el mètode per defecte als equips actuals.

## 4.2 Components de l'encaminador

Un encaminador és un ordinador especialitzat:

| Component | Funció | Contingut |
| --- | --- | --- |
| **CPU** | Executa el sistema operatiu, els protocols d'encaminament i la gestió | — |
| **RAM** (volàtil) | Memòria de treball | Sistema operatiu en execució, *running-config*, taules d'encaminament i ARP, memòries intermèdies de paquets |
| **ROM** | Arrencada i diagnòstic | Instruccions del POST, programa d'arrencada (*bootstrap*) i ROMmon, un sistema mínim de recuperació |
| **NVRAM** | Memòria no volàtil | *startup-config* i registre de configuració |
| **Flaix** | Emmagatzematge no volàtil | Imatges del sistema operatiu (IOS), altres fitxers |
| **Interfícies** | Connexió a les xarxes | LAN (Ethernet), WAN (Ethernet, sèrie, DSL, mòbil), mòduls d'ampliació |
| **Ports de gestió** | Accés per configurar | Consola, AUX (mòdem, avui poc usat), port de gestió Ethernet dedicat |

Molts encaminadors són **modulars**: tenen ranures per afegir interfícies (per exemple, les EHWIC o NIM dels Cisco ISR). Els encaminadors d'empresa actuals també poden ser **virtuals** (una màquina virtual o un contenidor) o funcions integrades en un tallafoc.

## 4.3 Formes de connexió a l'encaminador per a la seva configuració inicial

Les mateixes que per al commutador ([bloc 3.4](3-commutadors.md#34-formes-de-connexio-al-commutador-per-a-la-seva-configuracio)):

- **Consola**: imprescindible per a la configuració inicial i per a la recuperació. Cable de consola RJ-45 o USB, 9600 8N1.
- **AUX**: port sèrie per connectar-hi un mòdem i administrar l'equip a distància per línia telefònica. Avui pràcticament en desús.
- **SSH** (i, només en laboratori, Telnet): un cop configurada una adreça IP, usuaris i claus.
- **Web** o aplicacions de gestió (per exemple, en encaminadors domèstics i SOHO).
- **Aprovisionament automàtic** (*Zero Touch Provisioning*): l'equip nou obté la configuració d'un servidor en arrencar, sense intervenció.

Si l'encaminador no té *startup-config*, en arrencar l'IOS ofereix el **diàleg de configuració inicial** (*setup mode*). Es pot respondre *no* i configurar-lo a mà.

## 4.4 Comandes per a la configuració de l'encaminador

### Configuració bàsica

Els modes i les ajudes són els mateixos que al commutador. Configuració inicial típica:

```text
Router> enable
Router# configure terminal
Router(config)# hostname R1
R1(config)# no ip domain-lookup
R1(config)# enable secret <contrasenya-privilegiada>
R1(config)# service password-encryption
R1(config)# security passwords min-length 10
R1(config)# banner motd # Accés restringit al personal autoritzat #
R1(config)# line console 0
R1(config-line)#  password <contrasenya-consola>
R1(config-line)#  login
R1(config-line)#  logging synchronous
R1(config-line)#  exec-timeout 10 0
R1(config-line)# exit
R1(config)# ip domain-name exemple.local
R1(config)# crypto key generate rsa general-keys modulus 2048
R1(config)# ip ssh version 2
R1(config)# username admin privilege 15 secret <contrasenya-admin>
R1(config)# line vty 0 4
R1(config-line)#  login local
R1(config-line)#  transport input ssh
R1(config-line)# exit
```

### Interfícies IPv4 i IPv6

A diferència dels commutadors, les interfícies dels encaminadors venen **apagades** per defecte i cal activar-les:

```text
R1(config)# ipv6 unicast-routing                     ! activa l'encaminament IPv6
R1(config)# interface gigabitethernet0/0
R1(config-if)#  description LAN d'usuaris
R1(config-if)#  ip address 192.168.10.1 255.255.255.0
R1(config-if)#  ipv6 address 2001:db8:acad:10::1/64
R1(config-if)#  ipv6 address fe80::1 link-local
R1(config-if)#  no shutdown
R1(config-if)# interface gigabitethernet0/1
R1(config-if)#  description Enllaç cap a R2
R1(config-if)#  ip address 10.0.0.1 255.255.255.252
R1(config-if)#  ipv6 address 2001:db8:acad:ff::1/64
R1(config-if)#  no shutdown
R1(config-if)# end
R1# copy running-config startup-config
```

Una interfície *loopback* és una interfície virtual que sempre està activa; es fa servir per identificar l'encaminador (gestió, identificador d'OSPF) i per a proves:

```text
R1(config)# interface loopback0
R1(config-if)#  ip address 1.1.1.1 255.255.255.255
```

### Verificació

```text
R1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     192.168.10.1    YES manual up                    up
GigabitEthernet0/1     10.0.0.1        YES manual up                    up
Loopback0              1.1.1.1         YES manual up                    up
R1# show ipv6 interface brief
R1# show interfaces gigabitethernet0/0
R1# show ip route
R1# show running-config interface gigabitethernet0/0
```

Les columnes **Status** i **Protocol** indiquen la capa 1 i la capa 2:

| Status / Protocol | Significat |
| --- | --- |
| up / up | Funciona |
| administratively down / down | Apagada amb `shutdown` |
| down / down | Sense senyal: cable, port de l'altre extrem apagat |
| up / down | Capa física bé però problema d'enllaç: encapsulament diferent, falta de *keepalives* |

## 4.5 Comandes per a l'administració de l'encaminador

### Consultes generals

| Ordre | Informació |
| --- | --- |
| `show version` | Model, versió de l'IOS, temps en marxa, memòria, llicències, registre de configuració |
| `show running-config` / `show startup-config` | Configuració actual i desada |
| `show ip interface brief` | Resum de les interfícies |
| `show ip route` / `show ipv6 route` | Taula d'encaminament |
| `show ip protocols` | Protocols d'encaminament actius |
| `show arp` / `show ipv6 neighbors` | Taula de veïns de capa 2 |
| `show cdp neighbors detail` / `show lldp neighbors` | Equips veïns |
| `show flash:` | Fitxers de la flaix |
| `show logging` | Registre del sistema |
| `show clock` / `show ntp status` | Hora (imprescindible per correlacionar registres) |

### Gestió dels fitxers de configuració (criteri 4.5)

```text
R1# copy running-config startup-config          ! desar
R1# copy startup-config running-config          ! fusiona (no substitueix) la desada amb l'actual
R1# copy running-config tftp:                    ! còpia de seguretat
R1# copy tftp: running-config                    ! restaurar (fusiona)
R1# configure replace flash:copia.cfg            ! substitueix tota la configuració (IOS recents)
R1# erase startup-config                         ! esborrar
R1# reload                                       ! reiniciar
```

Copiar una configuració a la *running-config* la **fusiona**: les ordres noves s'afegeixen o substitueixen les existents, però el que no hi apareix no s'esborra.

### Registre de configuració i recuperació de contrasenyes

El **registre de configuració** (16 bits a la NVRAM) diu a l'encaminador com ha d'arrencar. Els valors més comuns:

| Valor | Efecte |
| --- | --- |
| **0x2102** | Normal: carrega l'IOS de la flaix i la *startup-config* |
| **0x2142** | Arrenca **ignorant** la *startup-config* (recuperació de contrasenyes) |
| 0x2100 | Arrenca en ROMmon |

Procediment de recuperació de contrasenyes (amb accés físic per consola): reiniciar i interrompre l'arrencada (Pausa o Ctrl+Pausa) per entrar a ROMmon, `confreg 0x2142`, `reset`; en arrencar sense configuració, `copy startup-config running-config`, canviar les contrasenyes, `config-register 0x2102` i `copy running-config startup-config`. Per això l'accés físic als equips s'ha de protegir.

### Diagnòstic (criteri 4.7)

```text
R1# ping 192.168.20.10
R1# ping 192.168.20.10 source gigabitethernet0/0      ! des de l'adreça de la LAN
R1# traceroute 192.168.20.10
R1# show ip route 192.168.20.10                        ! quina ruta faria servir
R1# show interfaces | include line protocol|errors
R1# debug ip packet                                    ! amb molta cura en producció
R1# undebug all
```

Els símbols del `ping` de l'IOS: `!` resposta, `.` temps d'espera esgotat, `U` destinació inabastable (un encaminador ho ha notificat).

Mètode habitual: comprovar l'estat de les interfícies, l'adreçament, la taula d'encaminament a **tots** els encaminadors del camí (també la ruta de tornada), les ACL i, finalment, el servei de l'equip de destinació.

## 4.6 Configuració de l'encaminament estàtic

### La taula d'encaminament

```text
R1# show ip route
Codes: L - local, C - connected, S - static, R - RIP, O - OSPF, D - EIGRP, B - BGP
       * - candidate default
Gateway of last resort is 203.0.113.1 to network 0.0.0.0

S*    0.0.0.0/0 [1/0] via 203.0.113.1
      10.0.0.0/8 is variably subnetted, 2 subnets, 2 masks
C        10.0.0.0/30 is directly connected, GigabitEthernet0/1
L        10.0.0.1/32 is directly connected, GigabitEthernet0/1
      192.168.10.0/24 is variably subnetted, 2 subnets, 2 masks
C        192.168.10.0/24 is directly connected, GigabitEthernet0/0
L        192.168.10.1/32 is directly connected, GigabitEthernet0/0
S     192.168.20.0/24 [1/0] via 10.0.0.2
O     192.168.30.0/24 [110/2] via 10.0.0.2, 00:05:10, GigabitEthernet0/1
```

Cada ruta indica l'**origen** (codi), la **xarxa de destinació**, la **distància administrativa** i la **mètrica** entre claudàtors, el **següent salt** i la **interfície de sortida**.

- Les rutes **connectades** (C) i **locals** (L, l'adreça /32 de la mateixa interfície) apareixen soles quan una interfície té adreça i està *up/up*.
- La **distància administrativa** (AD) indica la fiabilitat de l'origen de la ruta quan n'hi ha diverses cap a la mateixa xarxa: guanya la més baixa.

| Origen | AD |
| --- | --- |
| Connectada | 0 |
| Estàtica | 1 |
| EIGRP | 90 |
| OSPF | 110 |
| IS-IS | 115 |
| RIP | 120 |
| BGP extern / intern | 20 / 200 |
| Desconeguda | 255 (no s'instal·la mai) |

- La **mètrica** compara rutes del mateix protocol: salts a RIP, cost a OSPF.

### Rutes estàtiques

Una **ruta estàtica** l'escriu l'administrador. És adequada en xarxes petites, en xarxes **terminals** (*stub*, amb una sola sortida), per a la ruta per defecte cap a l'operador i com a ruta de reserva.

| Avantatges | Inconvenients |
| --- | --- |
| Sense consum de CPU ni d'amplada de banda | No s'adapten als canvis: si un enllaç cau, cal canviar-les a mà |
| Previsibles i segures (no s'anuncien) | Feixugues i propenses a errors en xarxes grans |
| Senzilles en topologies petites | No escalen |

Sintaxi:

```text
! Cap al següent salt (cal una cerca recursiva per saber la interfície)
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.0.2
! Directament connectada (per la interfície de sortida; recomanable només en enllaços punt a punt)
R1(config)# ip route 192.168.20.0 255.255.255.0 gigabitethernet0/1
! Completament especificada (interfície i següent salt): la més precisa en xarxes Ethernet
R1(config)# ip route 192.168.20.0 255.255.255.0 gigabitethernet0/1 10.0.0.2
! Ruta per defecte (passarel·la d'últim recurs)
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1
! Ruta estàtica flotant: de reserva, amb AD més alta que la principal
R1(config)# ip route 192.168.20.0 255.255.255.0 10.0.1.2 5
! Ruta de host
R1(config)# ip route 192.168.20.10 255.255.255.255 10.0.0.2
! IPv6
R1(config)# ipv6 route 2001:db8:acad:20::/64 2001:db8:acad:ff::2
R1(config)# ipv6 route ::/0 2001:db8:acad:ff::2
```

Tipus de rutes estàtiques segons la funció:

- **Estàndard**: cap a una xarxa concreta.
- **Per defecte** (0.0.0.0/0 o ::/0): coincideix amb qualsevol destinació; es fa servir quan no hi ha cap ruta més específica.
- **Resum**: una sola ruta per a diverses xarxes contigües (vegeu CIDR al [bloc 6](6-protocols-dinamics.md#63-lencaminament-sense-classe)).
- **Flotant**: de reserva; no apareix a la taula mentre hi hagi una ruta amb millor AD.

!!! warning "La ruta de tornada"
    Cada encaminador decideix només el salt següent. Perquè una comunicació funcioni, **tots** els encaminadors del camí han de tenir ruta cap a la destinació **i** cap a l'origen. L'error més habitual en encaminament estàtic és oblidar la ruta de tornada.

## 4.7 Definició i ubicació de les llistes de control d'accés (ACLs)

### Capacitats de filtratge (criteri 4.9)

Un encaminador pot filtrar el trànsit que el travessa segons els camps de les capçaleres de capa 3 i 4: adreces IP d'origen i de destinació, protocol (TCP, UDP, ICMP…) i ports. Les **ACL** (*Access Control Lists*) són la manera de definir aquests filtres. També s'utilitzen per **seleccionar trànsit** per a altres funcions: NAT, qualitat de servei, restringir l'accés a les línies VTY, filtrar rutes.

Les ACL clàssiques són **sense estat**: miren cada paquet per separat i no saben si forma part d'una connexió ja establerta. Un tallafoc **amb estat** sí que ho sap, i per això les ACL no substitueixen un tallafoc.

### Funcionament

- Una ACL és una llista ordenada d'entrades (**ACE**), cadascuna amb una condició i una acció (`permit` o `deny`).
- Es comproven **en ordre, de dalt a baix**; la primera que coincideix s'aplica i no es miren les següents.
- Al final hi ha sempre un **`deny any` implícit**: el trànsit que no coincideix amb cap entrada es descarta. Una ACL amb només entrades `deny` ho bloqueja tot.
- S'aplica a una interfície **en un sentit**: d'entrada (*in*, abans d'encaminar) o de sortida (*out*, després d'encaminar). Com a màxim una ACL per interfície, per protocol (IPv4/IPv6) i per sentit.
- El trànsit generat pel mateix encaminador no es filtra amb les ACL de sortida.

### Màscara comodí (*wildcard*)

Indica quins bits de l'adreça s'han de comprovar: **0 = ha de coincidir**, **1 = no importa**. Per a una xarxa, és la màscara invertida (255.255.255.255 − màscara):

| Què es vol | Adreça i comodí | Abreviatura |
| --- | --- | --- |
| Un equip | 192.168.10.5 0.0.0.0 | `host 192.168.10.5` |
| Una xarxa /24 | 192.168.10.0 0.0.0.255 | — |
| Una xarxa /20 | 192.168.16.0 0.0.15.255 | — |
| Una xarxa /26 | 192.168.10.64 0.0.0.63 | — |
| Qualsevol | 0.0.0.0 255.255.255.255 | `any` |

### Tipus d'ACL

| Tipus | Què mira | Números | Ubicació recomanada |
| --- | --- | --- | --- |
| **Estàndard** | Només l'adreça IP d'origen | 1–99, 1300–1999 | **A prop de la destinació**, perquè, com que només mira l'origen, a prop de l'origen bloquejaria el trànsit cap a tot arreu |
| **Ampliada** | Origen, destinació, protocol, ports | 100–199, 2000–2699 | **A prop de l'origen**, per descartar el trànsit no desitjat com més aviat millor |

Les ACL poden ser **numerades** o **amb nom**. Les amb nom són més llegibles i permeten editar entrades concretes pel número de seqüència.

### Exemples

```text
! Estàndard amb nom: la xarxa 192.168.10.0/24 no pot arribar a la LAN 192.168.30.0/24
R2(config)# ip access-list standard BLOQ-LAN10
R2(config-std-nacl)#  deny 192.168.10.0 0.0.0.255
R2(config-std-nacl)#  permit any
R2(config)# interface gigabitethernet0/0          ! interfície de la LAN 192.168.30.0/24
R2(config-if)#  ip access-group BLOQ-LAN10 out

! Ampliada: des de la LAN 10, només web i DNS cap al servidor 192.168.20.10; la resta, lliure
R1(config)# ip access-list extended LAN10-SERVIDOR
R1(config-ext-nacl)#  10 permit tcp 192.168.10.0 0.0.0.255 host 192.168.20.10 eq 443
R1(config-ext-nacl)#  20 permit udp 192.168.10.0 0.0.0.255 host 192.168.20.10 eq 53
R1(config-ext-nacl)#  30 deny ip any host 192.168.20.10
R1(config-ext-nacl)#  40 permit ip any any
R1(config)# interface gigabitethernet0/0          ! interfície de la LAN 192.168.10.0/24
R1(config-if)#  ip access-group LAN10-SERVIDOR in

! Restringir l'accés SSH a l'encaminador
R1(config)# ip access-list standard ADMIN
R1(config-std-nacl)#  permit host 192.168.99.10
R1(config)# line vty 0 4
R1(config-line)#  access-class ADMIN in

! Editar: inserir una entrada entre la 10 i la 20
R1(config)# ip access-list extended LAN10-SERVIDOR
R1(config-ext-nacl)#  15 permit tcp 192.168.10.0 0.0.0.255 host 192.168.20.10 eq 80

! Verificar
R1# show access-lists
R1# show ip interface gigabitethernet0/0 | include access list
```

Per a IPv6 es fan servir `ipv6 access-list` (sempre amb nom i sempre ampliades) i `ipv6 traffic-filter` a la interfície. Les ACL d'IPv6 tenen entrades implícites que permeten el descobriment de veïns abans del `deny` final.

### Bones pràctiques

- Planificar-les per escrit abans de configurar-les i documentar-ne el propòsit (`remark`).
- Posar les entrades més específiques al principi.
- Provar-les en una finestra de manteniment, tenint en compte el `deny` implícit (amb accés per consola a mà si es configuren en remot).
- Revisar els comptadors de `show access-lists` per veure quines entrades s'apliquen.

## Complements per als criteris d'avaluació

### Indicadors LED (criteri 4.1)

Els LED canvien d'un model a l'altre; en un Cisco ISR de la sèrie 1900/2900 típic:

| LED | Significat |
| --- | --- |
| **SYS** | Verd fix: funcionament normal. Verd intermitent: arrencant o en ROMmon. Ambre: error del sistema |
| **ACT** | Activitat de paquets |
| **POE** | Estat de l'alimentació per Ethernet (si en té) |
| **Ports Ethernet: S (velocitat)** | Nombre d'intermitències segons la velocitat (per exemple, 1 = 10 Mbit/s, 2 = 100 Mbit/s, 3 = 1000 Mbit/s) |
| **Ports Ethernet: L (enllaç)** | Verd: enllaç actiu |
| **Consola / AUX** | Verd quan hi ha una connexió activa |

### Seqüència d'arrencada (criteri 4.3)

1. **POST** (des de la ROM): comprova el maquinari.
2. **Bootstrap** (ROM): carrega el programa d'arrencada, que llegeix el **registre de configuració**.
3. **Localitzar i carregar l'IOS**: segons les ordres `boot system` de la *startup-config* o, si no n'hi ha, la primera imatge vàlida de la flaix; si no en troba, prova per TFTP i, finalment, entra en **ROMmon**.
4. **Localitzar i carregar la configuració**: la *startup-config* de la NVRAM. Si no n'hi ha (o el registre és 0x2142), ofereix el diàleg de configuració inicial.

```text
R1# show version | include register|uptime|image
```

### L'encaminador com a servidor DHCP (criteri 4.8)

```text
R1(config)# ip dhcp excluded-address 192.168.10.1 192.168.10.20
R1(config)# ip dhcp pool LAN10
R1(dhcp-config)#  network 192.168.10.0 255.255.255.0
R1(dhcp-config)#  default-router 192.168.10.1
R1(dhcp-config)#  dns-server 192.168.20.10
R1(dhcp-config)#  domain-name exemple.local
R1(dhcp-config)#  lease 1                            ! dies
! Reserva per a una impressora (identificador de client)
R1(config)# ip dhcp pool IMPRESSORA
R1(dhcp-config)#  host 192.168.10.30 255.255.255.0
R1(dhcp-config)#  client-identifier 0100.1a2b.3c4d.5e
R1# show ip dhcp binding
R1# show ip dhcp pool
R1# show ip dhcp conflict
R1# show ip dhcp server statistics
```

- Les **exclusions** han de cobrir les adreces assignades de manera estàtica (passarel·la, servidors, impressores). Abans d'oferir una adreça, l'encaminador hi fa un *ping* per detectar conflictes.
- Si el servidor DHCP és en una altra xarxa, l'encaminador fa d'**agent de retransmissió** a la interfície de la LAN dels clients:

```text
R1(config)# interface gigabitethernet0/0
R1(config-if)#  ip helper-address 192.168.20.11
```

  Per defecte, `ip helper-address` també reenvia altres difusions UDP (DNS, TFTP, NetBIOS…), cosa que es pot limitar amb `no ip forward-protocol udp <port>`.

- Un encaminador també pot ser **client** DHCP a la interfície de l'operador: `ip address dhcp`.
- **IPv6**: l'encaminador pot oferir SLAAC (per defecte, amb `ipv6 unicast-routing`), DHCPv6 sense estat (`ipv6 nd other-config-flag` i un grup `ipv6 dhcp pool` amb el DNS) o DHCPv6 amb estat (`ipv6 nd managed-config-flag`).

## Aprofundiment

### El viatge d'un paquet entre dues xarxes

PC-A (`192.168.10.20`) envia un paquet a `192.168.30.50`, a través de R1 i R2:

| Tram | MAC origen | MAC destí | IP origen | IP destí | TTL |
| --- | --- | --- | --- | --- | --- |
| PC-A → R1 | PC-A | R1 (interfície LAN) | .10.20 | .30.50 | 64 |
| R1 → R2 | R1 (sortida) | R2 (entrada) | .10.20 | .30.50 | 63 |
| R2 → servidor | R2 (interfície LAN) | Servidor | .10.20 | .30.50 | 62 |

A cada salt, l'encaminador treu la trama, resta 1 al TTL, **torna a calcular la suma de comprovació** de la capçalera IP i construeix una trama nova. Les IP no canvien (si no hi ha NAT). Si el TTL arriba a 0, el paquet es descarta i s'avisa l'origen amb ICMP *time exceeded*: és el que aprofita `traceroute`.

### Triar la ruta: tres filtres, en aquest ordre

1. **Prefix més llarg** que coincideix amb la destinació.
2. Entre rutes al **mateix** prefix, la **distància administrativa** més baixa.
3. Entre rutes del mateix protocol, la **mètrica** més baixa.

Taula d'exemple:

```text
S*    0.0.0.0/0        [1/0]    via 203.0.113.1
O     10.40.0.0/16     [110/20] via 10.0.0.2
S     10.40.8.0/21     [1/0]    via 10.0.0.6
R     10.40.8.0/24     [120/3]  via 10.0.0.10
```

| Destinació | Coincideixen | Guanya |
| --- | --- | --- |
| 10.40.8.25 | /0, /16, /21, /24 | **/24, per RIP**, encara que la seva distància sigui la pitjor |
| 10.40.9.25 | /0, /16, /21 | /21, estàtica |
| 10.40.200.1 | /0, /16 | /16, OSPF |
| 198.51.100.9 | /0 | Ruta per defecte |

L'errada típica és comparar primer la distància administrativa. La distància decideix **quina ruta entra a la taula**; el prefix, **quina es fa servir**.

### Dues sortides a Internet

Una ruta flotant només actua si cau la **interfície**. Si l'enllaç està viu però l'operador no funciona, la ruta principal es queda. Es resol vigilant una adreça:

```text
R1(config)# ip sla 1
R1(config-ip-sla)#  icmp-echo 203.0.113.1 source-interface gigabitethernet0/1
R1(config-ip-sla-echo)#  frequency 10
R1(config)# ip sla schedule 1 life forever start-time now
R1(config)# track 1 ip sla 1 reachability
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1 track 1        ! principal, condicionada
R1(config)# ip route 0.0.0.0 0.0.0.0 198.51.100.1 10            ! reserva, distància 10
```

Quan la prova falla, la ruta principal desapareix i entra la de reserva. Vigilar només la porta de l'operador no detecta avaries més enllà; per fer-ho cal provar una adreça més llunyana, amb una ruta fixa cap a ella per la línia principal.

### ACL: pensar com l'encaminador

Una ACL es llegeix **línia per línia i s'atura a la primera coincidència**. L'ordre és part de la regla:

```text
! Incorrecte: la segona línia no s'arriba a aplicar mai
R1(config)# ip access-list extended USUARIS-IN
R1(config-ext-nacl)#  permit ip 192.168.10.0 0.0.0.255 any
R1(config-ext-nacl)#  deny tcp 192.168.10.0 0.0.0.255 host 192.168.20.5 eq 22
```

Correcció, aprofitant els números de seqüència, sense esborrar tota la llista:

```text
R1(config)# ip access-list extended USUARIS-IN
R1(config-ext-nacl)#  no 20
R1(config-ext-nacl)#  5 deny tcp 192.168.10.0 0.0.0.255 host 192.168.20.5 eq 22 log
R1# show ip access-lists USUARIS-IN
Extended IP access list USUARIS-IN
    5 deny tcp 192.168.10.0 0.0.0.255 host 192.168.20.5 eq 22 log (3 matches)
    10 permit ip 192.168.10.0 0.0.0.255 any (412 matches)
```

Els **comptadors** són la prova que una regla s'aplica. Una línia sempre a zero és inútil o està tapada per una d'anterior.

**El trànsit de tornada.** Una ACL no recorda les connexions. Si es filtra l'entrada des d'Internet, també es bloquegen les respostes. `permit tcp any any established` deixa passar els segments amb ACK o RST, però no comprova que responguin a res i no serveix per a UDP. Per a això hi ha els tallafocs **amb estat**.

**Provar sense quedar-se fora.** Abans d'aplicar una ACL en remot: `reload in 10`. Si es perd l'accés, l'equip es reinicia amb la configuració anterior; si tot va bé, `reload cancel` i es desa.

### Interpretar `ping` i `traceroute`

| A l'IOS | Significat | On mirar |
| --- | --- | --- |
| `!!!!!` | Correcte | — |
| `.!!!!` | El primer es perd mentre es resol l'ARP | Normal |
| `.....` | Sense resposta | Ruta d'anada **o de tornada**, tallafoc |
| `U.U.U` | Un encaminador diu que la destinació és inabastable | Falta la ruta en aquell encaminador, o una ACL (`!A` a `traceroute`) |
| `!.!.!` | Una sí i una no | Dos camins i un d'ells trencat |

`ping 192.168.30.1 source 192.168.10.1` prova **amb l'adreça de la LAN**. Sense `source`, surt amb la de la interfície WAN, i pot funcionar encara que els usuaris no hi arribin perquè falta la ruta de tornada.

## Exercicis resolts

??? example "1. La ruta que falta"
    R1 té la LAN 192.168.10.0/24 i R2, la 192.168.20.0/24; enllaç 10.0.0.0/30 (R1 .1, R2 .2). R1 té `ip route 192.168.20.0 255.255.255.0 10.0.0.2`. Des del PC de R1, el ping a la LAN de R2 falla. R1 sí que arriba a 192.168.20.1. Per què?

    R2 no té ruta cap a 192.168.10.0/24. Quan R1 fa ping, l'origen és 10.0.0.1, que R2 coneix perquè hi està connectat; quan el fa el PC, la resposta no sap tornar. Solució: a R2, `ip route 192.168.10.0 255.255.255.0 10.0.0.1`. **L'encaminament s'ha de configurar en els dos sentits.**

??? example "2. Escriure una ACL"
    Els convidats (192.168.50.0/24) han de tenir DNS amb 192.168.20.11 i navegar per Internet, però no arribar a cap altra xarxa interna.

    ```text
    ip access-list extended CONVIDATS-IN
     permit udp any any eq bootps
     permit udp 192.168.50.0 0.0.0.255 host 192.168.20.11 eq domain
     permit tcp 192.168.50.0 0.0.0.255 host 192.168.20.11 eq domain
     deny   ip 192.168.50.0 0.0.0.255 10.0.0.0 0.255.255.255 log
     deny   ip 192.168.50.0 0.0.0.255 172.16.0.0 0.15.255.255 log
     deny   ip 192.168.50.0 0.0.0.255 192.168.0.0 0.0.255.255 log
     permit tcp 192.168.50.0 0.0.0.255 any eq 80
     permit tcp 192.168.50.0 0.0.0.255 any eq 443
     permit udp 192.168.50.0 0.0.0.255 any eq 443
    ```

    S'aplica a l'entrada de la interfície dels convidats. L'excepció del DNS va **abans** de les negacions. UDP 443 és HTTP/3. La primera línia deixa passar el DHCP: el client encara no té adreça.

??? example "3. Màscares comodí"
    Quina línia selecciona 192.168.16.0–192.168.31.255? I només les adreces parelles de 192.168.10.0/24?

    `192.168.16.0 0.0.15.255` (un /20: 255 − 240 = 15). Les parelles: `192.168.10.0 0.0.0.254`, perquè l'únic bit que es comprova de l'últim octet és el darrer.

## Per repassar

??? question "1. Quina diferència hi ha entre la distància administrativa i la mètrica?"
    L'AD compara rutes cap a la mateixa xarxa apreses per orígens diferents (estàtica, OSPF, RIP…); la mètrica compara rutes del mateix protocol.

??? question "2. Escriu una ruta estàtica flotant cap a 172.16.0.0/16 per 10.0.1.2 que només s'instal·li si falla la ruta d'OSPF."
    `ip route 172.16.0.0 255.255.0.0 10.0.1.2 120` (qualsevol AD més gran que 110).

??? question "3. Per què una ACL estàndard es col·loca a prop de la destinació?"
    Perquè només mira l'adreça d'origen: si es posa a prop de l'origen, bloqueja el trànsit d'aquell origen cap a qualsevol destinació, no només cap a la que es volia protegir.

??? question "4. Una ACL té només aquesta línia: deny 192.168.10.0 0.0.0.255. Què passa amb la resta del trànsit?"
    També es bloqueja, pel deny any implícit del final. Cal afegir `permit any` (o `permit ip any any` en una ampliada).

??? question "5. Una interfície mostra up/down. Què vol dir?"
    Que hi ha senyal a la capa física però el protocol d'enllaç no s'ha establert (per exemple, encapsulament diferent als dos extrems d'un enllaç sèrie o manca de keepalives).

??? question "6. Per què cal ip helper-address i què fa?"
    Perquè les peticions DHCP són difusions i no travessen l'encaminador. Amb ip helper-address, l'encaminador les rep i les reenvia en unidifusió al servidor DHCP, indicant de quina xarxa venen.

??? question "7. Quin valor té el registre de configuració en funcionament normal i quin per recuperar contrasenyes?"
    0x2102 en funcionament normal; 0x2142 per arrencar sense llegir la startup-config.
