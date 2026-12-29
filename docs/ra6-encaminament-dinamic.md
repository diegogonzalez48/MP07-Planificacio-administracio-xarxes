# RA6 · Encaminament dinàmic

> **RA6.** Realitza tasques avançades d'administració de xarxa analitzant i utilitzant protocols dinàmics d'encaminament.


!!! tip "Teoria general"
    Aquesta pàgina explica com es treballa al laboratori. La teoria completa, amb els títols del currículum, és a [6. Configuració i administració de protocols dinàmics](teoria/6-protocols-dinamics.md).

!!! abstract "A6 · Interconnexió de seus: VLSM, CIDR i OSPF (16 h, setmanes 24–28)"
    - Pla d'adreçament amb VLSM i sumarització CIDR.
    - Sessió curta de RIPv1/RIPv2 com a context.
    - OSPF d'una àrea amb ruta per defecte entre Cisco, MikroTik i FRRouting (a Linux i, si hi cap, a l'OpenWrt del DIR-882).
    - **Lliurable (Pt6):** interconnexió de les seus del projecte.

## 1. VLSM i sumarització CIDR

El repartiment amb màscares de longitud variable (VLSM) es treballa amb exemples resolts a l'[RA2](ra2-integracio.md). Aquí interessa el pas contrari: **agrupar** xarxes contigües en una sola ruta (sumarització o superxarxa), perquè les taules d'encaminament siguin més petites.

Exemple: un encaminador té darrere 192.168.4.0/24, 192.168.5.0/24, 192.168.6.0/24 i 192.168.7.0/24.

```text
192.168.4.0  = 11000000.10101000.000001|00.00000000
192.168.5.0  = 11000000.10101000.000001|01.00000000
192.168.6.0  = 11000000.10101000.000001|10.00000000
192.168.7.0  = 11000000.10101000.000001|11.00000000
                 22 bits comuns ─────────┘
Ruta resumida: 192.168.4.0/22
```

Només es pot resumir si els blocs són contigus i comencen en un múltiple de la seva mida. Amb RIPv1 (amb classes) això no era possible, i la necessitat de VLSM i CIDR és el que va portar a RIPv2 i OSPF.

## 2. RIPv2 (context històric)

RIP és un protocol de vector de distància: la mètrica és el nombre de salts (màxim 15). No té en compte la velocitat dels enllaços, de manera que pot triar un camí de dos salts per un sèrie de 8 Mbit/s abans que un de tres salts per Gigabit. Per això les xarxes actuals fan servir OSPF. RIPv1 no envia la màscara (encaminament amb classes); RIPv2 sí.

```text
R1(config)# router rip
R1(config-router)# version 2
R1(config-router)# no auto-summary
R1(config-router)# network 172.16.0.0
R1(config-router)# network 192.168.7.0
R1(config-router)# passive-interface GigabitEthernet0/0/0.10   ! no enviar actualitzacions a les LAN
R1(config-router)# default-information originate               ! anunciar la ruta per defecte
R1# show ip protocols
R1# show ip route rip
```

`network` només accepta xarxes amb classe; per afegir xarxes cal posar una entrada per cadascuna. `redistribute connected` funciona però amaga quines xarxes s'anuncien: al laboratori es prefereixen les entrades `network`.

## 3. OSPF

OSPF és un protocol d'estat d'enllaç: cada encaminador coneix el mapa de l'àrea i calcula el camí més curt amb l'algorisme de Dijkstra. La mètrica és el cost, que depèn de l'amplada de banda:

```latex
cost = \frac{\text{amplada de banda de referència}}{\text{amplada de banda de la interfície}}
```

La referència per defecte és 100 Mbit/s, de manera que FastEthernet, Gigabit i 10 Gigabit tenen tots cost 1. Cal pujar-la (igual a tots els encaminadors) perquè OSPF els distingeixi.

<figure markdown="span">
  [![Tres encaminadors en triangle: OSPF tria el camí de cost 30 i, si cau un enllaç, el de cost 110](assets/images/ospf-costos.svg){ width="800" loading=lazy }](assets/images/ospf-costos.svg)
  <figcaption>El mateix destí abans i després de perdre l'enllaç R2–R3 (costos de l'exemple de teoria, amb referència de 10 Gbit/s).</figcaption>
</figure>

```text
R1(config)# router ospf 1                        ! l'identificador de procés és local
R1(config-router)# router-id 1.1.1.1
R1(config-router)# auto-cost reference-bandwidth 100000   ! 100 Gbit/s
R1(config-router)# network 172.16.0.0 0.0.255.255 area 0
R1(config-router)# network 192.168.8.0 0.0.0.255 area 0
R1(config-router)# passive-interface GigabitEthernet0/0/0.10
R1(config-router)# default-information originate
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1   ! sense ruta per defecte pròpia, no s'anuncia
```

Alternativa actual: activar OSPF directament a la interfície amb `ip ospf 1 area 0`.

**Verificació**

```text
R1# show ip ospf neighbor          ! veïns en estat FULL
R1# show ip ospf interface brief   ! cost, estat DR/BDR o P2P
R1# show ip ospf database          ! LSA de tipus 1 (encaminadors) i 2 (xarxes)
R1# show ip route ospf
R1# clear ip ospf process          ! després de canviar el router-id
```

En segments Ethernet (xarxa de difusió) s'escullen un encaminador designat (DR) i un de reserva (BDR) per reduir el trànsit; en enllaços punt a punt no. Les rutes redistribuïdes (`redistribute connected subnets`) apareixen com a `O E2` amb cost fix 20.

**Influir en el camí.** L'ordre `bandwidth` (en kbit/s) a una interfície **no canvia la velocitat real de l'enllaç**: només canvia el valor que OSPF fa servir per calcular el cost. Les sèries Cisco solen anunciar 1544 kbit/s (cost 64 amb la referència per defecte). Per triar un camí concret també es pot fixar el cost directament amb `ip ospf cost`.

```text
R2(config)# interface Serial0/0/1
R2(config-if)# bandwidth 64          ! cost = 100000 / 64 = 1562 (referència 100 Mbit/s)
R2(config-if)# ip ospf cost 50       ! alternativa: cost fix
R2# show ip ospf interface Serial0/0/1
```

Si es canvia `auto-cost reference-bandwidth`, tots els costos es recalculen i el camí preferit pot canviar: cal posar el mateix valor a tots els encaminadors.

**Identificador d'encaminador amb una loopback.** Si no es fixa `router-id`, OSPF agafa la IP més alta d'una loopback o, si no n'hi ha, de les interfícies actives. Una loopback no cau mai, i per això és el valor més estable:

```text
R1(config)# interface loopback 0
R1(config-if)# ip address 1.1.1.1 255.255.255.255
```

**Multiàrea (ampliació).** En xarxes grans es divideix en àrees connectades a l'àrea 0 (troncal). Els encaminadors que toquen dues àrees són ABR i resumeixen les rutes cap a l'àrea 0. El CCNA només demana OSPF d'una sola àrea.

## 4. OSPF amb FRRouting a Linux

```bash
sudo apt install frr               # Ubuntu 26.04; a AlmaLinux 10: dnf install frr
sudo sed -i 's/ospfd=no/ospfd=yes/' /etc/frr/daemons
sudo systemctl restart frr
sudo vtysh
```

```text
router ospf
 ospf router-id 3.3.3.3
 auto-cost reference-bandwidth 100000
 network 192.168.8.0/24 area 0
```

`vtysh` fa servir una sintaxi molt semblant a la de Cisco, i s'hi poden fer els mateixos `show ip ospf neighbor`. Cal tenir activat el reenviament (`net.ipv4.ip_forward = 1`).

Per practicar-ho amb tres encaminadors, autenticació i avaries: [laboratori en un sol PC](laboratori-linux.md#practica-4-ospf).

## 5. OSPFv3: el mateix per a IPv6

OSPFv2 només porta rutes IPv4. Per a IPv6 cal **OSPFv3**, que és un altre procés: té els seus veïns i la seva base de dades, i si un cau l'altre pot continuar viu. Els veïns es parlen amb l'adreça d'enllaç local (`fe80::`), i el *router-id* continua sent un número de 32 bits, encara que a la xarxa no hi hagi cap adreça IPv4.

```text
R1(config)# ipv6 unicast-routing
R1(config)# ipv6 router ospf 1
R1(config-rtr)# router-id 1.1.1.1
R1(config-rtr)# auto-cost reference-bandwidth 100000
R1(config-rtr)# passive-interface GigabitEthernet0/0/0.10
R1(config)# interface GigabitEthernet0/0/1
R1(config-if)# ipv6 ospf 1 area 0
R1# show ipv6 ospf neighbor
R1# show ipv6 route ospf
```

| | OSPFv2 | OSPFv3 |
| --- | --- | --- |
| Transporta | IPv4 | IPv6 |
| S'activa | Amb `network` o a la interfície | Només a la interfície |
| Adreces dels Hello | 224.0.0.5 i 224.0.0.6 | FF02::5 i FF02::6 |
| Autenticació | Clau a la interfície (HMAC-SHA-256) | IPsec o el camp d'autenticació de la RFC 7166 |

!!! warning "Autentica els veïns"
    Sense autenticació, qui es connecti a un enllaç amb OSPF pot anunciar rutes i fer passar el trànsit per casa seva. Dues mesures barates: interfícies **passives** cap als usuaris i una clau als enllaços entre encaminadors.

## Autoavaluació

??? question "Per què RIP pot triar un camí més lent?"
    Perquè la seva mètrica és el nombre de salts, sense tenir en compte la velocitat dels enllaços.

??? question "Quin cost té una interfície Gigabit amb la referència per defecte d'OSPF? Per què és un problema?"
    Cost 1, el mateix que FastEthernet i 10 Gigabit: OSPF no els distingeix. Cal pujar auto-cost reference-bandwidth a tots els encaminadors.

??? question "Què canvia l'ordre `bandwidth` en una interfície?"
    Només el valor que fan servir OSPF i altres protocols per calcular el cost; no la velocitat real de l'enllaç.

??? question "Què cal perquè `default-information originate` anunciï una ruta per defecte?"
    Que el mateix encaminador tingui una ruta per defecte a la seva taula (o afegir-hi always).

??? question "Resumeix 10.1.8.0/24, 10.1.9.0/24, 10.1.10.0/24 i 10.1.11.0/24."
    10.1.8.0/22.

## Criteris d'avaluació treballats

Els criteris amb asterisc (\*) estan contextualitzats o afegits a la programació.

| Criteri | Apartat |
| --- | --- |
| 6a\*. Configura el protocol d'encaminament RIPv1 i justifica per què s'ha substituït per protocols sense classe. | 1, 2 |
| 6b. Configura xarxes amb el protocol RIPv2. | 2 |
| 6c. Realitza el diagnòstic d'errors a una xarxa que utilitza RIP. | 2 |
| 6d. Valora la necessitat d'utilitzar màscares de longitud variable en IPv4. | 1 i [RA2](ra2-integracio.md) |
| 6e. Divideix una xarxa principal en subxarxes de diferents mides amb VLSM. | [RA2](ra2-integracio.md) |
| 6f. Realitza agrupacions de xarxes amb CIDR. | 1 |
| 6g. Habilita i configura OSPF en un encaminador. | 3 |
| 6h. Estableix i propaga una ruta per defecte usant OSPF. | 3 |
| 6i\*. Interpreta documentació professional en llengua anglesa. | Documentació de FRRouting i MikroTik |
| 6j\*. Configura OSPF entre encaminadors de diferents fabricants (Cisco, MikroTik i FRRouting a Linux) i en verifica la interoperabilitat. | 3, 4 |
