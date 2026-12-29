# RA2 · Gestió i monitoratge de la xarxa

> **RA2.** Integra ordinadors i perifèrics en xarxes cablejades i sense fils, avaluant-ne el funcionament i les prestacions (criteris 2h i 2i).


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [2. Integració d'elements en una xarxa (SNMP)](teoria/2-integracio-elements.md#monitoratge-amb-snmp-criteri-29).

!!! abstract "A8 · Monitoratge de la xarxa amb SNMPv3, syslog i Zabbix (4 h, setmanes 31–33)"
    - Zabbix a Proxmox amb SNMPv3 (v2c només als D-Link que no admeten v3).
    - Syslog, traps i alertes de caiguda d'enllaç.
    - **Lliurable (Pt8):** monitoratge de la xarxa del projecte.

## 1. Mapa físic i lògic de la xarxa

- **Mapa físic**: on és cada equip i com està cablejat (armari, port del commutador, presa de paret). Es fa amb draw.io o Packet Tracer i s'actualitza amb CDP/LLDP.
- **Mapa lògic**: VLAN, subxarxes, encaminadors i fluxos. És el diagrama que acompanya el pla d'adreces al repositori del projecte.
- Zabbix pot dibuixar mapes amb l'estat de cada equip en temps real, i NetBox serveix com a inventari i font de veritat de les adreces (IPAM).

## 2. Descobriment de veïns: CDP i LLDP

CDP és propietari de Cisco i ve activat per defecte; LLDP (IEEE 802.1AB) és l'estàndard que entenen D-Link, MikroTik i Linux. Per seguretat, es desactiven als ports que donen a usuaris.

```text
R1# show cdp neighbors detail
R1(config)# lldp run
R1# show lldp neighbors
R1(config-if)# no cdp enable      ! en un port d'usuari
```

## 3. Sincronització horària: NTP

Sense hora correcta, els registres de diferents equips no es poden comparar ni correlacionar. NTP fa servir UDP 123. Un equip sense font externa pot fer de referència amb `ntp master`; la resta s'hi sincronitzen.

```text
! R1: referència del laboratori
R1# clock set 19:30:00 4 December 2026
R1(config)# ntp master 3
R1(config)# ntp authentication-key 1 md5 ClauNTP
R1(config)# ntp trusted-key 1
R1(config)# ntp authenticate

! R2: client
R2(config)# ntp authentication-key 1 md5 ClauNTP
R2(config)# ntp trusted-key 1
R2(config)# ntp authenticate
R2(config)# ntp server 192.168.4.1 key 1
R2(config)# ntp update-calendar
R2# show ntp associations
R2# show ntp status              ! Clock is synchronized, stratum 4
```

Els apunts de 2021 no incloen `ntp trusted-key`, sense el qual l'autenticació no funciona. A Linux, el client i servidor NTP habitual és `chrony`.

## 4. Registres: syslog

Syslog envia els missatges a un servidor central per UDP 514. Cada missatge té un nivell de gravetat:

| Nivell | Nom | Exemple |
| --- | --- | --- |
| 0 | emergencies | Sistema inutilitzable |
| 1 | alerts | Cal actuar immediatament |
| 2 | critical | Error de maquinari |
| 3 | errors | Interfície caiguda (`%LINK-3-UPDOWN`) |
| 4 | warnings | Advertències |
| 5 | notifications | Canvi de configuració (`%SYS-5-CONFIG_I`) |
| 6 | informational | Coincidències d'ACL |
| 7 | debugging | Sortida de `debug` |

```text
R1(config)# service timestamps log datetime msec
R1(config)# logging host 10.0.100.3
R1(config)# logging trap informational   ! envia del nivell 0 al 6
R1(config)# logging on
R1# show logging
```

El receptor pot ser `rsyslog` (Linux), Zabbix, Splunk o Graylog.

## 5. SNMP

Un **gestor** (Zabbix) consulta els **agents** dels equips. Cada dada té un identificador numèric (**OID**) dins d'un arbre descrit per les **MIB**. L'agent també pot enviar avisos sense que se li demanin (**traps**, UDP 162). Les consultes van per UDP 161.

| Versió | Autenticació | Xifratge | Ús |
| --- | --- | --- | --- |
| v1 / v2c | Cadena de comunitat en text clar | No | Equips antics (D-Link DGS-1100-05 B1), proves |
| v3 | Usuari amb HMAC-SHA | AES | Qualsevol desplegament real |

**Consultes des de Linux (Ubuntu 26.04)**

```bash
sudo apt install snmp snmpd snmp-mibs-downloader   # el darrer és al repositori multiverse
sudo download-mibs
sudo sed -i 's/^mibs :/#mibs :/' /etc/snmp/snmp.conf   # carregar les MIB descarregades

snmpget  -v2c -c asix_ro 127.0.0.1 SNMPv2-MIB::sysName.0           # .1.3.6.1.2.1.1.5.0
snmpget  -v2c -c asix_ro 127.0.0.1 UCD-SNMP-MIB::memAvailReal.0    # RAM lliure
snmpget  -v2c -c asix_ro 127.0.0.1 UCD-SNMP-MIB::laLoad.3          # càrrega 15 min
snmpwalk -v2c -c asix_ro 127.0.0.1 IF-MIB::ifDescr                 # interfícies
snmpwalk -v2c -c asix_ro 127.0.0.1 IF-MIB::ifHCInOctets            # bytes rebuts (64 bits)
snmpwalk -v2c -c asix_ro 127.0.0.1 IP-MIB::ipNetToPhysicalPhysAddress   # taula ARP
snmptranslate .1.3.6.1.4.1.2021.10.1.3.3                           # OID → nom
```

Cal fer servir els comptadors de 64 bits (`ifHCInOctets`): el de 32 bits (`ifInOctets`) torna a zero cada 34 segons en un enllaç Gigabit a ple rendiment. Per a `dskAvail` cal declarar el disc amb la directiva `disk /` a `snmpd.conf`.

**SNMPv3 i traps a Cisco IOS**

```text
R1(config)# snmp-server group GESTIO v3 priv
R1(config)# snmp-server user zabbix GESTIO v3 auth sha ClauAuth2026 priv aes 128 ClauPriv2026
R1(config)# snmp-server enable traps
R1(config)# snmp-server host 192.168.150.200 version 3 priv zabbix
! Només si l'equip no admet v3: comunitat de lectura limitada per ACL
R1(config)# access-list 10 permit host 192.168.150.200
R1(config)# snmp-server community asix_ro RO 10
```

Mai la comunitat `public`. A Linux, `snmptrapd` rep traps per a proves.

## 6. Fluxos: NetFlow i IPFIX

SNMP diu quant trànsit passa per una interfície; NetFlow diu **qui parla amb qui**. Un flux és una seqüència unidireccional de paquets que comparteixen set camps: interfície d'entrada, IP d'origen i de destí, protocol, ports d'origen i de destí i tipus de servei.

| Versió | Característiques |
| --- | --- |
| NetFlow v5 | Format fix, només IPv4 |
| NetFlow v9 | Basat en plantilles; IPv6 i MPLS ([RFC 3954](https://datatracker.ietf.org/doc/html/rfc3954.html)) |
| IPFIX («v10») | Estàndard de l'IETF derivat de v9 ([RFC 7011](https://datatracker.ietf.org/doc/html/rfc7011)) |

**Flexible NetFlow a Cisco IOS** (1941, ISR 4000, Catalyst 3850):

```text
R1(config)# flow record REGISTRE
R1(config-flow-record)# match ipv4 source address
R1(config-flow-record)# match ipv4 destination address
R1(config-flow-record)# match ipv4 protocol
R1(config-flow-record)# match transport source-port
R1(config-flow-record)# match transport destination-port
R1(config-flow-record)# match ipv4 tos
R1(config-flow-record)# match interface input
R1(config-flow-record)# collect interface output
R1(config-flow-record)# collect counter bytes
R1(config-flow-record)# collect counter packets
R1(config-flow-record)# collect timestamp sys-uptime first
R1(config-flow-record)# collect timestamp sys-uptime last

R1(config)# flow exporter EXPORTADOR
R1(config-flow-exporter)# destination 10.0.100.253
R1(config-flow-exporter)# source GigabitEthernet0/0.10
R1(config-flow-exporter)# transport udp 2055
R1(config-flow-exporter)# export-protocol netflow-v9        ! o: ipfix
R1(config-flow-exporter)# template data timeout 60

R1(config)# flow monitor MONITOR
R1(config-flow-monitor)# record REGISTRE
R1(config-flow-monitor)# exporter EXPORTADOR
R1(config-flow-monitor)# cache timeout active 60
R1(config-flow-monitor)# cache timeout inactive 15

R1(config)# interface GigabitEthernet0/0.10
R1(config-if)# ip flow monitor MONITOR input
R1(config-if)# ip flow monitor MONITOR output
R1# show flow monitor MONITOR cache
```

Col·lectors: `nfdump`/`nfcapd` i ntopng (lliures), Elastic, Splunk o el *Real-Time NetFlow Analyzer* gratuït de SolarWinds.

!!! tip "Del flux al paquet: Trànsit segur"
    Material opcional. NetFlow diu qui parla amb qui; una captura diu què ha passat. La [L2](https://diegogonzalez48.github.io/Transit-Segur/l2-filtres/) ensenya a resumir i filtrar amb Wireshark i `tshark`, i la [L3](https://diegogonzalez48.github.io/Transit-Segur/l3-no-va/), a distingir una xarxa lenta d'un servidor lent.

## 7. Mesures actives i passives

- **Actives** (generen trànsit): `ping`, `traceroute`, `mtr` i `iperf3` per mesurar el rendiment real d'un enllaç (`iperf3 -s` en un extrem, `iperf3 -c <ip>` a l'altre).
- **Passives** (observen el trànsit existent): Wireshark i tcpdump, SNMP, NetFlow/IPFIX, RMON, i còpia de ports (SPAN) o TAP de xarxa.

## 8. Plataformes de monitoratge i gestió d'incidències (ampliació)

La cadena completa és: els equips envien dades (SNMP, syslog, NetFlow) → una plataforma les recull i detecta problemes → avisa els tècnics i obre un tiquet. A l'A8 es fa la primera baula amb Zabbix; la resta és ampliació i es reprèn a C037 i a 0379.

### Zabbix

- **Versió del laboratori**: **Zabbix 8.0 LTS** (8.0.1, desembre de 2026), amb suport complet fins al 30/11/2029. És la mateixa que fa servir C037. S'instal·la en una màquina virtual Ubuntu 26.04 a Proxmox, seguint la [L1 de Monitoratge segur](https://diegogonzalez48.github.io/Monitoratge-Segur/l01-installa/); per als commutadors i encaminadors, la [L3, SNMPv3](https://diegogonzalez48.github.io/Monitoratge-Segur/l03-snmp/).
- **Conceptes**: *host* (equip vigilat), *template* (conjunt d'ítems; per exemple, la plantilla D-Link DGS-1100 o *Cisco IOS by SNMP*), *item* (una dada, com un OID), *trigger* (condició que genera un problema, per exemple una interfície caiguda), *action* (què fer quan salta un trigger) i *media type* (per on s'avisa).
- **Si ve d'una 7.0**: la 8.0 demana PHP 8.2 i PostgreSQL 15, MySQL 8.4 o MariaDB 10.11 com a mínim. Còpia de la base de dades abans, i prova la restauració.
- Credencials inicials del web: `Admin`/`zabbix`. **Es canvien abans de posar-la a la xarxa.**

!!! warning "La imatge .qcow2 de Zabbix 8.0 pot no arrencar al SuperMicro"
    La *Zabbix Appliance* 8.0 es basa en un derivat de RHEL 10, que demana un processador **x86-64-v3**. El servidor del laboratori és anterior (per això hi fem servir AlmaLinux `x86_64_v2`). Comprova-ho a Proxmox amb `grep -c avx2 /proc/cpuinfo`: si surt 0, no la facis servir. A més, Zabbix la dona per a proves, no per a producció, i ve amb el port SSH obert i `root`/`zabbix`. Ubuntu 26.04 no té aquest problema.

### Grafana amb el connector de Zabbix

Grafana fa quadres de comandament amb les dades de Zabbix (o de Splunk, Prometheus…).

```bash
# Ubuntu 26.04: repositori oficial de Grafana (vegeu grafana.com/docs) i després
sudo apt install grafana
sudo systemctl enable --now grafana-server       # web a http://IP:3000, admin/admin la primera vegada
sudo grafana-cli plugins install alexanderzobnin-zabbix-app
sudo systemctl restart grafana-server
```

A *Plugins* s'activa *Zabbix*, i a *Data sources* s'afegeix Zabbix amb l'URL de l'API (`http://IP-zabbix/api_jsonrpc.php`) i un usuari o *token* d'API. Després es poden importar els quadres de comandament que porta el connector.

### Splunk

Plataforma comercial d'anàlisi de registres. La llicència **Splunk Free** permet indexar fins a 500 MB al dia sense caducitat, en una sola instància i amb un únic usuari administrador; en instal·lar Splunk Enterprise comença amb una prova de 60 dies i després es passa a Free des de *Settings → Licensing*.

- **Syslog**: entrada de dades UDP 514 (o Splunk Connect for Syslog en desplegaments grans).
- **NetFlow/IPFIX**: Splunk Stream.
- L'antic *SNMP Modular Input* dels apunts de 2021 necessitava una clau de prova de 14 dies; per a traps és més senzill rebre-les amb `snmptrapd` o directament a Zabbix.

### Avisos per Telegram

Zabbix porta un *media type* de Telegram integrat. No cal cap compte especial:

1. Crear un bot amb @BotFather a Telegram i copiar-ne el *token*.
2. Crear un grup de tècnics, afegir-hi el bot i obtenir l'identificador del grup (*chat ID*).
3. A Zabbix: *Alerts → Media types → Telegram*, posar-hi el *token*; a l'usuari, afegir el *media* amb el *chat ID*.
4. Crear o activar una *action* amb la condició de gravetat del trigger.

### Tiquets a Redmine

Redmine és un gestor de tiquets lliure. La guia del departament el desplega com a contenidor LXC de TurnKey Linux a Proxmox. Zabbix porta un *media type* de Redmine (webhook) que obre un tiquet quan salta un problema i l'actualitza quan es resol; la guia hi afegeix un escalat si el problema dura més de 60 segons.

1. A Redmine: activar l'API REST, crear el projecte i obtenir la clau d'API de l'usuari que reportarà.
2. A Zabbix: configurar el *media type* Redmine (URL, clau d'API, projecte i tracker) i assignar-lo a un usuari.
3. Crear una *action* amb condició de trigger i provar-la amb un enllaç caigut.

Això connecta amb la gestió d'incidències d'ITIL: cada problema detectat queda registrat, assignat i tancat amb traçabilitat.

## Autoavaluació

??? question "Per què cal SNMPv3 en lloc de v2c?"
    Perquè v2c envia la comunitat i les dades en text clar; v3 autentica cada missatge (SHA) i el xifra (AES).

??? question "Quin comptador d'interfície faries servir en un enllaç Gigabit i per què?"
    ifHCInOctets (64 bits): el de 32 bits torna a zero cada 34 segons a ple rendiment.

??? question "Quin nivell de syslog és més greu, el 3 o el 6?"
    El 3 (errors). Com més baix el número, més greu.

??? question "Què aporta NetFlow que SNMP no dona?"
    Qui parla amb qui: origen, destí, ports i protocol de cada flux, no només el volum total d'una interfície.

??? question "Per què és important que tots els equips tinguin l'hora sincronitzada?"
    Per poder comparar i correlacionar els registres de diferents equips quan s'investiga una incidència.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 2h. Utilitza aplicacions per representar el mapa físic i lògic d'una xarxa. | 1, 2 |
| 2i\*. Monitora la xarxa mitjançant aplicacions basades en el protocol SNMP (Zabbix) i compara SNMPv2c i SNMPv3. | 5, 8 |
