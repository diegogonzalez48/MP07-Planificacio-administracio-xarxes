# Teoria del currículum

Aquesta secció desenvolupa els **continguts oficials** del mòdul 0370 *Planificació i administració de xarxes* (currículum del CFGS ASIX, perfil professional en ciberseguretat). Hi trobareu els mateixos títols i la mateixa numeració que el currículum, explicats de manera general i independent de l'equipament.

- **Teoria del currículum** (aquesta secció): conceptes, estàndards i protocols, amb exemples de sintaxi de Cisco IOS (la referència de la certificació CCNA) i de Linux. Serveix per estudiar i per preparar les proves.
- **Guia del laboratori** (secció següent del menú): com es fa tot això amb els equips i el programari de l'aula, activitat per activitat.

Cada pàgina comença indicant el resultat d'aprenentatge (RA) que treballa i, al final, té un apartat de **complements** per als criteris d'avaluació que el currículum demana però que no apareixen a la llista de continguts (per exemple, STP, OSPF o SNMP), un **aprofundiment** amb casos i captures reals, **exercicis resolts** i unes preguntes per repassar.

| Bloc de continguts | Resultat d'aprenentatge |
| --- | --- |
| [1. Caracterització de xarxes](1-caracteritzacio-xarxes.md) | RA1. Reconeix l'estructura de les xarxes de dades identificant-ne els elements i els principis de funcionament. |
| [2. Integració d'elements en una xarxa](2-integracio-elements.md) | RA2. Integra ordinadors i perifèrics en xarxes cablejades i sense fils, avaluant-ne el funcionament i les prestacions. |
| [3. Configuració i administració de commutadors](3-commutadors.md) | RA3. Administra commutadors establint opcions de configuració per a la seva integració a la xarxa. |
| [4. Configuració i administració bàsica d'encaminadors](4-encaminadors.md) | RA4. Administra les funcions bàsiques d'un encaminador (router) establint opcions de configuració per a la seva integració a la xarxa. |
| [5. Configuració de xarxes virtuals](5-xarxes-virtuals.md) | RA5. Configura xarxes locals virtuals identificant-ne el camp d'aplicació. |
| [6. Configuració i administració de protocols dinàmics](6-protocols-dinamics.md) | RA6. Realitza tasques avançades d'administració de xarxa analitzant i utilitzant protocols dinàmics d'encaminament. |
| [7. Configuració de l'accés a Internet des d'una LAN](7-acces-internet.md) | RA7. Connecta xarxes privades a xarxes públiques identificant i aplicant diferents tecnologies. |

!!! note "Sobre els títols"
    Els títols reprodueixen els del currículum. Només s'han corregit errates evidents del text oficial (un número repetit al 1.4 i un punt doble al 7.1); al 6.4, el currículum escriu «VLM», que correspon al que habitualment s'anomena **VLSM** (*Variable Length Subnet Mask*).

## Convencions

- Les ordres de Cisco IOS es mostren amb l'indicador del mode on s'escriuen: `R1>` (EXEC d'usuari), `R1#` (EXEC privilegiat), `R1(config)#` (configuració global), `R1(config-if)#` (interfície).
- Les ordres de Linux es mostren amb `$` (usuari) o `#` (root).
- Les adreces dels exemples són de documentació o privades (192.0.2.0/24, 198.51.100.0/24, 203.0.113.0/24, 2001:db8::/32, RFC 1918), per no coincidir mai amb adreces reals.
