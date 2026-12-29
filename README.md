# MP07 · Planificació i administració de xarxes (ASIX2)

**🌐 Web dels apunts: <https://diegogonzalez48.github.io/MP07-Planificacio-administracio-xarxes/>**

Apunts de teoria del mòdul **MP07 (0370) Planificació i administració de xarxes** del CFGS ASIX
(perfil ciberseguretat), organitzats per resultats d'aprenentatge (RA1–RA7). Exemples amb Cisco IOS
(Packet Tracer i equips reals), MikroTik, Ubuntu Server 26.04 i AlmaLinux 10.3.

Dues parts:

- **Teoria del currículum** (`docs/teoria/`): els set blocs de continguts oficials, amb els títols i la numeració del currículum, explicats de manera general.

| Bloc | Títol |
| --- | --- |
| [1](docs/teoria/1-caracteritzacio-xarxes.md) | Caracterització de xarxes |
| [2](docs/teoria/2-integracio-elements.md) | Integració d'elements en una xarxa |
| [3](docs/teoria/3-commutadors.md) | Configuració i administració de commutadors |
| [4](docs/teoria/4-encaminadors.md) | Configuració i administració bàsica d'encaminadors |
| [5](docs/teoria/5-xarxes-virtuals.md) | Configuració de xarxes virtuals |
| [6](docs/teoria/6-protocols-dinamics.md) | Configuració i administració de protocols dinàmics |
| [7](docs/teoria/7-acces-internet.md) | Configuració de l'accés a Internet des d'una LAN |

- **Guia del laboratori**: com es treballa cada RA amb l'equipament de l'aula.

| RA | Tema |
| --- | --- |
| [RA1](docs/ra1-arquitectures.md) | Estructura de les xarxes |
| [RA2](docs/ra2-integracio.md) | Integració d'equips i adreçament |
| [RA3](docs/ra3-commutadors.md) | Administració de commutadors |
| [RA4](docs/ra4-encaminadors.md) | Funcions bàsiques de l'encaminador |
| [RA5](docs/ra5-vlan.md) | Xarxes locals virtuals |
| [RA6](docs/ra6-encaminament-dinamic.md) | Encaminament dinàmic |
| [RA7](docs/ra7-xarxes-publiques.md) | Connexió a xarxes públiques |
| [RA2](docs/ra2-monitoratge.md) | Gestió i monitoratge de la xarxa |

## Web

El web es genera amb [Zensical](https://zensical.org/) (successor de Material for MkDocs, que llegeix el mateix
`mkdocs.yml`) i es publica a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
zensical serve          # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Manteniment

Revisat el 7/12/2026. El web és estàtic: el risc és a la cadena de construcció (Python, Zensical i les actions), no al servidor.

| Component | Versió fixada | Fi de suport | Font |
| --- | --- | --- | --- |
| Zensical (generador del web) | 0.1.8 (beta, MIT) | Sense data; el suport de `mkdocs.yml` es mantindrà sempre (fora del nucli més endavant) | [Documentació de Zensical](https://zensical.org/docs/setup/basics/) |
| Python (CI) | 3.14 | 31/10/2030 | [endoflife.date/python](https://endoflife.date/python) |
| Runner de GitHub Actions | `ubuntu-26.04` | 29/05/2031 (Ubuntu); GitHub manté les dues últimes versions | [endoflife.date/ubuntu](https://endoflife.date/ubuntu) |
| `actions/checkout`, `setup-python`, `upload-pages-artifact`, `deploy-pages` | v7.0.1, v7.1.0, v5.0.1, v5.0.1 (per SHA) | Node 24: 30/04/2028 | [endoflife.date/nodejs](https://endoflife.date/nodejs) |
| `pip-audit` (només CI) | 2.10.1 | — | [PyPI](https://pypi.org/project/pip-audit/) |
| `lycheeverse/lychee-action` (només CI) | v2.9.0 (per SHA) | — | [GitHub](https://github.com/lycheeverse/lychee-action) |
| Material for MkDocs (substituït) | — | 05/05/2027 | [PyPI](https://pypi.org/project/mkdocs-material/) |

**Automàtic**

- Dependabot obre cada dilluns una PR agrupada si hi ha versions noves de Zensical, de l'eina d'auditoria o de les actions (amb 7 dies d'espera per evitar versions retirades).
- El workflow *Auditoria de seguretat* passa `pip-audit` (PyPI i OSV) a cada *push*, a cada PR i el dia 1 de cada mes, i revisa els enllaços externs.
- Les alertes de Dependabot i el *secret scanning* amb *push protection* han d'estar actius a *Settings → Advanced Security*.

**Revisions manuals**

- Cada setembre, a l'inici de curs: fusionar les PR pendents de Dependabot i revisar aquesta taula.
- Abans de l'abril de 2028: comprovar que les actions ja fan servir Node 26 o posterior.
- Quan Zensical arribi a la 1.0: llegir les notes de versió abans d'actualitzar.
- Abans de l'octubre de 2030: passar a Python 3.15 o posterior (al workflow i en regenerar `requirements.txt`).
- Abans del maig de 2031: canviar el runner a la següent LTS d'Ubuntu.

### Actualitzar les dependències a mà

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras --allow-unsafe -o requirements.txt requirements.in
pip-compile --generate-hashes --strip-extras --allow-unsafe -o .github/audit/requirements.txt .github/audit/requirements.in
```

Contingut: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.ca). Els textos oficials del currículum són de la Generalitat de Catalunya.

## Laboratori de Linux

`lab/xarxa.py` munta la xarxa de [docs/laboratori-linux.md](docs/laboratori-linux.md) amb *network namespaces*, ponts de Linux i FRRouting, i la corregeix. Les solucions de la pàgina i les set avaries es proven cada mes i a cada canvi en un Ubuntu 26.04 net (`.github/workflows/laboratori.yml`). Les ordres de Cisco, MikroTik i OpenWrt dels apunts **no** es proven soles: cal assajar-les al bastidor.
