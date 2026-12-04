# OpenWrt al D-Link DIR-882

El D-Link DIR-882 amb OpenWrt és el tercer sistema d'encaminament del laboratori, al costat de Cisco IOS i MikroTik RouterOS. Fa d'encaminador, de commutador amb VLAN, de tallafoc amb NAT i de punt d'accés Wi-Fi alhora, amb un Linux a sota. Per això serveix per comparar com fan el mateix tres fabricants diferents.

!!! abstract "On es fa servir"
    - **A2**: punt d'accés Wi-Fi WPA2/WPA3 i comparativa amb l'Aironet 1830i.
    - **A4**: rutes estàtiques, servidor DHCP i regles de tallafoc (l'equivalent de les ACL).
    - **A5**: VLAN amb DSA i enllaç troncal cap a un Catalyst 2960.
    - **A6**: OSPF amb FRRouting, si l'espai de la memòria flaix ho permet (vegeu més avall).
    - **A7**: NAT (*masquerading*) i reenviament de ports amb zones.
    - **A8**: syslog remot i SNMP cap a Zabbix.

## 1. El maquinari

| Característica | DIR-882 (revisions A1 i R1) |
| --- | --- |
| SoC | MediaTek MT7621AT (MIPS, 2 nuclis) |
| Memòria | 128 MB DDR3, 16 MB de flaix SPI NOR |
| Wi-Fi | 2 × MediaTek MT7615N (2,4 GHz i 5 GHz, AC2600) |
| Ports | 1 WAN + 4 LAN Gigabit |
| Objectiu d'OpenWrt | `ramips/mt7621` |

OpenWrt dona suport a les dues revisions des de la versió 21.02. Abans de descarregar la imatge, mireu l'etiqueta de sota l'equip per saber si és A1 o R1: cada revisió té la seva.

!!! warning "Versió d'OpenWrt i Wi-Fi de 5 GHz"
    - Feu servir la sèrie estable **25.12**. La 24.10 ja no rep actualitzacions de seguretat des de setembre de 2026.
    - Al fòrum d'OpenWrt hi ha queixes de problemes amb el Wi-Fi de 5 GHz als equips MT7621 + MT7615N, com el DIR-882. Al laboratori, comproveu el 5 GHz abans de la pràctica i, si falla, treballeu a 2,4 GHz.

## 2. Instal·lació amb el mode de recuperació de D-Link

1. Descarregueu la imatge `factory` de la revisió correcta des del [Firmware Selector](https://firmware-selector.openwrt.org/) d'OpenWrt.
2. Connecteu l'ordinador a un port LAN amb adreça fixa 192.168.0.10/24.
3. Amb l'equip apagat, manteniu premut el botó de reset, engegueu-lo i deixeu-lo anar quan el LED d'alimentació parpellegi en taronja.
4. Obriu `http://192.168.0.1` i pugeu la imatge `factory`. Alguns navegadors moderns fallen amb aquesta pàgina; si passa, proveu-ho amb un altre navegador.
5. Quan arrenca, OpenWrt és a `192.168.1.1`, l'usuari `root` no té contrasenya i el Wi-Fi està apagat.

Les actualitzacions posteriors es fan amb la imatge `sysupgrade`, des de LuCI o amb l'ordre `sysupgrade`.

## 3. Primeres passes: contrasenya, SSH i UCI

```sh
ssh root@192.168.1.1
passwd                       # primer de tot, la contrasenya de root
uci show network             # tota la configuració de xarxa
uci show firewall
```

OpenWrt guarda la configuració a `/etc/config/` en format **UCI**. Es pot editar de tres maneres que acaben al mateix fitxer: la web **LuCI**, l'ordre `uci` o l'editor de text. Amb `uci`, els canvis no s'apliquen fins que es fa `commit` i es reinicia el servei:

```sh
uci set system.@system[0].hostname='dir882-g1'
uci commit system
service system reload
```

Per protegir l'accés de gestió, com es fa amb SSHv2 als Cisco: claus públiques a `/etc/dropbear/authorized_keys`, `uci set dropbear.@dropbear[0].PasswordAuth='off'`, i LuCI només per HTTPS i només des de la zona LAN.

!!! note "Gestor de paquets"
    A partir d'OpenWrt 25.12 els paquets s'instal·len amb `apk` (`apk update`, `apk add <paquet>`) en lloc d'`opkg`. Molts tutorials d'internet encara fan servir `opkg`.

## 4. Interfícies, ports i VLAN (DSA)

Al DIR-882, cada port físic és una interfície de Linux: `lan1` a `lan4` i `wan`. Els ports LAN s'agrupen en un pont (`br-lan`), i les VLAN es defineixen sobre aquest pont amb seccions `bridge-vlan`. És el model **DSA**, i equival a declarar ports d'accés i troncals en un Catalyst.

Exemple: `lan1` i `lan2` d'accés a la VLAN 10, `lan3` d'accés a la VLAN 20 i `lan4` troncal cap al 2960.

```sh
# /etc/config/network (fragment)
config device
    option name 'br-lan'
    option type 'bridge'
    list ports 'lan1'
    list ports 'lan2'
    list ports 'lan3'
    list ports 'lan4'

config bridge-vlan
    option device 'br-lan'
    option vlan '10'
    list ports 'lan1:u*'     # u = sense etiqueta (accés), * = PVID
    list ports 'lan2:u*'
    list ports 'lan4:t'      # t = amb etiqueta (troncal)

config bridge-vlan
    option device 'br-lan'
    option vlan '20'
    list ports 'lan3:u*'
    list ports 'lan4:t'

config interface 'vlan10'
    option device 'br-lan.10'
    option proto 'static'
    option ipaddr '10.10.10.1'
    option netmask '255.255.255.0'

config interface 'vlan20'
    option device 'br-lan.20'
    option proto 'static'
    option ipaddr '10.10.20.1'
    option netmask '255.255.255.0'
```

Les interfícies `br-lan.10` i `br-lan.20` fan el mateix paper que les SVI d'un commutador de nivell 3: l'OpenWrt encamina entre les dues VLAN si el tallafoc ho permet. Al costat del Catalyst, el port connectat a `lan4` es configura amb `switchport mode trunk` i `switchport trunk allowed vlan 10,20`.

Comprovació: `bridge vlan show`, `ip -br addr` i `ip route`.

## 5. DHCP i rutes estàtiques

El servidor DHCP i el DNS local són de **dnsmasq**. Cada interfície té la seva secció a `/etc/config/dhcp`:

```sh
uci set dhcp.vlan10=dhcp
uci set dhcp.vlan10.interface='vlan10'
uci set dhcp.vlan10.start='100'
uci set dhcp.vlan10.limit='50'
uci set dhcp.vlan10.leasetime='12h'
uci commit dhcp && service dnsmasq restart
```

Una ruta estàtica, l'equivalent d'`ip route 192.168.40.0 255.255.255.0 10.0.0.2` a IOS:

```sh
uci add network route
uci set network.@route[-1].interface='wan'
uci set network.@route[-1].target='192.168.40.0/24'
uci set network.@route[-1].gateway='10.0.0.2'
uci commit network && service network reload
```

## 6. Tallafoc per zones, NAT i reenviament de ports

El tallafoc d'OpenWrt (**fw4**, sobre nftables) treballa per **zones**, com firewalld o IPFire. Cada interfície pertany a una zona, i les regles diuen què pot passar d'una zona a una altra. Per defecte hi ha dues zones:

| Zona | Interfícies | Entrada | Reenviament | NAT |
| --- | --- | --- | --- | --- |
| `lan` | `lan` (o les VLAN) | Acceptar | Acceptar | No |
| `wan` | `wan`, `wan6` | Rebutjar | Rebutjar | Sí (*masquerading*) |

El reenviament de `lan` a `wan` amb *masquerading* és el PAT que a Cisco es fa amb `ip nat inside source list 1 interface g0/0 overload`.

Per separar la VLAN 20 de la 10, se li crea una zona pròpia que pot sortir a internet però no pot entrar a la VLAN 10:

```sh
uci add firewall zone
uci set firewall.@zone[-1].name='convidats'
uci set firewall.@zone[-1].network='vlan20'
uci set firewall.@zone[-1].input='REJECT'
uci set firewall.@zone[-1].output='ACCEPT'
uci set firewall.@zone[-1].forward='REJECT'
uci add firewall forwarding
uci set firewall.@forwarding[-1].src='convidats'
uci set firewall.@forwarding[-1].dest='wan'
uci commit firewall && service firewall restart
```

Els clients de la zona `convidats` necessiten DHCP i DNS de l'encaminador; cal una regla que accepti l'entrada als ports UDP 53 i 67 des d'aquesta zona.

Un reenviament de ports (DNAT) cap a un servidor web intern:

```sh
uci add firewall redirect
uci set firewall.@redirect[-1].name='web-intern'
uci set firewall.@redirect[-1].src='wan'
uci set firewall.@redirect[-1].src_dport='8080'
uci set firewall.@redirect[-1].dest='lan'
uci set firewall.@redirect[-1].dest_ip='10.10.10.20'
uci set firewall.@redirect[-1].dest_port='80'
uci set firewall.@redirect[-1].proto='tcp'
uci commit firewall && service firewall restart
```

Comprovació: `nft list ruleset` mostra les regles que ha generat fw4.

## 7. Punt d'accés Wi-Fi

```sh
uci set wireless.radio0.country='ES'
uci set wireless.radio0.disabled='0'
uci set wireless.default_radio0.ssid='ASIX-G1'
uci set wireless.default_radio0.encryption='sae-mixed'   # WPA2/WPA3 personal
uci set wireless.default_radio0.key='<contrasenya llarga>'
uci set wireless.default_radio0.network='vlan10'
uci commit wireless && wifi reload
```

Cada ràdio té un nom (`radio0`, `radio1`): `uci show wireless` diu quina és la de 2,4 GHz i quina la de 5 GHz. El país s'ha de posar sempre, perquè decideix quins canals i quina potència es poden fer servir. Amb `iw dev` i `iw dev <interfície> station dump` es veuen les interfícies i els clients connectats.

WPA2/WPA3-Enterprise amb 802.1X i RADIUS es treballa a C037 i necessita el paquet `wpad` complet en lloc de `wpad-basic`.

## 8. OSPF amb FRRouting (A6)

OpenWrt té FRRouting als paquets, el mateix que es fa servir a Linux a l'[RA6](ra6-encaminament-dinamic.md):

```sh
apk update
apk add frr frr-zebra frr-ospfd frr-vtysh
```

Amb 16 MB de flaix l'espai és just. Abans d'instal·lar, mireu l'espai lliure amb `df -h /overlay`. Si no hi cap, una alternativa més lleugera és `bird2`, o bé fer la pràctica d'OSPF amb la part Cisco/MikroTik/Linux i deixar l'OpenWrt amb rutes estàtiques.

Un cop instal·lat, s'activen `zebra` i `ospfd` a `/etc/frr/daemons`, i la configuració amb `vtysh` és pràcticament la mateixa que a IOS:

```text
router ospf
 ospf router-id 4.4.4.4
 network 10.10.10.0/24 area 0
 network 10.0.0.0/30 area 0
```

Cal obrir el protocol OSPF (protocol IP 89) al tallafoc de la zona on hi ha els veïns.

## 9. Gestió: syslog i SNMP (A8)

Enviar el registre al servidor syslog del laboratori:

```sh
uci set system.@system[0].log_ip='192.168.150.20'
uci set system.@system[0].log_proto='udp'
uci commit system && service log restart
```

Per a SNMP, s'instal·la `snmpd` i, com als altres equips, es fa servir SNMPv3 amb autenticació i xifratge, no SNMPv2c amb comunitat `public`.

## 10. Comparativa ràpida

| Tasca | Cisco IOS | MikroTik RouterOS | OpenWrt |
| --- | --- | --- | --- |
| Desar la configuració | `copy run start` | Automàtic | `uci commit` |
| Ruta estàtica | `ip route` | `/ip route add` | `config route` (UCI) |
| Servidor DHCP | `ip dhcp pool` | `/ip dhcp-server` | dnsmasq (`/etc/config/dhcp`) |
| VLAN | `switchport` / subinterfícies | `/interface vlan`, *bridge VLAN filtering* | DSA `bridge-vlan` |
| Filtratge | ACL | `/ip firewall filter` | Zones i regles fw4 (nftables) |
| NAT/PAT | `ip nat inside source ... overload` | `/ip firewall nat` *masquerade* | *Masquerading* a la zona `wan` |
| OSPF | `router ospf` | `/routing ospf` | FRRouting o BIRD (paquet) |

## Documentació

- [OpenWrt: pàgina del DIR-882 a la taula de maquinari](https://openwrt.org/toh/d-link/dir-882_a1)
- [OpenWrt 25.12: notes de la versió](https://openwrt.org/releases/25.12/start)
- [Guia d'usuari: DSA](https://openwrt.org/docs/guide-user/network/dsa/start)
- [Guia d'usuari: tallafoc](https://openwrt.org/docs/guide-user/firewall/firewall_configuration)
- [Guia d'usuari: Wi-Fi](https://openwrt.org/docs/guide-user/network/wifi/basic)
