# MP07 · Planificació i administració de xarxes

Apunts de teoria del mòdul **MP07 (0370) Planificació i administració de xarxes** del CFGS
**Administració de Sistemes Informàtics en Xarxa (ASIX)**, perfil professional en ciberseguretat, 2n curs. Curs 2026-27.

| Camp | Valor |
| --- | --- |
| Durada | 110 h al centre (33 setmanes, unes 3,3 h/setmana) + 53 h d'estada a l'empresa |
| Equipament | Commutadors i encaminadors Cisco, D-Link, MikroTik i OpenWrt reals, i Packet Tracer |
| Sistemes | Ubuntu Server 26.04 LTS i AlmaLinux 10.3 (també com a encaminadors), Proxmox VE 9.3 |
| Referència | Cisco NetAcad CCNA: ITN, SRWE i ENSA |

## Com s'organitza

El mòdul es treballa en **aprenentatge basat en projectes**, sincronitzat amb la resta de mòduls de 2n:
tot el curs es construeix la infraestructura d'una organització simulada al [laboratori](laboratori.md).
L'MP07 en desplega la xarxa; 0374 hi posa els sistemes, 0375 els serveis, C037 l'endureix, C038 l'audita
i el Projecte (0379) ho integra.

| Trimestre | Què ha de funcionar al final |
| --- | --- |
| 1r (setmanes 1–12) | Pla d'adreces de l'organització, cablejat del bastidor i commutadors gestionats per SSH |
| 2n (setmanes 13–23) | Encaminadors, DHCP, ACL i VLAN amb encaminament entre VLAN |
| 3r (setmanes 24–33) | Interconnexió de seus amb OSPF, sortida a Internet amb NAT i monitoratge |

## Resultats d'aprenentatge i activitats

| RA | Enunciat | Activitat | Hores | Setmanes |
| --- | --- | --- | --- | --- |
| [RA1](ra1-arquitectures.md) | Reconeix l'estructura de les xarxes de dades identificant-ne els elements i els principis de funcionament. | A1. Arquitectures de xarxa i organització d'Internet | 14 | 1–4 |
| [RA2](ra2-integracio.md) | Integra ordinadors i perifèrics en xarxes cablejades i sense fils, avaluant-ne el funcionament i les prestacions. | A2. Pla d'adreces de l'organització, cablejat i xarxa sense fils | 14 | 5–8 |
| [RA3](ra3-commutadors.md) | Administra commutadors establint opcions de configuració per a la seva integració a la xarxa. | A3. Commutadors gestionats i segurs | 18 | 9–13 |
| [RA4](ra4-encaminadors.md) | Administra les funcions bàsiques d'un encaminador (router) establint opcions de configuració per a la seva integració a la xarxa. | A4. Encaminadors: rutes estàtiques, DHCP i ACL | 18 | 14–18 |
| [RA5](ra5-vlan.md) | Configura xarxes locals virtuals identificant-ne el camp d'aplicació. | A5. VLAN de l'organització i encaminament entre VLAN | 14 | 19–23 |
| [RA6](ra6-encaminament-dinamic.md) | Realitza tasques avançades d'administració de xarxa analitzant i utilitzant protocols dinàmics d'encaminament. | A6. Interconnexió de seus: VLSM, CIDR i OSPF | 16 | 24–28 |
| [RA7](ra7-xarxes-publiques.md) | Connecta xarxes privades a xarxes públiques identificant i aplicant diferents tecnologies. | A7. Sortida a Internet: NAT, PAT i perímetre | 12 | 28–31 |
| [RA2](ra2-monitoratge.md) | (criteris 2h i 2i) | A8. Monitoratge de la xarxa amb SNMPv3, syslog i Zabbix | 4 | 31–33 |

## Com s'avalua

Cada RA es qualifica de 0 a 10 i se supera amb un 5. Les activitats s'agrupen en quatre blocs que es
tanquen amb una prova individual i un qüestionari.

| Instrument | Pes dins del RA | Quan |
| --- | --- | --- |
| **Pt** · Lliurable del repte: configuració funcionant, diagrama, pla d'adreces i documentació al repositori, amb demostració | 50 % | A cada activitat |
| **Pe** · Prova individual teoricopràctica (cal un mínim de 4) | 30 % | Pe1 (A1–A2), Pe2 (A3–A4), Pe3 (A5–A6), Pe4 (A7–A8) |
| **Q** · Qüestionari a Moodle o NetAcad | 10 % | Q1 a Q4, un per bloc |
| **G** · Observació i coavaluació del treball en equip | 10 % | Contínua |

## Com fer servir aquests apunts

Els apunts tenen dues parts:

- **[Teoria del currículum](teoria/index.md)**: els continguts oficials del mòdul, amb els mateixos títols i la mateixa numeració que el currículum, explicats de manera general (amb exemples de Cisco IOS i Linux). És la referència per estudiar i preparar les proves.
- **Guia del laboratori** (les pàgines RA1–RA7 d'aquesta taula): com es fa tot això amb els equips de l'aula, activitat per activitat.


- Cada pàgina comença amb el que es fa a l'activitat i acaba amb preguntes d'**autoavaluació** i la relació
  entre cada **criteri d'avaluació** i l'apartat on es treballa.
- Les ordres de Cisco IOS es poden provar a Packet Tracer abans de fer-les a l'equip real.
- Per ampliar: els capítols de NetAcad indicats a la [bibliografia](bibliografia.md).

!!! note "Llicència i autoria"
    Material docent de Diego González (curs 2026-27), amb llicència [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Les marques són dels seus propietaris. Els textos oficials del currículum (resultats d'aprenentatge, criteris i títols dels continguts) són de la Generalitat de Catalunya.
