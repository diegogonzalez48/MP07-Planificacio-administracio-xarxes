# 6. Configuració i administració de protocols dinàmics

!!! abstract "Resultat d'aprenentatge"
    **RA6.** Realitza tasques avançades d'administració de xarxa analitzant i utilitzant protocols dinàmics d'encaminament.

    Criteris d'avaluació: 6.1 configuració de RIPv1 · 6.2 configuració de RIPv2 · 6.3 diagnòstic d'errors en RIP · 6.4 necessitat de màscares de longitud variable · 6.5 subxarxes de diferents mides amb VLSM · 6.6 agrupacions amb CIDR · 6.7 habilitar i configurar OSPF · 6.8 establir i propagar una ruta per defecte amb OSPF.

    A la pràctica: [Guia del laboratori · RA6](../ra6-encaminament-dinamic.md).

## 6.1 Protocols encaminadors i protocols d'encaminament

Els noms s'assemblen, però són coses diferents:

- Un **protocol encaminat** (o encaminable, *routed protocol*) és el que **transporta les dades dels usuaris** i té adreces que permeten encaminar-lo: **IPv4** i **IPv6** (abans també IPX o AppleTalk).
- Un **protocol d'encaminament** (*routing protocol*) és el que fan servir els **encaminadors entre ells** per intercanviar informació sobre les xarxes que coneixen i construir les taules d'encaminament: RIP, OSPF, EIGRP, IS-IS, BGP.

(El currículum fa servir «protocols encaminadors» per al primer concepte.)

### Funcions d'un protocol d'encaminament

1. **Descobrir** les xarxes remotes i els encaminadors veïns.
2. **Mantenir** la informació d'encaminament actualitzada.
3. **Triar el millor camí** cap a cada destinació segons una **mètrica**.
4. **Trobar un camí alternatiu** quan el principal deixa de funcionar.

Tot protocol d'encaminament té tres components: **estructures de dades** (taules de veïns, bases de dades de topologia), **missatges** per comunicar-se amb els veïns i un **algorisme** per calcular els millors camins.

### Encaminament estàtic o dinàmic

| | Estàtic | Dinàmic |
| --- | --- | --- |
| Configuració | Manual, a cada encaminador | Automàtica un cop activat el protocol |
| Adaptació als canvis | Cap | Automàtica (convergència) |
| Recursos | Cap | CPU, memòria i amplada de banda |
| Seguretat | No s'anuncia res | Cal autenticar els veïns |
| Ús adequat | Xarxes petites o terminals, ruta per defecte | Xarxes mitjanes i grans, amb camins redundants |

La **convergència** és el moment en què tots els encaminadors tenen una visió coherent de la xarxa. Com més ràpida, menys temps hi ha paquets perduts o en bucle després d'un canvi.

## 6.2 Protocols d'encaminament interior i exterior

Un **sistema autònom** (AS) és un conjunt de xarxes sota una mateixa administració i política d'encaminament (una empresa, un operador, una universitat), identificat a Internet per un número d'AS.

- **Protocols d'encaminament interior (IGP)**: dins d'un AS. RIP, OSPF, EIGRP, IS-IS.
- **Protocols d'encaminament exterior (EGP)**: entre sistemes autònoms. A Internet només se'n fa servir un: **BGP** (*Border Gateway Protocol*, versió 4).

### Classificació dels IGP

| Tipus | Funcionament | Exemples |
| --- | --- | --- |
| **Vector de distància** | Cada encaminador envia als veïns la seva taula (les xarxes i la distància a cadascuna). Només coneix «la direcció i la distància», no la topologia. Algorisme de Bellman-Ford | RIPv1, RIPv2, RIPng |
| **Vector de distància avançat** | Vector de distància amb millores (actualitzacions parcials, rutes de reserva precalculades) | EIGRP (Cisco, publicat com a RFC informatiu) |
| **Estat de l'enllaç** | Cada encaminador anuncia a tots l'estat dels seus enllaços i tots construeixen el mateix mapa de la xarxa. Cada un calcula l'arbre de camins més curts amb l'algorisme de Dijkstra (SPF) | OSPF, IS-IS |
| **Vector de camí** (EGP) | Anuncia el camí complet de sistemes autònoms, per evitar bucles i aplicar polítiques | BGP |

| Protocol | Tipus | Mètrica | Convergència | Escalabilitat |
| --- | --- | --- | --- | --- |
| RIPv2 | Vector de distància | Salts (màx. 15) | Lenta | Xarxes petites |
| EIGRP | Vector de distància avançat | Amplada de banda i retard (compost) | Ràpida | Gran |
| OSPF | Estat de l'enllaç | Cost (segons l'amplada de banda) | Ràpida | Gran, amb àrees |
| IS-IS | Estat de l'enllaç | Cost | Ràpida | Molt gran (operadors) |
| BGP | Vector de camí | Atributs de camí i polítiques | Lenta, però estable | Tot Internet |

## 6.3 L'encaminament sense classe

### Encaminament amb classe

Als inicis, la màscara depenia de la **classe** de l'adreça (A /8, B /16, C /24). Els protocols d'encaminament **amb classe** (*classful*), com **RIPv1**, **no envien la màscara** a les actualitzacions: el receptor la dedueix de la classe o de la de les seves interfícies. Conseqüències:

- **Resumeixen automàticament** a la frontera de classe: quan anuncien subxarxes de 172.16.0.0 per una interfície d'una altra xarxa principal, anuncien 172.16.0.0/16.
- Totes les subxarxes d'una mateixa xarxa principal han de tenir **la mateixa màscara**: no admeten VLSM.
- No funcionen amb **xarxes discontínues**: subxarxes d'una mateixa xarxa principal separades per una altra xarxa principal (vegeu l'exemple de [6.6](#66-configuracio-i-administracio-de-ripv1)).

### CIDR

**CIDR** (*Classless Inter-Domain Routing*, RFC 4632, abans RFC 1519) va eliminar les classes el 1993 per frenar l'esgotament d'adreces i el creixement de les taules d'Internet:

- La longitud de la part de xarxa la marca el **prefix** (/n), sigui quin sigui el primer octet.
- Els protocols **sense classe** (RIPv2, OSPF, EIGRP, IS-IS, BGP) envien la **màscara** amb cada ruta, i admeten VLSM i xarxes discontínues.
- Permet **agrupar** diverses xarxes contigües en una sola ruta (**sumarització** o **superxarxa**), cosa que redueix la mida de les taules i amaga la inestabilitat de les xarxes internes.

### Com calcular una ruta resum (criteri 6.6)

1. Escriure les adreces de xarxa en binari (només cal l'octet on canvien).
2. Comptar quants bits inicials tenen en comú: aquest és el prefix del resum.
3. L'adreça del resum és la part comuna amb la resta de bits a 0.

!!! example "Sumarització"
    192.168.8.0/24, 192.168.9.0/24, 192.168.10.0/24 i 192.168.11.0/24. Tercer octet: 8 = 000010**00**, 9 = 000010**01**, 10 = 000010**10**, 11 = 000010**11**. Els 6 primers bits són comuns: 16 + 6 = **22**. Resum: **192.168.8.0/22**.

    De 172.16.0.0/24 a 172.16.7.0/24: tercer octet de 0 a 7, varien els 3 últims bits; resum **172.16.0.0/21**.

    10.1.4.0/24 i 10.1.5.0/24: resum **10.1.4.0/23**.

Regles pràctiques:

- Un bloc de 2ⁿ xarxes contigües es pot resumir exactament si la primera és **múltiple de 2ⁿ**. Per exemple, 192.168.8.0 a 192.168.11.0 (4 xarxes, 8 és múltiple de 4) sí; de 192.168.6.0 a 192.168.9.0 no es pot resumir en un /22.
- Si el resum inclou xarxes que no existeixen, el trànsit cap a elles s'enviarà igualment a l'encaminador que anuncia el resum (que l'haurà de descartar). S'ha d'evitar resumir per sobre del que realment hi ha.
- La ruta més específica sempre guanya (**coincidència més llarga**): es pot tenir un resum i, alhora, una ruta concreta cap a una part.

## 6.4 La subdivisió de xarxes i l'ús de màscares de longitud variable (VLM)

### Per què calen màscares de longitud variable (criteri 6.4)

Amb subxarxes de mida fixa, totes les subxarxes tenen la mida de la més gran. Si una organització té una LAN de 100 equips, una de 25 i quatre enllaços punt a punt de 2 adreces, amb màscara fixa /25 gastaria 128 adreces per a cada enllaç de dues. **VLSM** (*Variable Length Subnet Mask*) permet que cada subxarxa tingui la mida que necessita, aprofitant l'espai d'adreces.

Requisits: un protocol d'encaminament **sense classe** (o rutes estàtiques) i un pla d'adreces ben fet perquè les subxarxes no se solapin.

### Mètode (criteri 6.5)

1. Ordenar les xarxes de **més gran a més petita** (en nombre d'equips).
2. Per a cada una, triar el prefix més llarg que hi càpiga: el nombre d'equips + 2 (xarxa i difusió) ha de ser ≤ 2ʰ. Cal preveure creixement.
3. Assignar la primera, començant pel principi del bloc.
4. Assignar cada xarxa següent a la **primera adreça lliure alineada** amb la seva mida (una subxarxa de mida 2ʰ ha de començar en un múltiple de 2ʰ). Si es comença per la més gran, l'alineació surt sola.
5. Documentar-ho tot en una taula i deixar espai lliure al final.

| Equips necessaris | Bits d'equip | Prefix | Mida del bloc |
| --- | --- | --- | --- |
| fins a 2 | 2 | /30 | 4 |
| fins a 6 | 3 | /29 | 8 |
| fins a 14 | 4 | /28 | 16 |
| fins a 30 | 5 | /27 | 32 |
| fins a 62 | 6 | /26 | 64 |
| fins a 126 | 7 | /25 | 128 |
| fins a 254 | 8 | /24 | 256 |
| fins a 510 | 9 | /23 | 512 |

!!! example "VLSM amb 192.168.100.0/24"
    Necessitats: Administració 60 equips, Producció 28, Magatzem 12 i dos enllaços entre encaminadors.

    | Xarxa | Equips | Prefix | Xarxa | Rang útil | Difusió |
    | --- | --- | --- | --- | --- | --- |
    | Administració | 60 | /26 | 192.168.100.0 | .1 – .62 | .63 |
    | Producció | 28 | /27 | 192.168.100.64 | .65 – .94 | .95 |
    | Magatzem | 12 | /28 | 192.168.100.96 | .97 – .110 | .111 |
    | Enllaç R1–R2 | 2 | /30 | 192.168.100.112 | .113 – .114 | .115 |
    | Enllaç R2–R3 | 2 | /30 | 192.168.100.116 | .117 – .118 | .119 |

    Queda lliure des de 192.168.100.120 fins a .255 (per exemple, 192.168.100.128/25 sencer per a una xarxa futura). Administració té 62 adreces per a 60 equips: si s'espera creixement, valdria la pena donar-li un /25.

### Enllaços punt a punt: /30, /31 i /32

- Un **/30** té 2 adreces útils: és el tradicional per a enllaços entre dos encaminadors.
- Un **/31** (RFC 3021) no té adreça de xarxa ni de difusió: les dues adreces són útils. Estalvia la meitat de l'espai als enllaços punt a punt i és habitual als operadors.
- Un **/32** és una sola adreça: interfícies *loopback* i rutes de host.

### Subxarxes en IPv6

A IPv6 no cal estalviar adreces: cada xarxa local fa servir un **/64**, i una organització rep normalment un **/48** (65 536 xarxes /64). Les subxarxes es numeren amb els 16 bits entre el /48 i el /64: de 2001:db8:acad:**0000**::/64 a 2001:db8:acad:**ffff**::/64. Als enllaços punt a punt es pot fer servir un /64 o un /127 (RFC 6164).

## 6.5 El protocol RIPv2; comparació amb RIPv1

**RIP** (*Routing Information Protocol*) és el protocol d'encaminament dinàmic més senzill. És de **vector de distància**, fa servir com a mètrica el **nombre de salts** i viatja sobre **UDP 520**.

### Característiques comunes

- Mètrica: **salts**. Màxim **15**; **16 = infinit** (xarxa inabastable). Per això RIP només serveix per a xarxes petites.
- Envia la taula sencera cada **30 segons**.
- Temporitzadors (Cisco): actualització 30 s, invàlid 180 s (la ruta es marca com a inabastable), retenció (*holddown*) 180 s, eliminació (*flush*) 240 s.
- No té en compte l'amplada de banda: entre un camí de 2 salts a 10 Mbit/s i un de 3 salts a 10 Gbit/s, tria el primer.
- AD = **120**.

### Mecanismes per evitar bucles

Els protocols de vector de distància poden crear bucles i el problema del **comptatge fins a l'infinit** quan una xarxa cau. RIP fa servir:

| Mecanisme | Què fa |
| --- | --- |
| **Màxim de salts** | 16 es considera inabastable, de manera que el comptatge s'atura |
| **Horitzó dividit** (*split horizon*) | No anuncia una ruta per la mateixa interfície per on l'ha apresa |
| **Enverinament de ruta** (*route poisoning*) | Quan una xarxa cau, s'anuncia amb mètrica 16 |
| **Enverinament invers** (*poison reverse*) | Respon a una ruta enverinada amb mètrica 16 per la mateixa interfície (sobreescrivint l'horitzó dividit) |
| **Temporitzador de retenció** | Durant un temps, ignora informació pitjor sobre una ruta que ha caigut |
| **Actualitzacions disparades** | Envia els canvis de seguida, sense esperar els 30 s |

### RIPv1 i RIPv2

| | RIPv1 (RFC 1058) | RIPv2 (RFC 2453) |
| --- | --- | --- |
| Tipus | **Amb classe** | **Sense classe** |
| Màscara a les actualitzacions | No | Sí |
| VLSM i xarxes discontínues | No | Sí (desactivant el resum automàtic) |
| Destinació de les actualitzacions | Difusió (255.255.255.255) | **Multidifusió 224.0.0.9** |
| Autenticació | No | Sí (text clar o MD5) |
| Etiqueta de ruta i següent salt | No | Sí |
| Resum automàtic | Sempre | Per defecte a Cisco, desactivable (`no auto-summary`) |

Per a IPv6 existeix **RIPng** (RFC 2080), que fa servir UDP 521 i la multidifusió ff02::9.

## 6.6 Configuració i administració de RIPv1

```text
R1(config)# router rip
R1(config-router)#  network 192.168.10.0
R1(config-router)#  network 10.0.0.0
R1(config-router)#  passive-interface gigabitethernet0/0       ! no enviar actualitzacions a la LAN
```

- L'ordre `network` fa servir la **xarxa amb classe**: encara que s'escrigui una subxarxa, l'IOS la converteix a la xarxa principal (`network 10.1.2.0` es desa com `network 10.0.0.0`). Activa RIP a totes les interfícies que pertanyen a aquella xarxa i n'anuncia les subxarxes.
- Una **interfície passiva** no envia actualitzacions, però la seva xarxa es continua anunciant per les altres interfícies. S'ha d'aplicar a les interfícies on no hi ha encaminadors (LAN d'usuaris), per seguretat i per estalviar trànsit.
- Per defecte, l'IOS envia actualitzacions de versió 1 i n'accepta de versió 1 i 2. Amb `version 1` es força la versió.

### Verificació

```text
R1# show ip protocols
R1# show ip route rip
R      192.168.20.0/24 [120/1] via 10.0.0.2, 00:00:12, GigabitEthernet0/1
R1# show ip rip database
R1# debug ip rip
R1# undebug all
```

`[120/1]`: distància administrativa 120 i 1 salt. El temps indica quant fa de l'última actualització (no hauria de passar de 30 s).

### Diagnòstic de RIP (criteri 6.3)

| Problema | Comprovació | Solució |
| --- | --- | --- |
| No s'anuncia una xarxa | `show ip protocols` (xarxes anunciades) | Afegir-la amb `network` |
| Els veïns no reben actualitzacions | `show ip protocols` (interfícies passives), `debug ip rip` | `no passive-interface` a l'enllaç amb l'altre encaminador |
| Versions diferents | `show ip protocols` (versió enviada i rebuda), `debug ip rip` («ignored v1 packet») | Mateixa versió a tots dos costats |
| Rutes incorrectes en xarxes discontínues | `show ip route` (resum a la frontera de classe) | RIPv2 amb `no auto-summary` |
| Autenticació que no coincideix | `debug ip rip` («invalid authentication») | Mateixa clau i cadena de claus |
| Una xarxa apareix a 16 salts o desapareix | Comptatge fins a l'infinit, enllaç caigut | Revisar la topologia i els temporitzadors |
| ACL que bloqueja UDP 520 o la multidifusió 224.0.0.9 | `show access-lists` | Permetre el trànsit de RIP |

!!! example "Xarxa discontínua amb RIPv1"
    R1 té la LAN 172.16.1.0/24 i R2 la 172.16.2.0/24. Els uneix l'enllaç 10.0.0.0/30. Tots dos anuncien amb RIPv1 la xarxa 172.16.0.0 (amb classe) per l'enllaç 10.0.0.0, i cadascun creu que tota la 172.16.0.0/16 és darrere de l'altre. El resultat és que les dues LAN no es poden comunicar de manera fiable. Solució: RIPv2 amb `no auto-summary` (o qualsevol protocol sense classe).

## 6.7 Configuració i administració de RIPv2

```text
R1(config)# router rip
R1(config-router)#  version 2
R1(config-router)#  no auto-summary
R1(config-router)#  network 192.168.10.0
R1(config-router)#  network 10.0.0.0
R1(config-router)#  passive-interface gigabitethernet0/0
R1(config-router)#  default-information originate        ! anunciar la ruta per defecte d'aquest encaminador
```

### Autenticació

Evita que un equip qualsevol injecti rutes falses:

```text
R1(config)# key chain RIP-CLAUS
R1(config-keychain)#  key 1
R1(config-keychain-key)#   key-string <clau>
R1(config)# interface gigabitethernet0/1
R1(config-if)#  ip rip authentication mode md5
R1(config-if)#  ip rip authentication key-chain RIP-CLAUS
```

### Altres opcions

- `timers basic 30 180 180 240`: temporitzadors (iguals a tots els encaminadors).
- `ip summary-address rip 192.168.8.0 255.255.252.0` a una interfície: resum manual.
- `maximum-paths 4`: repartiment de càrrega entre camins amb els mateixos salts.
- `ip rip send version` / `ip rip receive version` a una interfície: compatibilitat amb equips de l'altra versió.

### Verificació

Les mateixes ordres que a RIPv1. A `show ip protocols` s'ha de veure *Default version control: send version 2, receive version 2*, *Automatic network summarization is not in effect* i la llista de veïns (*Routing Information Sources*). A `show ip route` s'han de veure les subxarxes amb la seva màscara real.

## Complements per als criteris d'avaluació

### OSPF (criteris 6.7 i 6.8)

**OSPF** (*Open Shortest Path First*, versió 2 per a IPv4 a l'RFC 2328, versió 3 per a IPv6 a l'RFC 5340) és el protocol d'estat de l'enllaç estàndard i el més utilitzat a les xarxes d'empresa.

#### Funcionament

1. **Descoberta de veïns**: cada encaminador envia paquets **Hello** per les interfícies actives a la multidifusió **224.0.0.5** (tots els encaminadors OSPF). Dos encaminadors es fan veïns si coincideixen en l'**àrea**, els **intervals de Hello i Dead** (10 i 40 s per defecte a Ethernet), la **subxarxa i la màscara**, l'**autenticació** i el tipus d'àrea. A més, la **MTU** ha de coincidir per completar l'intercanvi de bases de dades.
2. **Intercanvi de bases de dades**: els veïns s'envien la descripció de la seva base de dades (DBD), es demanen el que els falta (LSR) i s'ho envien (LSU), amb confirmacions (LSAck).
3. **Base de dades d'estat de l'enllaç** (LSDB): tots els encaminadors d'una àrea tenen la mateixa, formada pels **LSA** (anuncis d'estat de l'enllaç).
4. **Càlcul SPF**: cada encaminador aplica l'algorisme de **Dijkstra** a la LSDB i obté l'arbre de camins de menor cost amb ell mateix a l'arrel. Els millors camins van a la taula d'encaminament.
5. **Manteniment**: els Hello continuen per vigilar els veïns; només s'envien LSA quan hi ha un canvi (i es refresquen cada 30 minuts).

Estats d'un veí: *Down → Init → 2-Way → ExStart → Exchange → Loading → Full*. A les xarxes de difusió (Ethernet), s'elegeix un **encaminador designat (DR)** i un de **reserva (BDR)** per reduir el nombre d'adjacències: tots es fan adjacents (*Full*) amb el DR i el BDR, i entre ells queden en *2-Way*. El DR rep les actualitzacions a la multidifusió **224.0.0.6**. Guanya la **prioritat** d'interfície més alta (per defecte 1; 0 = no pot ser DR) i, en cas d'empat, l'identificador d'encaminador més alt. L'elecció no és preventiva: un encaminador nou amb més prioritat no desplaça el DR existent.

OSPF va directament sobre IP, com a **protocol 89** (no fa servir TCP ni UDP).

#### Identificador d'encaminador (*router ID*)

Un número de 32 bits, en format d'adreça IPv4, que identifica cada encaminador i ha de ser **únic**. Es tria en aquest ordre:

1. El configurat amb `router-id`.
2. Si no n'hi ha, l'adreça IPv4 més alta de les interfícies *loopback* actives.
3. Si no n'hi ha, l'adreça IPv4 més alta de les interfícies físiques actives.

Si es canvia, cal reiniciar el procés (`clear ip ospf process`) perquè tingui efecte.

#### Mètrica: el cost

**Cost = amplada de banda de referència / amplada de banda de la interfície**. La referència per defecte és **100 Mbit/s**, i el cost mínim és 1, de manera que FastEthernet, GigabitEthernet i 10 GigabitEthernet tindrien tots cost 1. Per distingir-los, s'ha de pujar la referència **a tots els encaminadors** (`auto-cost reference-bandwidth 10000` en Mbit/s) o fixar el cost a la interfície (`ip ospf cost`). El cost d'una ruta és la suma dels costos de les interfícies de sortida del camí.

#### Àrees

Per escalar, OSPF divideix el domini en **àrees**. L'**àrea 0** (columna vertebral, *backbone*) és obligatòria i totes les altres hi han d'estar connectades. Tipus d'encaminadors:

| Tipus | Descripció |
| --- | --- |
| Intern | Totes les interfícies en una sola àrea |
| De columna vertebral | Almenys una interfície a l'àrea 0 |
| **ABR** (*Area Border Router*) | Interfícies en diverses àrees; pot resumir rutes entre àrees |
| **ASBR** (*Autonomous System Boundary Router*) | Injecta rutes externes a OSPF (per exemple, una ruta per defecte o rutes d'un altre protocol) |

Les xarxes petites i mitjanes fan servir **OSPF d'una sola àrea** (àrea 0).

#### Configuració

```text
R1(config)# router ospf 1                                    ! l'1 és local, no cal que coincideixi
R1(config-router)#  router-id 1.1.1.1
R1(config-router)#  auto-cost reference-bandwidth 10000
R1(config-router)#  network 192.168.10.0 0.0.0.255 area 0     ! màscara comodí
R1(config-router)#  network 10.0.0.0 0.0.0.3 area 0
R1(config-router)#  passive-interface gigabitethernet0/0
! Alternativa: activar OSPF directament a cada interfície
R1(config)# interface gigabitethernet0/1
R1(config-if)#  ip ospf 1 area 0
R1(config-if)#  ip ospf network point-to-point                ! entre dos encaminadors: sense elecció de DR
```

L'ordre `network` amb màscara comodí activa OSPF a les interfícies que hi coincideixen. Es pot ser tan precís com es vulgui (`network 10.0.0.1 0.0.0.0 area 0` per a una sola interfície).

#### Ruta per defecte (criteri 6.8)

L'encaminador que té la sortida a Internet té una ruta per defecte (normalment estàtica) i la propaga a la resta:

```text
R1(config)# ip route 0.0.0.0 0.0.0.0 203.0.113.1
R1(config)# router ospf 1
R1(config-router)#  default-information originate
```

Els altres encaminadors la reben com a ruta externa: `O*E2 0.0.0.0/0 [110/1] via …`. Sense la paraula `always`, només s'anuncia mentre l'encaminador té una ruta per defecte a la seva taula; amb `default-information originate always`, s'anuncia sempre.

#### Verificació

```text
R1# show ip ospf neighbor
Neighbor ID     Pri   State           Dead Time   Address         Interface
2.2.2.2           1   FULL/DR         00:00:36    10.0.0.2        GigabitEthernet0/1
R1# show ip ospf interface brief
R1# show ip ospf interface gigabitethernet0/1
R1# show ip protocols
R1# show ip route ospf
O     192.168.20.0/24 [110/20] via 10.0.0.2, 00:03:21, GigabitEthernet0/1
R1# show ip ospf database
```

#### Diagnòstic

| Símptoma | Causa probable |
| --- | --- |
| No apareix cap veí | OSPF no activat a la interfície; interfície passiva; ACL que bloqueja el protocol 89; subxarxa o màscara diferents |
| Veí en *Init* | Hello en un sol sentit (ACL, problema de multidifusió) |
| Veí que no passa d'*ExStart/Exchange* | MTU diferent |
| Veïnatge que no s'estableix | Àrea, Hello/Dead o autenticació diferents; *router ID* duplicat |
| Rutes que falten | Xarxa no inclosa a cap `network`; àrea no connectada a l'àrea 0 |
| Camí poc òptim | Costos incoherents (referència diferent entre encaminadors) |

**OSPFv3** (IPv6) funciona igual, però s'activa a la interfície (`ipv6 ospf 1 area 0`), fa servir les adreces d'enllaç local per a les adjacències i les multidifusions ff02::5 i ff02::6.

## Aprofundiment

### OSPF i RIP davant de la mateixa xarxa

Tres encaminadors en triangle. L'enllaç directe R1–R3 és **lent** (cost OSPF 100); els altres dos, ràpids (cost 10). Cada un té una LAN amb cost 10.

```text
        10.0.12.0/30            10.0.23.0/30
  R1 ───── cost 10 ───── R2 ───── cost 10 ───── R3
  │                                              │
  └───────────── cost 100 · 10.0.13.0/30 ────────┘
 LAN 192.168.10.0/24    192.168.20.0/24    192.168.30.0/24
```

Els resultats següents són d'un laboratori real amb **FRRouting** (la sortida és molt semblant a la de l'IOS). Taula de R1 amb **OSPF**:

```text
O>* 10.0.23.0/30     [110/20]  via 10.0.12.2, a12
O>* 192.168.20.0/24  [110/20]  via 10.0.12.2, a12
O>* 192.168.30.0/24  [110/30]  via 10.0.12.2, a12      ← per R2: 10 + 10 + 10
```

I amb **RIP**:

```text
R>* 192.168.20.0/24  [120/2]   via 10.0.12.2, a12
R>* 192.168.30.0/24  [120/2]   via 10.0.13.2, a13      ← directe, per l'enllaç lent
```

La mateixa xarxa i dues decisions diferents. OSPF fa dos salts ràpids; RIP en fa un de lent, perquè **només compta salts**. (FRR comença a comptar per 1 a la mateixa xarxa; per això surt un 2 on l'IOS mostraria un 1.)

### Què passa quan cau un enllaç

Es talla R2–R3 i tres segons després es torna a mirar:

```text
R1:  O>* 192.168.30.0/24  [110/110]  via 10.0.13.2, a13     ← 100 + 10
R2:  O>* 192.168.30.0/24  [110/120]  via 10.0.12.1, a21     ← 10 + 100 + 10
```

Seqüència: la interfície cau → R2 i R3 generen un **LSA** nou → s'inunda per tota l'àrea → cada encaminador actualitza la seva còpia de la base de dades i **torna a executar Dijkstra** → taula nova. Ningú no ha hagut d'esperar cap temporitzador, perquè la interfície ha caigut.

<figure markdown="span">
  [![Tres encaminadors en triangle: OSPF tria el camí de cost 30 i, si cau un enllaç, el de cost 110](../assets/images/ospf-costos.svg){ width="800" loading=lazy }](../assets/images/ospf-costos.svg)
  <figcaption>El mateix destí abans i després de perdre l'enllaç R2–R3.</figcaption>
</figure>

Si l'avaria no fa caure la interfície (un commutador entremig, per exemple), cal esperar l'**interval Dead**: 40 segons per defecte a Ethernet. Per això s'escurcen els temporitzadors o es fa servir **BFD**.

Amb RIP, si no cau la interfície, la ruta no es dona per perduda fins als **180 segons**.

### Dijkstra a mà

R1 coneix tot el mapa i calcula els camins més curts:

| Pas | Node fixat | Cost a R2 | Cost a R3 |
| --- | --- | --- | --- |
| Inici | R1 (0) | 10 | 100 |
| 1 | R2 (10) | **10** | min(100, 10 + 10) = 20 |
| 2 | R3 (20) | 10 | **20** |

A R3 s'hi arriba amb 20; amb el cost de la seva LAN (10), 30: el valor de la taula. El cost es compta a la interfície de **sortida** de cada salt: si els dos extrems d'un enllaç tenen costos diferents, l'anada i la tornada poden anar per camins diferents.

### La formació del veïnatge

```text
Down → Init → 2-Way → ExStart → Exchange → Loading → Full
```

| Estat | Què ha passat |
| --- | --- |
| Init | He rebut el seu Hello, però encara no hi surto jo |
| 2-Way | Ens hem vist mútuament; a Ethernet, s'elegeixen DR i BDR |
| ExStart / Exchange | S'acorda qui comença i s'intercanvien els índexs de la base de dades |
| Loading | Es demanen els LSA que falten |
| Full | Bases de dades idèntiques |

En una xarxa amb cinc encaminadors, dos que no són ni DR ni BDR es queden a **2-Way**, i és **correcte**. Només és una avaria si s'hi queden dos veïns que haurien de ser Full.

Sortida real de la interfície, amb els valors que han de coincidir als dos extrems (Hello, Dead, àrea i màscara):

```text
Network Type BROADCAST, Cost: 10
Designated Router (ID) 2.2.2.2    Backup Designated Router (ID) 1.1.1.1
Timer intervals configured, Hello 10s, Dead 40s, Wait 40s, Retransmit 5
```

El DR **no és preemptiu**: si s'afegeix un encaminador amb més prioritat, no agafa el paper fins que cau l'actual. Entre dos equips no aporta res; per això es configura `ip ospf network point-to-point`.

### VLSM: un cas complet

Bloc `10.60.4.0/22` per a 300, 120, 60 i 25 equips, i dos enllaços. Es comença **sempre per la més gran**:

| Necessitat | Prefix | Adreces útils | Xarxa | Difusió |
| --- | --- | --- | --- | --- |
| 300 | /23 | 510 | 10.60.4.0 | 10.60.5.255 |
| 120 | /25 | 126 | 10.60.6.0 | 10.60.6.127 |
| 60 | /26 | 62 | 10.60.6.128 | 10.60.6.191 |
| 25 | /27 | 30 | 10.60.6.192 | 10.60.6.223 |
| Enllaç 1 | /30 | 2 | 10.60.6.224 | 10.60.6.227 |
| Enllaç 2 | /30 | 2 | 10.60.6.228 | 10.60.6.231 |

Queden lliures de la 10.60.6.232 a la 10.60.7.255. Comprovació: cada xarxa ha de començar en un múltiple de la seva mida. Cap a la resta de la xarxa s'anuncia una sola ruta, `10.60.4.0/22`.

La subxarxa de 60 equips té 62 adreces: hi cap, però sense marge. En un projecte real convé preguntar quant creixerà.

### El perill de resumir massa

R1 anuncia `10.60.4.0/22` i té una ruta per defecte cap a R2. Arriba un paquet per a 10.60.7.50, que **no existeix**: R1 no el troba, l'envia per la ruta per defecte a R2, i R2, que té el resum, el torna a R1. Fa voltes fins que s'esgota el TTL.

Solució: una **ruta de descart** pel resum, `ip route 10.60.4.0 255.255.252.0 null0`. Les subxarxes reals tenen un prefix més llarg i guanyen; la resta es descarta.

## Exercicis resolts

??? example "1. Càlcul de costos"
    Referència de 10 000 Mbit/s. Camí A: un enllaç d'1 Gbit/s i un de 100 Mbit/s. Camí B: tres enllaços d'1 Gbit/s. LAN de destí a 1 Gbit/s. Quin tria OSPF? I amb la referència per defecte?

    A: 10 + 100 + 10 = 120. B: 10 + 10 + 10 + 10 = **40**, guanya B. Amb la referència de 100: A: 1 + 1 + 1 = **3**; B: 1 + 1 + 1 + 1 = 4, i guanyaria A, **el pitjor**. És el motiu per canviar la referència, i a tots els encaminadors.

??? example "2. Resumir amb cura"
    Quin és el resum mínim de 10.4.12.0/24, 10.4.13.0/24 i 10.4.14.0/23?

    12 a 15 són quatre /24 seguides que comencen en un múltiple de 4: **10.4.12.0/22**, exacte. Si només hi hagués 13, 14 i 15, el mateix /22 inclouria també la 12, que no és nostra.

??? example "3. Veïns encallats"
    `show ip ospf neighbor` mostra `EXSTART` durant minuts. El ping funciona. Causa?

    MTU diferent als dos extrems: els Hello són petits i passen, però els paquets de la base de dades no. Comprovació: `show ip interface` als dos costats, o ping amb mida 1500 i el bit *no fragmentar*. Solució: igualar l'MTU. `ip ospf mtu-ignore` amaga el símptoma.

## Per repassar

??? question "1. Quina diferència hi ha entre un protocol encaminat i un d'encaminament?"
    El protocol encaminat (IP) transporta les dades dels usuaris; el d'encaminament (RIP, OSPF…) l'utilitzen els encaminadors per intercanviar rutes.

??? question "2. Resumeix 172.20.16.0/24, 172.20.17.0/24, 172.20.18.0/24 i 172.20.19.0/24."
    172.20.16.0/22 (16 = 00010000, 19 = 00010011: comparteixen 6 bits del tercer octet).

??? question "3. Dissenya amb VLSM, a partir de 10.10.0.0/24, xarxes de 100, 50 i 20 equips i un enllaç."
    100 → /25: 10.10.0.0/25. 50 → /26: 10.10.0.128/26. 20 → /27: 10.10.0.192/27. Enllaç → /30: 10.10.0.224/30. Queda lliure des de 10.10.0.228.

??? question "4. Per què RIP no tria el camí més ràpid?"
    Perquè la seva mètrica és el nombre de salts: no té en compte l'amplada de banda.

??? question "5. Un encaminador OSPF no té cap veí però l'enllaç funciona i fa ping. Què revises?"
    Que OSPF estigui activat a la interfície (`show ip ospf interface`), que no sigui passiva, que l'àrea, els temporitzadors Hello/Dead, la subxarxa i l'autenticació coincideixin, i que cap ACL bloquegi el protocol 89.

??? question "6. Com tria OSPF l'identificador d'encaminador si no se'n configura cap?"
    L'adreça IPv4 més alta de les loopback actives; si no n'hi ha, la més alta de les interfícies físiques actives.

??? question "7. Què fa default-information originate a OSPF i què hi afegeix always?"
    Anuncia una ruta per defecte a la resta d'encaminadors OSPF, mentre l'encaminador en té una a la seva taula. Amb always, l'anuncia encara que no en tingui.

??? question "8. Per què cal pujar la referència d'amplada de banda d'OSPF a tots els encaminadors?"
    Perquè amb la de 100 Mbit/s totes les interfícies de 100 Mbit/s o més tenen cost 1 i OSPF no distingeix els enllaços ràpids. I ha de ser igual a tots perquè els costos siguin coherents i els camins, òptims.
