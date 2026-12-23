# Agentic 0x0 — Hello, World!

A 42 Amman Discovery Piscine project on prompt engineering and AI-assisted journalism. The project uses one story to explore how a journalist persona, a specific writing brief, and a change in tone shape the result.

The story follows a Python learner who runs a CMD command in PowerShell while preparing an assignment. The exercises develop that event from headline ideas into a short news brief and then into two full articles, one written as straight news and one as deadpan satire.

## Exercises

| Exercise | Project file | Outcome |
| --- | --- | --- |
| **ex00 — Who Are You?** | [SKILLS.md](agent0/ex00/SKILLS.md) | Compare a generic introduction prompt with a detailed one and define the fictional technology journalist Lina Haddad. |
| **ex01 — Finding Your Voice** | [SKILLS.md](agent0/ex01/SKILLS.md) | Describe the event, test three headline prompts, and compare the resulting titles. |
| **ex02 — The Wire** | [article.py](agent0/ex02/article.py) · [SKILLS.md](agent0/ex02/SKILLS.md) | Generate one headline and a three-sentence introduction with a single Groq request. |
| **ex03 — Front Page** | [article.py](agent0/ex03/article.py) · [SKILLS.md](agent0/ex03/SKILLS.md) | Use two Groq requests to generate a straight article and a satirical article from the same facts, then display them side by side. |

## How it works

1. **Set the writing voice.** `SYSTEM_PROMPT` defines the journalist’s persona, intended audience, and reporting style.
2. **Specify the task.** The user prompt gives the story facts, tone, and article format. Exercise 03 uses `USER_PROMPT_SERIOUS` and `USER_PROMPT_SATIRICAL` with the same persona and fact sheet.
3. **Generate and render.** The Python scripts send the prompts to Groq, escape the returned text, and render it in a local HTML page. Each exercise uses its own stylesheet.
4. **Record the experiment.** The cumulative `SKILLS.md` files document the prompt choices, observations, and results.

## Preview the output

Open the HTML files in a browser to see the layout.

- [News brief](agent0/ex02/index.html)
- [Straight news and satire](agent0/ex03/index.html)

The bundled pages display labeled offline examples. Running each script successfully replaces its example with the corresponding Groq output.

## Run on Windows

**Requirements** · Python 3 and a Groq API key for live generation. The scripts use the Python standard library.

Open PowerShell in the repository directory that contains `agent0`.

```powershell
if (-not (Test-Path -LiteralPath .\agent0\.env)) {
    Set-Content -LiteralPath .\agent0\.env -Value 'GROQ_API_KEY=' -Encoding ascii
}
notepad .\agent0\.env
```

Add your personal key after `GROQ_API_KEY=` and save the file. The repository’s `.gitignore` excludes `.env` from Git.

**Generate the news brief**

```powershell
Push-Location .\agent0\ex02
python .\article.py
Pop-Location
```

**Generate both editions**

```powershell
Push-Location .\agent0\ex03
python .\article.py
Pop-Location
```

After the scripts complete successfully, open the generated pages from the repository directory.

```powershell
Invoke-Item .\agent0\ex02\index.html
Invoke-Item .\agent0\ex03\index.html
```

## Peer evaluation

Use the official `discovery_piscine/agent0` directory layout. Record the live news brief under **API Prompts** in `ex02/SKILLS.md` and carry that section forward to `ex03/SKILLS.md`. Show both articles in `ex03/index.html` and explain how the second prompt changes the tone while preserving the facts.

## Implementation notes

The scripts are based on the course-provided helpers. This version uses `openai/gpt-oss-120b` for article generation and includes [Arabic code walkthroughs](study_ar/README.md). Local checks used simulated API responses to verify the one-request and two-request flows, HTML escaping, and output generation.
