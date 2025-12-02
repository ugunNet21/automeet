## Struktur
```bash
├── bot.log
├── config.py
├── main.py
├── __pycache__
│   └── config.cpython-312.pyc
├── README.md
├── requirements.txt
├── services
│   ├── audio_service.py
│   ├── __init__.py
│   ├── llm_service.py
│   └── __pycache__
│       ├── audio_service.cpython-312.pyc
│       ├── __init__.cpython-312.pyc
│       └── llm_service.cpython-312.pyc
└── utils
    └── logger.py
```

## Buat Virtual env
```bash
python -m venv venv
```

## Prequisite
```bash
pip install "discord.py[voice]" python-dotenv
sudo apt update && sudo apt install ffmpeg -y
which ffmpeg
# Output harusnya: /usr/bin/ffmpeg
```

## Install
```bash
pip install -r requirements.txt
```