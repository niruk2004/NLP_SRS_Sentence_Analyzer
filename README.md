PIP INSTALL THE FOLLOWING:
    - spacy
    - language-tool-python
    - pandas
    - tabulate

```bash
pip install spacy language-tool-python pandas tabulate
```


### You have to download the english version in this. Run the command below

```bash
python -m spacy download en_core_web_sm
```

### Installing GEN-AI

```bash
pip install google-generativeai
```

### Now, you have to set the geminin API key on your powershell.

```bash
setx GOOGLE_API_KEY "YOUR_API_KEY_HERE"
```

Now, you can run the code:
```bash
python main.py
```