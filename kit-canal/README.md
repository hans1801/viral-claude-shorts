# Kit del canal: 7 agentes, 1 skill y sus reglas

El equipo de Claude Code que uso para mi página de curiosidades, en una versión limpia para que la adaptes a tu nicho.

**No es una fórmula para hacerse viral.** De los primeros 124 reels, 4 sumaron el 85 % de las vistas. Mira [las gráficas](https://hans1801.github.io/viral-claude-shorts/kit-canal/datos/) o descarga los [datos](datos/).

Es la versión de diciembre de 2026. No es la misma que tenía cuando salieron esos 4 reels: las reglas fueron cambiando.

## El equipo

| Etapa | Agente | Qué hace |
|---|---|---|
| 1 | `competencia` | Busca temas con evidencia |
| 2 | `guionista` | Escribe el guion con el skill `guiones-shorts` |
| 3 | `critico-guion` | Aprueba o rechaza el guion |
| 4 | `animador` | Convierte el guion y la voz en video |
| 5 | `revisor-visual` | Revisa el video cuadro por cuadro |
| 6 | `revisor-portada` | Revisa la portada en miniatura |
| 7 | `analista` | Lee tus reportes y propone cambios |

Ninguno aprueba su propio trabajo, y la decisión final es tuya.

## Instalarlo

1. Instala el proyecto con uno de los setups de [viral-claude-shorts](https://github.com/hans1801/viral-claude-shorts#start-from-zero). Si ya lo tenías, actualízalo con `git pull`.
2. Abre Claude Code en la carpeta del proyecto y pega esto:

```
Instala el kit de la carpeta kit-canal en este proyecto:
- copia kit-canal/agents en .claude/agents
- copia kit-canal/skills en .claude/skills
- copia kit-canal/canal en canal
No sobrescribas nada que ya exista: si hay un conflicto, pregúntame.
Después hazme preguntas sobre mi nicho, mi público y mis formatos, y completa
canal/ESTRATEGIA.md y canal/reglas/estrategia.md con mis respuestas.
```

3. Abre un chat nuevo y pide: *"Busca 5 temas para mi canal con el agente competencia"*.

## Qué no incluye
- El código de mis videos.
- La voz: usa la tuya o la herramienta que prefieras.
- La publicación: los agentes no publican nada.
