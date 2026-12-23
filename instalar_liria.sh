#!/data/data/com.termux/files/usr/bin/bash
pkg update -y && pkg install -y python numpy
pip install -q requests beautifulsoup4 wikipedia pillow
mkdir -p ~/.shortcuts
cat << 'RUN' > ~/.shortcuts/Liria.sh
#!/data/data/com.termux/files/usr/bin/bash
python ~/Liria_AI/liria_app.py
RUN
chmod +x ~/.shortcuts/Liria.sh
echo "¡Liria instalada! Escribe: python ~/Liria_AI/liria_app.py"
