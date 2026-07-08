# 🚀 DESCARGADOR PRO TERMOX EDITION

![Status](https://img.shields.io/badge/Status-Ultra--Fast-green)
![Cola](https://img.shields.io/badge/Cola-Hasta%20500%20Tareas-blue)

El sistema de descarga más potente para Termux, con gestión de cola asíncrona, motor multihilo y recuperación de tareas.

## ⚡ Cómo Usar
1. Ejecuta `python main_cola.py`.
2. Pega todos los enlaces que quieras (se agregarán a la cola).
3. Escribe `iniciar` para procesar todo a máxima velocidad.
4. Escribe `lista` para ver el estado de la cola.

## 🌟 Potencia MP4 para Galería
El sistema utiliza **yt-dlp + FFmpeg** para garantizar que los videos de TikTok e Instagram se guarden en formato MP4 de alta fidelidad, listos para ser vistos en la galería de Android sin necesidad de reproductores extra.

## 📂 Estructura PRO
- `nucleo/gestor_cola.py`: Maneja el orden y la persistencia.
- `nucleo/motor_descarga.py`: El motor de 8 hilos por archivo.
- `SALIDA_TERMOX/`: Carpeta organizada para la galería del celular.
