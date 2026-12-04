# MP07 · Planificació i administració de xarxes (ASIX2)

**🌐 Web dels apunts: <https://diegogonzalez48.github.io/MP07-Planificacio-administracio-xarxes/>**

Apunts de teoria del mòdul **MP07 (0370) Planificació i administració de xarxes** del CFGS ASIX
(perfil ciberseguretat), organitzats per resultats d'aprenentatge (RA1–RA7). Exemples amb Cisco IOS
(Packet Tracer i equips reals), MikroTik, Ubuntu Server 26.04 i AlmaLinux 10.3.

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

El web es genera amb [MkDocs Material](https://squidfunk.github.io/mkdocs-material/) i es publica
a GitHub Pages automàticament amb cada `push` a `main`.

Per activar-ho la primera vegada: **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Treballar en local

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install --require-hashes -r requirements.txt
mkdocs serve            # http://127.0.0.1:8000
```

Les pàgines són fitxers Markdown a `docs/`; el menú es defineix a `mkdocs.yml`.

## Dependències

Les versions es fixen a `requirements.in` i `requirements.txt` es genera amb hashes:

```bash
pip install pip-tools
pip-compile --generate-hashes --strip-extras -o requirements.txt requirements.in
```

Dependabot proposa cada mes, amb una pull request, les actualitzacions de MkDocs i de les actions.
