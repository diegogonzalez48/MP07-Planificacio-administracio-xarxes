# RA7 · Connexió a xarxes públiques

> **RA7.** Connecta xarxes privades a xarxes públiques identificant i aplicant diferents tecnologies.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [7. Configuració de l'accés a Internet des d'una LAN](teoria/7-acces-internet.md).

!!! abstract "A7 · Sortida a Internet: NAT, PAT i perímetre (12 h, setmanes 28–31)"
    - NAT estàtic, dinàmic, PAT i reenviament de ports a Cisco.
    - NAT i reenviament de ports amb firewalld, IPFire i OpenWrt.
    - Recerca sobre l'evolució de les tecnologies d'accés (de l'ADSL a l'FTTH i el 5G).
    - **Lliurable (Pt7):** sortida a Internet i serveis publicats de 0375.

## 1. Conceptes

NAT tradueix les adreces privades de la xarxa interna (*inside*) a adreces públiques de la interfície externa (*outside*). Les adreces de documentació 203.0.113.0/24 fan de públiques en els exemples.

| Tipus | Què fa | Ús típic |
| --- | --- | --- |
| Estàtic | Una privada ↔ una pública, sempre la mateixa | Publicar un servidor |
| Dinàmic | Les privades prenen una pública lliure d'un grup (*pool*) | Poc habitual avui |
| PAT (*overload*) | Moltes privades comparteixen una pública, distingides pel port | Sortida a Internet de qualsevol LAN |
| Reenviament de ports | Un port de la pública → un port d'una privada | Publicar un servei concret |

<figure markdown="span">
  [![Dos PC i un servidor web comparteixen una adreça pública; a sota, la taula de traducció de l'encaminador](assets/images/nat-pat.svg){ width="800" loading=lazy }](assets/images/nat-pat.svg)
  <figcaption>PAT cap a fora i reenviament de ports cap a dins, amb la mateixa adreça pública.</figcaption>
</figure>

## 2. Configuració a Cisco IOS

```text
! Marcar interfícies
R1(config)# interface GigabitEthernet0/0
R1(config-if)# ip nat inside
R1(config)# interface GigabitEthernet0/1
R1(config-if)# ip nat outside

! NAT estàtic
R1(config)# ip nat inside source static 192.168.1.2 203.0.113.10

! NAT dinàmic: qui pot sortir (ACL) i amb quines adreces (pool)
R1(config)# access-list 1 permit 192.168.1.0 0.0.0.255
R1(config)# ip nat pool POOLDIN 203.0.113.20 203.0.113.30 netmask 255.255.255.0
R1(config)# ip nat inside source list 1 pool POOLDIN

! PAT amb el pool o, més habitual, amb l'adreça de la interfície externa
R1(config)# ip nat inside source list 1 interface GigabitEthernet0/1 overload

! Reenviament de ports: web i web segura cap a 192.168.1.80
R1(config)# ip nat inside source static tcp 192.168.1.80 80 203.0.113.10 80
R1(config)# ip nat inside source static tcp 192.168.1.80 443 203.0.113.10 443

R1# show ip nat translations
R1# show ip nat statistics
R1# clear ip nat translation *
```

Per passar de dinàmic a PAT cal esborrar l'ordre anterior (`no ip nat inside source list 1 pool POOLDIN`) i buidar les traduccions actives.

## 3. NAT a Linux (firewalld)

```bash
sudo firewall-cmd --zone=external --change-interface=enp1s0 --permanent
sudo firewall-cmd --zone=internal --change-interface=enp2s0 --permanent
sudo firewall-cmd --zone=external --add-masquerade --permanent     # PAT
sudo firewall-cmd --zone=external --add-forward-port=port=443:proto=tcp:toaddr=192.168.1.80 --permanent
sudo firewall-cmd --reload
```

A RHEL i AlmaLinux 10, el reenviament entre zones es fa amb *policy sets* (vegeu la documentació de Red Hat a la bibliografia de la programació). IPFire fa el mateix des de la interfície web (zones verda i vermella), i OpenWrt amb les zones `lan` i `wan` del seu tallafoc: vegeu [OpenWrt al DIR-882](openwrt-dir882.md#6-tallafoc-per-zones-nat-i-reenviament-de-ports).

**De iptables a l'eina actual.** Els apunts antics (RHEL 4, Ubuntu 16.04) feien servir iptables. Avui Ubuntu i RHEL fan servir nftables per sota, i les ordres iptables només funcionen com a capa de compatibilitat.

| Què es vol | iptables (antic) | firewalld | ufw (Ubuntu) |
| --- | --- | --- | --- |
| Reenviar entre interfícies | `sysctl net.ipv4.ip_forward=1` | igual, persistent a `/etc/sysctl.d/` | igual; `DEFAULT_FORWARD_POLICY` a `/etc/default/ufw` |
| PAT de sortida | `-t nat -A POSTROUTING -o enp1s0 -j MASQUERADE` | `--add-masquerade` a la zona externa | regla `MASQUERADE` a `/etc/ufw/before.rules` |
| Reenviament de ports | `-t nat -A PREROUTING -i enp1s0 -p tcp --dport 80 -j DNAT --to-destination 10.0.104.2:80` | `--add-forward-port=port=80:proto=tcp:toaddr=10.0.104.2` | regla `DNAT` a `before.rules` |
| Només permetre el port 80 a un equip | `-A INPUT -p tcp --dport 80 -j ACCEPT` + política `DROP` | `--add-service=http` | `ufw allow 80/tcp`, `ufw enable` |
| Veure les regles | `iptables -L -n -v`, `iptables -t nat -L` | `firewall-cmd --list-all` | `ufw status verbose` |
| Fer-les persistents | paquet `iptables-persistent` | `--permanent` i `--reload` | ja ho són |

Des d'un altre equip, `nmap <ip>` comprova quins ports queden oberts abans i després de cada canvi.

## 4. Xarxes d'accés i WAN

- **Capa 1 de transport òptic**: SDH (estàndard mundial) i SONET (nord-americà); avui, OTN i multiplexació per longitud d'ona (CWDM, DWDM).
- **Accés de coure**: RDSI i ADSL/VDSL, en retirada.
- **Accés de fibra (FTTH)**: GPON (2,5 Gbit/s de baixada) i XGS-PON (10 Gbit/s simètrics), que ja despleguen els operadors. L'ITU-T (Study Group 15) ha definit les següents generacions, fins a 50G-PON.
- **Equipament d'operador**: OLT a la central i ONT a casa de l'abonat. MikroTik i Ubiquiti fabriquen equips que fan servir petits proveïdors.

Referències: [ITU-T SG15](https://www.itu.int/en/ITU-T/about/groups/Pages/sg15.aspx), [ITU: de 10G a 50G](https://www.itu.int/hub/2021/06/new-itu-standards-to-boost-fibre-to-the-home-from-10g-to-50g/), [G-PON (ITU)](https://www.itu.int/oth/T1D01000005/en), [DWDM (ITU)](https://www.itu.int/oth/T1D01000009/en), [Orange i XGS-PON (Bandaancha)](https://bandaancha.eu/articulos/orange-actualizara-fibra-xgs-pon-10-gbps-9785), [Ubiquiti, equipament d'operador](https://eu.store.ui.com/collections/operator-isp-infrastructure).

## 5. Túnels entre seus (ampliació)

Un túnel uneix dues xarxes privades a través d'Internet com si estiguessin connectades directament.

| Tecnologia | Capa | Característiques |
| --- | --- | --- |
| IPsec (IKEv2) | 3 | Estàndard entre encaminadors i tallafocs de fabricants diferents (Cisco, MikroTik, ASA) |
| OpenVPN *tun* | 3 | Encamina paquets IP entre xarxes diferents |
| OpenVPN *tap* | 2 | Porta trames Ethernet: les dues seus semblen la mateixa LAN |
| WireGuard | 3 | Configuració mínima, integrat al nucli de Linux, molt ràpid |

La configuració segura de VPN es treballa a C037 (2n curs).

## Autoavaluació

??? question "Quina diferència hi ha entre NAT dinàmic i PAT?"
    El NAT dinàmic dona a cada equip una IP pública lliure d'un grup; amb PAT, molts equips comparteixen una sola IP pública i es distingeixen pel port.

??? question "Has publicat un web amb reenviament del port 80. Què més cal perquè funcioni per HTTPS?"
    Reenviar també el port 443 cap al mateix servidor.

??? question "Què fa `MASQUERADE` en un Linux?"
    És el PAT de Linux: canvia l'adreça d'origen dels paquets que surten per la interfície externa per la IP d'aquesta interfície.

??? question "Per què GPON pot fer servir un sol fil per als dos sentits?"
    Perquè fa servir longituds d'ona diferents per baixar (1490 nm) i per pujar (1310 nm).

??? question "Quina diferència hi ha entre OpenVPN en mode tun i en mode tap?"
    Tun treballa a capa 3 i encamina paquets IP; tap treballa a capa 2 i porta trames Ethernet, com si les dues seus fossin la mateixa LAN.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 7a. Descriu els avantatges i inconvenients de l'ús de la traducció d'adreces de xarxa (NAT). | 1 |
| 7b. Utilitza NAT per realitzar la traducció estàtica d'adreces de xarxa. | 2 |
| 7c. Utilitza NAT per realitzar la traducció dinàmica d'adreces de xarxa. | 2 |
| 7d\*. Descriu les característiques de les tecnologies Frame Relay, RDSI i ADSL i les situa en l'evolució cap a la fibra. | 4 |
| 7e\*. Descriu les analogies i diferències entre les tecnologies «Wifi» i «Wimax», i les compara amb Wi-Fi 6/7 i 5G. | 4 i [RA2](ra2-integracio.md) |
| 7f\*. Descriu les característiques de les tecnologies UMTS i HSDPA i la seva evolució cap a 4G i 5G. | 4 |
| 7g\*. Configura NAT i reenviament de ports en un encaminador o tallafoc Linux (firewalld, IPFire, OpenWrt). | 3 |
