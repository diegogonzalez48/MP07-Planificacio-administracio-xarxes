# RA5 · Xarxes locals virtuals

> **RA5.** Configura xarxes locals virtuals identificant-ne el camp d'aplicació.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [5. Configuració de xarxes virtuals](teoria/5-xarxes-virtuals.md).

!!! abstract "A5 · VLAN de l'organització i encaminament entre VLAN (14 h, setmanes 19–23)"
    - VLAN de gestió, servidors, usuaris i veu; troncals 802.1Q.
    - Router-on-a-stick al Cisco 1941 i SVI al Catalyst 3850; VTPv3.
    - Les mateixes VLAN en un DIR-882 amb OpenWrt (DSA), amb troncal cap al 2960.
    - Diagnòstic d'incidències provocades pel docent.
    - **Lliurable (Pt5):** xarxa segmentada on 0374 hi posa el domini AD i 0375 els serveis.

## 1. Per què VLAN i disseny en tres capes

Una VLAN és un domini de difusió separat dins dels mateixos commutadors. Permet:

- **Seguretat**: els equips de VLAN diferents no es veuen si no és a través d'un encaminador, on s'hi poden posar ACL.
- **Rendiment**: les difusions queden dins de cada VLAN.
- **Flexibilitat**: un equip canvia de xarxa canviant la configuració del port, sense moure cables.

Al projecte, el pla d'adreces de l'A2 es converteix en VLAN: gestió (99), servidors, usuaris, veu i una VLAN d'aparcament sense ús per als ports lliures i com a nativa dels troncals.

En xarxes grans es dissenya en **tres capes**: accés (on es connecten els equips), distribució (on s'encaminen les VLAN i s'apliquen polítiques) i nucli (transport ràpid entre edificis o seus). En xarxes petites, distribució i nucli es fusionen (*collapsed core*).

## 2. Ports d'accés i troncals

Un port d'accés pertany a una sola VLAN i envia les trames sense etiquetar. Un troncal porta diverses VLAN i marca cada trama amb l'etiqueta IEEE 802.1Q (*dot1q*), excepte les de la VLAN nativa.

```text
SW1(config)# vlan 10
SW1(config-vlan)# name USUARIS
SW1(config)# vlan 999
SW1(config-vlan)# name NATIVA-SENSE-US
SW1(config)# interface FastEthernet0/1
SW1(config-if)# switchport mode access
SW1(config-if)# switchport access vlan 10
SW1(config)# interface GigabitEthernet0/1
SW1(config-if)# switchport trunk encapsulation dot1q   ! només als models que també admeten ISL
SW1(config-if)# switchport mode trunk
SW1(config-if)# switchport trunk native vlan 999         ! una VLAN sense cap equip
SW1(config-if)# switchport trunk allowed vlan 10,20,99
SW1# show vlan brief
SW1# show interfaces trunk
SW1# show interfaces GigabitEthernet0/1 switchport
```

Els apunts de 2021 mostraven un Catalyst 3524 XL amb el troncal en ISL, el protocol propietari de Cisco. ISL ja no existeix als equips actuals: els Catalyst 2960-X i 3850 només fan 802.1Q. **La VLAN nativa ha de coincidir als dos extrems** (CDP avisa si no és així) i, per seguretat, no ha de ser la VLAN 1.

<figure markdown="span">
  [![Esquema de dos commutadors units per un troncal i un encaminador amb una subinterfície per a cada VLAN](assets/images/vlan-troncals.svg){ width="800" loading=lazy }](assets/images/vlan-troncals.svg)
  <figcaption>Mateixa VLAN: pel troncal. VLAN diferents: sempre per l'encaminador.</figcaption>
</figure>

## 3. Encaminament entre VLAN amb un encaminador (router-on-a-stick)

Una sola interfície física es divideix en subinterfícies, una per VLAN, cadascuna amb la seva adreça de passarel·la:

```text
R1(config)# interface GigabitEthernet0/0
R1(config-if)# no shutdown
R1(config)# interface GigabitEthernet0/0.10
R1(config-subif)# encapsulation dot1Q 10
R1(config-subif)# ip address 192.168.10.1 255.255.255.0
R1(config)# interface GigabitEthernet0/0.20
R1(config-subif)# encapsulation dot1Q 20
R1(config-subif)# ip address 192.168.20.1 255.255.255.0
```

El port del commutador on es connecta l'encaminador ha de ser troncal.

## 4. Commutador de nivell 3 (SVI)

En un Catalyst 3850 es pot encaminar sense encaminador extern: es crea una interfície virtual (SVI) per VLAN i s'activa l'encaminament.

```text
SW3(config)# ip routing
SW3(config)# interface vlan 10
SW3(config-if)# ip address 192.168.10.1 255.255.255.0
SW3(config-if)# no shutdown
```

En un commutador de nivell 2, la SVI només serveix per gestionar-lo (adreça IP per a SSH i SNMP), i cal indicar-li una passarel·la amb `ip default-gateway`.

!!! tip "Les VLAN en un equip OpenWrt"
    Al DIR-882 amb OpenWrt, els ports d'accés i troncals es declaren amb seccions `bridge-vlan` (`lan1:u*` sense etiqueta, `lan4:t` amb etiqueta) i les interfícies `br-lan.10`, `br-lan.20` fan de SVI. Vegeu [OpenWrt al DIR-882](openwrt-dir882.md#4-interficies-ports-i-vlan-dsa).

## 5. VTP: administració centralitzada de VLAN

VTP (propietari de Cisco) propaga la llista de VLAN d'un commutador servidor a la resta del mateix domini a través dels troncals.

| Mode | Crea i esborra VLAN | Propaga i rep |
| --- | --- | --- |
| Servidor (a v3, servidor primari) | Sí | Sí |
| Client | No | Rep i reenvia |
| Transparent | Només localment | Reenvia sense aplicar |

```text
SW-PARE(config)# vtp domain ASIX
SW-PARE(config)# vtp version 3
SW-PARE(config)# vtp mode server
SW-PARE(config)# vtp password ClauVTP
SW-PARE# vtp primary                   ! només a v3
SW-FILL(config)# vtp domain ASIX
SW-FILL(config)# vtp version 3
SW-FILL(config)# vtp mode client
SW-FILL(config)# vtp password ClauVTP
SW# show vtp status
```

Risc de les versions 1 i 2: un commutador amb un número de revisió més alt que s'afegeix al domini pot sobreescriure i esborrar totes les VLAN. La versió 3 ho evita perquè només el servidor primari pot fer canvis. Si la versió de Packet Tracer o d'IOS no admet la v3, es fa amb la v2 i es comprova el risc. Molts administradors fan servir el mode transparent i automatitzen la creació de VLAN amb scripts.

## 6. Diagnòstic d'incidències en VLAN

| Símptoma | Causa probable | Ordre per comprovar-ho |
| --- | --- | --- |
| Dos equips de la mateixa VLAN no es veuen | Port en una VLAN equivocada o VLAN no creada | `show vlan brief` |
| No passa una VLAN entre commutadors | No és a la llista de VLAN permeses del troncal | `show interfaces trunk` |
| Avisos de CDP *native VLAN mismatch* | VLAN nativa diferent als dos extrems | `show interfaces trunk` |
| El troncal no s'aixeca | Un extrem en mode accés o sense encapsulament | `show interfaces Gi0/1 switchport` |
| Les VLAN no es comuniquen entre elles | Subinterfície sense `encapsulation dot1Q` o SVI apagada | `show ip interface brief` |

## Autoavaluació

??? question "Què és la VLAN nativa i per què no hauria de ser la VLAN 1?"
    És la VLAN que viatja sense etiqueta pel troncal. Si és la VLAN 1 (on hi ha tots els ports per defecte), facilita atacs de doble etiqueta; es posa una VLAN sense ús.

??? question "Quina diferència hi ha entre router-on-a-stick i una SVI?"
    A router-on-a-stick, un encaminador extern encamina amb una subinterfície per VLAN; amb SVI, ho fa el mateix commutador de nivell 3.

??? question "Per què VTP v1/v2 pot esborrar totes les VLAN d'una xarxa?"
    Perquè un commutador amb un número de revisió més alt que s'afegeix al domini imposa la seva llista de VLAN a tots.

??? question "Una VLAN no arriba a l'altre commutador però les altres sí. Què revisaries?"
    Que la VLAN existeixi als dos commutadors i que sigui a la llista de VLAN permeses del troncal (show interfaces trunk).

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 5a. Descriu els avantatges que presenta la utilització de xarxes locals virtuals (VLANs). | 1 |
| 5b. Implementa VLANs. | 2 |
| 5c. Realitza el diagnòstic d'incidències en VLANs. | 6 |
| 5d. Configura enllaços troncals. | 2 |
| 5e. Utilitza un encaminador per interconnectar diverses VLANs. | 3, 4 |
| 5f. Descriu els avantatges que aporta l'ús de protocols d'administració centralitzada de VLANs. | 5 |
| 5g\*. Configura commutadors per treballar d'acord amb els protocols d'administració centralitzada (VTPv3) i compara aquest model amb la gestió per scripts. | 5 |
