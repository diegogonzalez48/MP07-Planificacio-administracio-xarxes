# Laboratori

Tot el curs es treballa sobre la mateixa infraestructura: la xarxa d'una organització simulada que es construeix
pas a pas i que fan servir també els mòduls de sistemes (0374), serveis (0375), seguretat (C037),
hacking ètic (C038) i el Projecte (0379).

## Xarxa de l'aula

| Element | Valor |
| --- | --- |
| Subxarxa de l'aula | 192.168.150.0/24 |
| Passarel·la de l'aula | 192.168.150.254 |
| Commutador del docent | Catalyst 3500 XL (IOS 12.0): VLAN 201 de l'aula, VLAN 700/701 aïllades per a projectes, troncals Fa0/23–24 |
| Virtualització | Servidor SuperMicro H8DGT-HF amb Proxmox VE 9.3 (ponts vmbr0 VLAN-aware i vmbr1), IPMI en una xarxa de gestió aïllada |
| Sistemes | AlmaLinux 10.3 (imatge x86_64_v2), Ubuntu Server 26.04, Windows Server 2025, Windows 11 Pro Edu |

Cada equip treballa amb el seu propi rang dins del pla d'adreces que es dissenya a l'[RA2](ra2-integracio.md).

<figure markdown="span">
  [![Mapa de la xarxa: de l'aula, pels troncals entre commutadors, fins als servidors SuperMicro del CPD](assets/images/mapa-aula.svg){ width="800" loading=lazy }](assets/images/mapa-aula.svg)
  <figcaption>Els troncals porten les VLAN de l'aula al CPD. El pont vmbr1 no surt mai del servidor.</figcaption>
</figure>

## Equipament del bastidor

| Equip | Ús a l'MP07 |
| --- | --- |
| Commutadors Cisco Catalyst 2960 / 2960-X i 3850 | Configuració bàsica, seguretat de port, STP, EtherChannel, VLAN i SVI (A3, A5) |
| Commutadors Cisco Catalyst 2900 XL / 3500 XL (IOS 12.0, fora de suport) | Recuperació de contrasenya, actualització de l'IOS i comparativa amb equips actuals (A3) |
| Encaminadors Cisco 1841 i 1941 | Configuració bàsica, rutes estàtiques, DHCP, ACL, OSPF i NAT (A4, A6, A7) |
| MikroTik E50UG (RouterOS) | Segon fabricant per a encaminament i NAT (A6, A7) |
| D-Link DIR-882 (A1/R1) amb OpenWrt 25.12 | Tercer sistema d'encaminament, de codi obert: Wi-Fi WPA2/WPA3, VLAN amb DSA, DHCP, tallafoc per zones, NAT i syslog. Vegeu [OpenWrt al DIR-882](openwrt-dir882.md) (A2, A4, A5, A7, A8; A6 opcional) |
| Commutadors D-Link DGS-1100-05 (HW B1 i V2 A1) i DGS-1510 | Gestió web i monitoratge SNMP amb Zabbix (A8) |
| Cisco Aironet 1830i (Mobility Express), WLC 2504/3504 | Xarxa sense fils WPA2/WPA3 (A2) |
| Cisco ASA 5508-X | Demostració de tallafoc perimetral i NAT (A7) |
| Servidor SuperMicro H8DGT-HF amb Proxmox VE 9.3 | Màquines virtuals AlmaLinux 10.3, Ubuntu 26.04 (amb Zabbix 8.0 LTS) i IPFire |
| Cables de consola, crimpadores, comprovadors de cable | Muntatge i verificació de cablejat (A2) |
| Talladores de fibra FC-200 i FC-300, fusionadora KF-2000, *pigtails* i latiguillos SC | Preparació i fusió de fibres i comprovació d'enllaços. Vegeu [Fibra òptica al laboratori](fibra-optica.md) (A2) |
| Convertidors de mitjà LNK-1100 (10/100BASE-TX ↔ 100BASE-FX, multimode, 1310 nm, SC) | Enllaços de fibra de 100 Mbit/s, per parelles (A2) |
| Targetes StarTech PEX1000MMSC2 (PCIe, 1000BASE-SX, SC) | Integració d'un equip per fibra a 1 Gbit/s, amb un port SX de commutador (A2, A3) |

Els equips declarats fora de suport (2900/3500 XL, 1841, WLC 2504, Aironet 1200) es fan servir només en topologies aïllades del laboratori.

## Programari

Cisco Packet Tracer, PuTTY, screen, Tera Term, Wireshark, tcpdump, nmap, iperf3, ipcalc, mtr, Zabbix 8.0 LTS, Grafana, FRRouting, OpenWrt 25.12 (LuCI i UCI), firewalld i nftables, Python (Netmiko), expect i Git. Ampliació: GNS3 o Containerlab, Ansible, FreeRADIUS.

!!! tip "Packet Tracer"
    Es descarrega des de [NetAcad](https://www.netacad.com/) amb el compte de l'alumne. Totes les pràctiques es fan primer
    a Packet Tracer i després amb els equips reals.

!!! tip "A casa, sense equips"
    El [laboratori en un sol PC](laboratori-linux.md) munta tres encaminadors, dos commutadors i quatre PC dins d'una màquina virtual Ubuntu, amb corrector: VLAN, rutes, OSPF, IPv6, NAT, filtratge i avaries.

## Guies de laboratori del departament

Són al Moodle del mòdul.

- *Desplegament de Zabbix Appliance 7.0.32 LTS a Proxmox VE 9.3 i monitoratge SNMP de D-Link DGS-1100*: base de la pràctica de monitoratge (A8). Està escrita per a la 7.0: la part de SNMP i dels D-Link val, però la instal·lació es fa ara amb la **8.0 LTS** ([per què i com](ra2-monitoratge.md#zabbix)).
- *Manual bàsic de monitoratge d'Ubuntu i Apache amb SNMP i Zabbix*: comparativa SNMPv2c / SNMPv3 per a la pràctica de monitoratge (A8). Està escrit per a Ubuntu 22.04; cal adaptar-lo a Ubuntu 26.04.
- *Manual d'implantació de FreeRADIUS a Ubuntu 26.04*: ampliació opcional d'AAA a la gestió dels encaminadors (A4). El gruix d'802.1X es treballa a C037.
- *Manual d'ampliacions i afectacions docents de C037 i C038*: defineix què reben de l'MP07 els mòduls de ciberseguretat.

## Què fa cada mòdul sobre la mateixa xarxa

| Actiu del laboratori | Base que desplega l'MP07 | C037 (defensa) | C038 (atac i forense) |
| --- | --- | --- | --- |
| Catalyst 2900/3500 XL, 2960, 2960-X, 3850, D-Link DGS-1100/1510 | VLAN 802.1Q, STP, SSHv2, seguretat de port bàsica, SNMPv3 | DHCP snooping, DAI, IP Source Guard, BPDU Guard, VLAN de veu, aïllament dels equips fora de suport | Port mirroring (SPAN), ARP spoofing, DHCP starvation, captura de Telnet i SNMPv2c al 2900 XL |
| Cisco 1841/1941, MikroTik E50UG i DIR-882 (OpenWrt) | Encaminament estàtic i OSPF, inter-VLAN, servidor DHCP, NAT/PAT, ruta per defecte | ACL ampliades, uRPF, filtratge bogon, túnels IPsec i WireGuard | Enumeració de rutes i serveis exposats |
| Aironet 1830i, WLC 2504/3504, DIR-882 (OpenWrt) | Xarxa sense fils bàsica (Mobility Express i OpenWrt, WPA2/WPA3 personal) | WPA2/WPA3-Enterprise amb 802.1X i RADIUS, WireGuard a OpenWrt | Auditoria WEP/WPA-TKIP, Evil Twin |
| ASA 5508-X, IPFire | Perímetre i reenviament de ports bàsic | OPNsense/Suricata, mitigació DoS | Proves d'evasió del tallafoc |
| Zabbix, Grafana | SNMPv3, syslog i traps | Alertes de seguretat | Correlació d'incidents |

A més, l'MP07 comparteix amb 0374 el servidor Proxmox i l'esquema de VLAN dels ponts, i amb 0375 l'esquema d'adreces, el relay DHCP, les zones d'IPFire i els telèfons Cisco. L'estada a l'empresa (53 h) es vincula a l'administració de xarxa en un entorn real.
