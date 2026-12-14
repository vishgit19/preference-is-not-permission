set -e
~/anaconda3/bin/python -m venv ~/venvs/sabench
~/venvs/sabench/bin/pip install -q --upgrade pip
~/venvs/sabench/bin/pip install -q "openai>=1.0,<3"
~/venvs/sabench/bin/python -c "import openai,sys;print('openai',openai.__version__,'python',sys.version.split()[0])"
